"""Check Week 16 watcher events against the local return and optionally GitHub.

Run python -m tools.week16_receipts [--remote] EVENT_ID ... before filing ACKs.
This verifier never changes a receipt, contacts a data source or publishes files.
"""
import argparse
from collections import Counter
import hashlib
import re
import subprocess
import sys

from runners.drive.cards import week16 as w
from runners.drive.cards.week15 import require
from runners.stage14.common import REPO, filehash, read
from tools import r48_reports as rr, week16_return as filing


def unique_child(root, name):
    path = root / name
    require(path.parent == root and path.resolve().parent == root.resolve()
            and path.name == name and not path.is_symlink(), 'Unexpected receipt location')
    return path


def attempts_for(event):
    """One immutable block can contain multiple attempts. A terminal covers only itself."""
    path = REPO / event['path']
    block = path.name == 'BLOCK_DONE.json'
    if block:
        folder = unique_child(w.STATE / 'blocks', path.parent.name)
        require(folder.name.isdecimal() and path.parent == folder, 'Different block root')
    else:
        require(path.name in ('COMPLETE.json', 'FAILED.json') and
                path.parent == unique_child(w.RAW, path.parent.name), 'Different terminal root')
        number = read(path.parent / 'RESERVATION.json')['block']
        require(number.isdecimal(), 'Invalid block number')
        folder = unique_child(w.STATE / 'blocks', number)
    require(not path.is_symlink() and filehash(path) == event['digest'], 'Watcher digest mismatch')
    plan = folder / 'PLAN.json'
    done = read(folder / 'BLOCK_DONE.json')
    require(done['block'] == folder.name and done['plan'] == filehash(plan), 'Block plan mismatch')
    items = read(plan)['items']
    states = done['states']
    require(states and states == read(folder / 'STATUS.json')['states'] and
            Counter(it['unit'] for it in items) == Counter(states.keys()), 'Incomplete block')
    selected = [it for it in items if block or it['attempt'] == path.parent.name]
    require(block or len(selected) == 1, 'Unregistered attempt')
    for item in selected:
        name = item['attempt']
        unit = item['unit']
        outcome = states[unit]
        require(outcome in ('complete', 'failed') and unit.startswith('W16-'), 'Unresolved attempt')
        d = unique_child(w.RAW, name)
        end = d / (outcome.upper() + '.json')
        require((block or end == path) and sum((d / f).exists() for f in
                ('COMPLETE.json', 'FAILED.json')) == 1, 'Conflicting terminal')
        res = read(d / 'RESERVATION.json')
        term = read(end)
        review = unique_child(w.STATE / 'reviews', item['review'])
        require(res['block'] == folder.name and res['review'] == item and
                res['unit'] == term['unit'] == read(review)['unit'] == unit and
                read(review)['attempt'] == name and filehash(review) == term['review'] == item['hash'],
                'Wrong review or reservation')
        cost = read(d / 'COST.json')
        require(term['cost_sha256'] == filehash(d / 'COST.json') and
                cost['reservation_sha256'] == filehash(d / 'RESERVATION.json') and
                cost['usage_sha256'] == filehash(d / 'EXECUTE_JOB_USAGE.json') and
                cost['cpu_seconds'] == read(d / 'EXECUTE_JOB_USAGE.json')['cpu_seconds'],
                'Unreconciled charge')
        k = unit[4:]
        if outcome == 'complete':
            require(w.completed(k) == d, 'Different successful attempt')
        from tools.week16_block import DEEP, PARTS
        if k in PARTS:
            # Internal partitions remain pending until the combined release verifies.
            release=read(w.PUB/(DEEP+'.json'))
            require(release['parts']=={part:filing.verified(part)['terminal_sha256'] for part in PARTS},
                    'R4 release does not cover the verified partitions')
            k=DEEP
        yield name, ('REPAIR-bind' if k == filing.KEY else k), cost['cpu_seconds'], outcome


def check_report(u, spec, current, log, digest):
    k = 'W16-' + u
    report, table = (rr.OUT / (k + ext) for ext in ('.md', '.csv'))
    receipt = w.PUB / (u + '.json')
    require(u in current['local'] and u in current['reports'] and
            spec['record'] == receipt.relative_to(REPO).as_posix(), 'Missing local filing for ' + k)
    row = read(receipt)
    verified = filing.verified(u)
    require(all(row[key] == verified[key] for key in ('terminal_sha256', 'review', 'cpu_seconds'))
            and row['table_sha256'] == filehash(table), 'Wrong release for ' + k)
    if u == 'REPAIR-bind':
        require(row.get('correction') == filing.verified(filing.KEY)['terminal_sha256'],
                'Missing reciprocal-pair correction')
    if u in w.PAIRS:
        mate = u[8:] if u.startswith('CHECK16-') else 'CHECK16-' + u
        require(row.get('parity') is True and mate in current['reports'] and
                row.get('partner') == filing.verified(mate)['terminal_sha256'], 'Missing replay')
    require(log.count('(r48/' + report.name + ')') == 1 and
            digest.count('| ' + k + ' |') == 1, 'Missing or duplicate return entry')
    return [receipt, report, table]


def local_files(events):
    current = read(w.STATE / 'CURRENT.json')
    require(filehash(filing.RETURN) == current['return_sha256'], 'Changed return')
    ledger = w.PUB / 'OPS_LOG.md'
    ops = ledger.read_text(encoding='utf8')
    units = set()
    attempts = {}
    for event in events:
        for name, u, cpu, outcome in attempts_for(event):
            line = f'| {name} | {cpu:.4f} | {outcome.capitalize()} |'
            require(ops.count(line) == 1 and current['attempts'].get(name) == cpu, 'Missing charge')
            attempts[name] = cpu
            units.add(u)
    require(units, 'No Week 16 receipts')
    specs = read(rr.SPECS)
    log = filing.RETURN.read_text(encoding='utf8')
    digest = rr.DIGEST.read_text(encoding='utf8')
    files = [ledger, filing.RETURN, rr.SPECS, rr.SEALED, rr.DIGEST, w.PUB / 'METHODS.md',
             w.PUB.parent / 'CLAIM_LEDGER.json', w.PUB.parent / 'CLAIMS.md',
             REPO / 'FINDINGS.md', REPO / 'results/EVIDENCE_LEDGER.jsonl']
    for u in sorted(units):
        files.extend(check_report(u, specs['W16-' + u], current, log, digest))
    rr.build(check=True)
    print(f'{len(events)} events, {len(attempts)} attempts, {sum(attempts.values()):.4f} CPU seconds, '
          f'{len(units)} distinct units checked locally')
    return files


def git(*args):
    return subprocess.check_output(['git', *args], cwd=REPO).decode('utf8').strip()


def verify_tree(commit, files):
    """Compare the actual released bytes, including shared records, to one immutable tree."""
    require(re.fullmatch('[0-9a-f]{40}', commit), 'Expected a full GitHub revision')
    paths = {p.relative_to(REPO).as_posix(): p for p in files}
    require(paths, 'Missing publication paths')
    entries = git('ls-tree', '-r', '-z', commit, '--', *paths)
    blobs = {}
    for item in entries.split('\0'):
        if item:
            header, name = item.split('\t', 1)
            mode, kind, oid = header.split()
            require(mode == '100644' and kind == 'blob', 'Expected regular release file')
            blobs[name] = oid
    require(blobs.keys() == paths.keys(), 'Publication is missing one or more files')
    for name, path in paths.items():
        data = path.read_bytes()
        oid = hashlib.sha1(b'blob ' + str(len(data)).encode() + b'\0' + data).hexdigest()
        require(oid == blobs[name], 'Publication differs at ' + name)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--remote', action='store_true')
    parser.add_argument('event_ids', nargs='+')
    args = parser.parse_args()
    sys.path.insert(0, str(REPO / 'tools'))
    import codex_watch
    pending = {e['id']: e for e in codex_watch.status()['events'] if e['acknowledged'] is None}
    require(len(set(args.event_ids)) == len(args.event_ids) and set(args.event_ids) <= pending.keys(),
            'Duplicate or unknown pending event')
    files = local_files([pending[k] for k in args.event_ids])
    if args.remote:
        require(git('remote', 'get-url', 'origin') ==
                'https://github.com/EmotiveAutomaton/sounding-line.git', 'Unexpected origin')
        head, ref = git('ls-remote', '--exit-code', 'origin', 'refs/heads/main').split()
        require(ref == 'refs/heads/main', 'Unexpected remote branch')
        verify_tree(head, files)
        print(f'GitHub main at {head} matches {len(files)} files. No ACK sent.')
    else:
        print('Local inspection only. GitHub verification and ACK remain outstanding.')


if __name__ == '__main__':
    main()
