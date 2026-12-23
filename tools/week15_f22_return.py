"""Reconcile the separately registered F22 studies without reopening the issue B return.

DESIGN CHECK (2026-12-22)
Lessons read: LESSONS sections 3 through 5 and CONTROLS section 1.
Gates, null/alternative/direction: under the null and under the alternative
a mismatched checkpoint can bias either direction. Rebuild before release.
Verdict bands per arm, exhaustive: reject broken receipts, list active work,
file only verified completions, confirm only after a matching remote commit.
"""
import argparse
from datetime import datetime, timedelta, timezone
from pathlib import Path
import time

from runners.stage14.common import REPO, atomic, filehash, freeze, now, read
from tools import week15_f22 as f, week15_return as parent, r48_reports as rr
from tools import week15_f22_control as control
from runners.drive.cards import week15_f22_noise as noise
from tools.week15_f22 import require

PUB = parent.w.PUB
RETURN = rr.EXCHANGE / 'WEEK15_FOLLOWUPS_2026-12-22.md'
OPS = PUB / 'F22_OPS_LOG.md'
CURRENT = f.STATE / 'CURRENT.json'
PACIFIC = timezone(timedelta(hours=-8))  # December 2026


def pacific(stamp):
    return datetime.fromisoformat(stamp).astimezone(PACIFIC).strftime('%b %d %H:%M:%S')


def check_bank(u, d, token, checks):
    """Require every expected checkpoint, then reassemble all aggregate quantities."""
    if f.UNITS[u][0] == 'precision':
        expected = {f'cell-{j}.json' for j in range(5)}
        total = 5
    elif u == noise.UNIT:
        expected = {f'cell-0-{j}.json' for j in range(0,200,10)}
        total = 1600
    else:
        arms = 7 if u.endswith('-marker') else 9
        expected = {f'cell-{i}-{j}.json' for i in range(arms) for j in range(0, 200, 10)}
        total = arms * 200
    panels = read(d / 'PANELS.json')
    require(panels['done'] == panels['total'] == total, 'Incomplete coverage')
    require(checks['replayed'] and set(checks['files']) == expected ==
            {p.name for p in d.glob('cell-*.json')}, 'Missing or extra checkpoint')
    for name in expected:
        require(filehash(d / name) == checks['files'][name], 'Changed checkpoint')
        rec = read(d / name)
        require(rec['token'] == token and rec['name'] == Path(name).stem and
                rec['digest'] == f.digest(rec['body']), 'Misbound checkpoint')
        if total != 5:
            require(len(rec['body']) == 10, 'Incomplete simulation batch')
        if u == noise.UNIT:
            require(all(len(v) == 8 for v in rec['body']), 'Incomplete error arms')
    x = f.operator(u).assemble(u, d, token, replay=True)
    require(x == read(d / 'RESULT.json'), 'Cannot reproduce aggregate from checkpoints')
    return x


def inspect_attempt(u, d):
    reservation = read(d / 'RESERVATION.json')
    item = reservation['review']
    b = f.STATE / 'blocks' / reservation['block']
    plan = read(b / 'PLAN.json')
    require(plan['parent'] == f.HEAD and plan['design'] == filehash(f.REG)
            and plan['items'].count(item) == 1 and item['attempt'] == d.name and
            reservation['unit'] == item['unit'] == u and reservation['campaign'] == 'W15-F22'
            and reservation['threads'] == 1 and reservation['cap'] is reservation['deadline'] is None,
            'Unregistered attempt')
    start = read(d / 'START.json')
    rh = filehash(d / 'RESERVATION.json')
    require(start['review'] == item and start['reservation_sha256'] == rh and start['card'] == u
            and start['threads'] == 1 and start['cap'] is start['deadline'] is None
            and start['native'] == read(b / 'STATUS.json')['native'], 'Start mismatch')
    elapsed = datetime.fromisoformat(start['at']) - datetime.fromisoformat(plan['at'])
    require(elapsed.total_seconds() >= 0, 'Claim predates plan')
    info = dict(start=start['at'], wait=elapsed.total_seconds(), gear=start['gear'], block=b.name)
    terminals = [p for p in [d/'COMPLETE.json', d/'FAILED.json'] if p.is_file()]
    if not terminals:
        require(not (b/'BLOCK_DONE.json').exists() and
                all(f.is_same_live_process(read(d/k)['native']) for k in
                    ('START.json', 'CHILD.json', 'PROFILE.json')), 'No live attempt')
        return dict(info, state='running'), None
    require(len(terminals) == 1, 'Conflicting terminals')
    term = read(terminals[0])
    usage = read(d / 'EXECUTE_JOB_USAGE.json')
    cost = read(d / 'COST.json')
    require(term['unit'] == u and term['review'] == item['hash'] and
            term['cost_sha256'] == filehash(d/'COST.json') and
            cost['usage_sha256'] == filehash(d/'EXECUTE_JOB_USAGE.json') and
            cost['reservation_sha256'] == rh and usage['includes_all_descendants_and_exited_processes']
            and 0 <= usage['cpu_seconds'] == cost['cpu_seconds'] and
            datetime.fromisoformat(term['at']) >= datetime.fromisoformat(start['at']), 'Usage mismatch')
    info.update(cpu=cost['cpu_seconds'], end=term['at'])
    if terminals[0].name == 'FAILED.json':
        return dict(info, state='failed'), None
    review = f.validate(item)
    pools = read(d/'THREADS.json')['pools']
    require(usage['exit_code'] == 0 and term['verified'] and pools and all(n == 1 for _, n in pools)
            and review['parent'] == f.UNITS[u][1] and review['threads'] == 1
            and review['window'] is review['ceiling'] is review['stop_ladder'] is None
            and term['checks_sha256'] == filehash(d/'CHECKS.json')
            and term['result_sha256'] == filehash(d/'RESULT.json'), 'Review or terminal mismatch')
    x = check_bank(u, d, term['review'], read(d/'CHECKS.json'))
    # Release only the aggregate, the code/design provenance and aggregate accounting.
    require(set(x) <= {'question', 'sample', 'method', 'limit', 'reading', 'rows', 'intervals',
                       'sizes', 'qualified', 'basis'} and x['reading'] == 'Description', 'Unexpected result')
    pins = {Path(k).name:v for k, v in review['pins'].items() if Path(k).name.startswith('week15_f22')}
    rec = dict(unit=u, attempt=d.name, parent=review['parent'], completed=term['at'],
               terminal_sha256=filehash(terminals[0]), result_sha256=term['result_sha256'],
               review_sha256=term['review'], cost_cpu_seconds=cost['cpu_seconds'],
               scope='replay' if f.UNITS[u][0] == 'precision' else 'synthetic',
               operator_pins=pins, design_pins={f.REG.name:filehash(f.REG)}, aggregate=x)
    if u == noise.UNIT:
        require(plan['supplement'] == filehash(noise.NOTE), 'Changed supplement')
        rec['parent'] = noise.PARENT
        rec['design_pins'][noise.NOTE.name] = plan['supplement']
        for path in [noise.LAUNCHER, Path(noise.bank.__file__)]:
            rec['operator_pins'][path.name] = review['fixture']['bound_inputs'][path.name]
    return dict(info, state='complete'), rec


def specification(u, rec):
    x = rec['aggregate']
    values = {k:v for k,v,_ in x['rows']}
    basis = x['basis']
    if rec['scope'] == 'replay':
        heading = 'Default paths reproduced'
        reproduced = bool(values[heading])
        ok = reproduced and values['Tight signs agree'] and values['Gap contracted']
        if reproduced:
            basis += (' Tighter fits contracted the gap and agreed in sign.' if ok else
                      ' Tighter fits did not meet both reconciliation criteria.')
        source = 'The [Week 14 game source](../../design/stage-15/week14/FIELDS.md) and frozen fold selections.'
        prediction = ('A numerical explanation requires both default estimates within 1e-10 of their originals, '
                      'a smaller absolute gap and agreement in sign under tighter fits.')
        sample = 'The full panel contains 4,240 players and 359,227 decisions.'
    elif u == noise.UNIT:
        ok = bool(x['qualified'])
        heading = 'Direct Anger -0.25 rate'
        source = 'OpenESM 0057, Wave 1. Only regenerated outcomes enter the comparison.'
        prediction = ('A specific marker should detect the plant and reject all seven unplanted arms. '
                      'Negative same-prompt error correlation with anger could inflate false detections.')
        layout = read(PUB/(noise.PARENT+'.json'))['aggregate']
        counts = {k:v for k,v,_ in layout['rows']}
        sample = f"The source layout covers {counts['Source people']:,} people and {counts['Source pairs']:,} pairs."
    else:
        ok = bool(x['qualified'])
        heading = 'Direct ANGER40 rate' if u.endswith('marker') else 'Fixed Extraversion LAG100 rate'
        source = 'OpenESM 0057, Wave 1. Only regenerated outcomes enter the comparison.'
        prediction = ('A useful marker should recover increasing anger doses and reject anxiety and general negativity.'
                      if u.endswith('marker') else
                      'A useful schedule should recover larger targeted changes more often and reject general changes. '
                      'Fixed slopes provide a simulation reference. No ordering of long and wide was assumed.')
        sample = (f"{values['Source people']:,} people contributed {values['Source pairs']:,} adjacent pairs."
                  if u.endswith('marker') else
                  f"{values['Simulated people per panel']:,} simulated people and {values['Pairs per panel']:,} pairs per panel.")
    verdict = 'OPENED' if ok else 'STALLED'
    design = noise.NOTE if u == noise.UNIT else f.REG
    return dict(source=f'[Exploratory registration](../../design/stage-15/week15/{design.name}). '
                       f'[Parent report](W15-{rec["parent"]}.md). {source} Public source, aggregate reporting under R48.',
                sample=sample+' '+x['sample'], prediction=prediction, headline=heading,
                basis=f'{basis} Pursuit {verdict}. Warrant DESCRIPTIVE ONLY.',
                withheld='The registration permits only aggregates. Rows, keys, text, weights and individual predictions stay local.')



def reconcile():
    if (f.RAW/noise.UNIT/'RESERVATION.json').exists():
        control.include()
    records, attempts = {}, {}
    plans = {}
    for b in sorted((f.STATE/'blocks').glob('*/PLAN.json')):
        plan = read(b)
        for item in plan['items']:
            require(item['attempt'] not in plans and item['unit'] in f.UNITS, 'Duplicate or unknown plan')
            plans[item['attempt']] = item['unit']
        done = b.parent / 'BLOCK_DONE.json'
        if done.is_file():
            receipt = read(done)
            require(receipt['plan'] == filehash(b) and receipt['block'] == b.parent.name
                    and receipt['states'] == read(b.parent/'STATUS.json')['states']
                    and set(receipt['states']) == {i['unit'] for i in plan['items']}, 'Invalid block')
    require(set(plans) == {d.name for d in f.RAW.iterdir() if d.is_dir()}
            and set(plans.values()) == set(f.UNITS), 'Unaccounted attempt')
    for name,u in plans.items():
        info, rec = inspect_attempt(u, f.RAW/name)
        attempts[name] = info
        b = f.STATE/'blocks'/info['block']/'BLOCK_DONE.json'
        if b.exists():
            require(read(b)['states'][u] == info['state'], 'Block disposition mismatch')
        if rec is not None:
            require(u not in records, 'Multiple completions')
            records[u] = rec
        print(name, info['state'], flush=True)
    if len(records) == len(f.UNITS):
        require(all((f.STATE/'blocks'/v['block']/'BLOCK_DONE.json').is_file() for v in attempts.values()),
                'Await final block receipt')
    return records, attempts


def write_text(p, rows):
    data = ('\n'.join(rows)+'\n').encode('utf8')
    if not p.exists() or p.read_bytes() != data:
        p.write_bytes(data)


def comparisons(records):
    """Describe all lengths and all mechanisms. Do not select a winning design."""
    if len(records) != len(f.UNITS):
        return []
    values = {u:{k:v for k,v,_ in r['aggregate']['rows']} for u,r in records.items()}
    out = ['## Where the observations go', '',
           'Each entry counts joint detections out of 200 at the largest planted change. '
           'An asterisk means that the readout also cleared every rival, dose and support requirement. '
           'Long repeats the same simulated people. Wide adds independent simulated people. '
           'The fixed reference uses the planted slopes, which are unknown in a human study.', '',
           '| Layout | People | Pairs | Extraversion | Agreeableness | Neuroticism |',
           '|---|---:|---:|---:|---:|---:|']
    for name in ('base','long4','wide4','long16','wide16'):
        z = values['F22-ARROW-'+name]
        for method in ('Ratio','Fixed'):
            cells = []
            for trait in ('Extraversion','Agreeableness','Neuroticism'):
                key = method+' '+trait
                cells.append(str(z[key+' LAG100 passes']) + ('\\*' if z[key+' qualified'] else ''))
            out.append(f"| {name} · {method} | {z['Simulated people per panel']:,} | {z['Pairs per panel']:,} | "
                       + ' | '.join(cells) + ' |')
    if noise.UNIT in values:
        z = values[noise.UNIT]
        out += ['', '## Could two rating errors imitate suppression?', '',
                f"The direct marker signalled in {z['Direct Independent calls']}/200 independent unplanted panels, "
                f"{z['Direct Plant calls']}/200 planted panels and {z['Direct Anger -0.10 calls']}/200 unplanted panels "
                'with an imposed error correlation of −0.10 between anger and enthusiasm. '
                + records[noise.UNIT]['aggregate']['basis']+' This check estimates no correlation in people.']
    z = values['F22-OVERLAY-precision']
    out += ['', '## Short game history', '',
            f"The absolute difference between the two fitted estimates changed from {z['Default absolute path gap']:.4g} "
            f"to {z['Tight absolute path gap']:.4g} nats per decision when the fitting tolerance was tightened. "
            'The numerical check holds the selection fixed. Keep the earlier reports and their original disagreement.', '']
    return out


def build():
    records, attempts = reconcile()
    specs = read(rr.SPECS)
    prev = read(CURRENT) if CURRENT.exists() else {}
    require(set(prev.get('verified_local', [])) <= records.keys(), 'Previously verified unit missing')
    for u,rec in records.items():
        key = 'W15-'+u
        spec = specification(u, rec)
        if key in specs:
            current = specs[key]
            require(read(REPO/current['record']) == rec and all(current[k] == v for k,v in spec.items()),
                    'Prior release changed')
        else:
            specs[key] = dict(parent.register(u,rec), **spec)
    parent.save(rr.SPECS,specs)
    rr.build()
    parent.index.build()
    last_start = max(v['start'] for v in attempts.values())
    total = sum(v.get('cpu',0) for v in attempts.values())
    ops = ['# Follow-up operations · F22','',
           f"{len({v['block'] for v in attempts.values()})} local CPU blocks. Gear 2 allows five simultaneous workers under shared admission. "
           'One numerical thread per worker. No time window, stop ladder or CPU ceiling. '
           'No allowance change, paid compute, Spark assignment or GPU use.','',
           'Times are Pacific. Waiting is plan to claim in seconds, including source checks and time waiting for a slot. '
           'Summed waits give an upper bound on potential idle worker time. Actual CPU includes all descendants and checkpoint verification in the measured job.','',
           '| Attempt | Claimed | End | Wait (s) | Forecast CPU (s) | Actual CPU (s) | State |',
           '|---|---|---|---:|---:|---:|---|']
    for name,v in attempts.items():
        cost = format(v['cpu'],'.3f') if 'cpu' in v else 'pending'
        end = pacific(v['end']) if 'end' in v else 'pending'
        ops.append(f"| {name} | {pacific(v['start'])} | {end} | {v['wait']:.3f} | "
                   f"{f.UNITS[name.removesuffix('-repair1')][3]} | {cost} | {v['state']} |")
    overhead = sum(read(p)['cpu_seconds'] for p in (f.STATE/'overhead').glob('*.json')
                   if read(p)['kind'] == 'supervision or verification')
    ops += ['', f"Measured terminal jobs used {total:.3f} CPU-seconds. Recorded admission and supervision through this snapshot used another {overhead:.3f} CPU-seconds. "
            'The local accounting ledger separately retains filing and test costs.',
            '', f"Total pre-claim time across workers was {sum(v['wait'] for v in attempts.values())/3600:.4f} worker-hours. "
            f"The last waiting job started at {pacific(last_start)} Pacific.",
            '', 'Each completed attempt passed the pinned review and source check, the one-thread check, full checkpoint inventory and aggregate replay. '
            'The original Week 15 reports, closures, outage accounting and disputed comparison remain in place.']
    write_text(OPS, ops)
    expanded = noise.UNIT in f.UNITS
    lines = ['# Week 15 exploratory follow-ups · 22 December 2026','',
             f"Ready list empty since {pacific(last_start)} Pacific. Locally verified {len(records)}/{len(f.UNITS)} "
             f"({len(records)/len(f.UNITS):.1%}). The original [Week 15 return](WEEK15_RETURN.md) remains closed at 192/192.",'',
             'The [registration](../design/stage-15/week15/'+f.REG.name+') separates these diagnostic questions from the six protected contrasts. '
             + ('The [correlated error control](../design/stage-15/week15/'+noise.NOTE.name+') followed the first seven studies. ' if expanded else '') +
             'The table records verification on the workstation. Landing also requires the report, numerical table and digest to match the remote revision.','',
             '| Study | Parent | Status | Diagnostic reading |','|---|---|---|---|']
    for u,(_,src,_,_) in f.UNITS.items():
        if u == noise.UNIT:
            src = noise.PARENT
        study = u
        if u in records:
            study = f'[{u}](r48/W15-{u}.md)'
            state = 'Locally verified'
            note = specs['W15-'+u]['basis']
        else:
            state = 'Running' if attempts.get(u+'-repair1',attempts[u])['state']=='running' else 'Blocked, operator review'
            note = 'Pending'
        lines.append(f'| {study} | [{src}](r48/W15-{src}.md) | {state} | {note} |')
    lines += [''] + comparisons(records) + ['## What the checks can settle','',
              'The diary experiments vary observation schedules and the marker used to detect a planted change. '
              'Any qualification applies only to the simulated data. Human analyses remain closed. '
              'A new study would need independently sampled schedules or a separate measure of rating error.','',
              'The game check compares fixed models on the same choices. It cannot overturn the held comparison. '
              'A new effect claim requires an independent sample and a prospective comparison.','',
              f'[Operations and cost](../../results/phase_2_4_stage_15/WEEK15/{OPS.name}) · '
              '[Aggregate digest](HELD_RESULTS_DIGEST.md)']
    write_text(RETURN,lines)
    same = sorted(records) == prev.get('verified_local',[]) and prev.get('return_sha256') == filehash(RETURN)
    pub = prev.get('publication') if same else None
    atomic(CURRENT,dict(verified_local=sorted(records),attempts=attempts,cpu_seconds=total,
                        roster_dry=True,dry_since=last_start,return_sha256=filehash(RETURN),
                        publication=pub,pending_publication=not pub))
    print('F22 local',len(records),'of',len(f.UNITS),total,'CPU-seconds')


def confirm():
    """Read-only remote check. No push, scheduling or event acknowledgement."""
    head = parent.git('ls-remote','origin','refs/heads/main').split()[0]
    require(head == parent.git('rev-parse','HEAD') == parent.git('rev-parse','origin/main'), 'Remote changed')
    state = read(CURRENT)
    records, attempts = reconcile()
    require(state['verified_local'] == sorted(records) and state['attempts'] == attempts and
            state['return_sha256'] == filehash(RETURN), 'Refresh local filing first')
    rr.build(check=True)
    paths = [rr.SPECS,rr.DIGEST,RETURN,OPS,f.REG,PUB/'METHODS.md',Path(f.__file__),Path(__file__),
             REPO/'FINDINGS.md',REPO/'results/EVIDENCE_LEDGER.jsonl',PUB.parent/'CLAIMS.md',
             PUB.parent/'CLAIM_LEDGER.json']
    if noise.UNIT in records:
        paths.extend([noise.NOTE, noise.LAUNCHER])
    for u,rec in records.items():
        p = PUB/(u+'.json')
        require(read(p) == rec, 'Changed public aggregate')
        paths.extend([p, rr.OUT/('W15-'+u+'.md'),rr.OUT/('W15-'+u+'.csv'),Path(f.operator(u).__file__)])
    names = sorted({p.resolve().relative_to(REPO).as_posix() for p in paths})
    ids = {s.split('\t')[1]:s.split()[2] for s in parent.git('ls-tree','-r',head,'--',*names).splitlines()}
    hashes = parent.git('hash-object',*names).splitlines()
    require(len(hashes) == len(names) and all(ids.get(n) == h for n,h in zip(names,hashes)), 'Remote mismatch')
    freeze(f.STATE/'published'/(head+'.json'),dict(commit=head,files=ids,units=sorted(records)))
    atomic(CURRENT,dict(state,publication=head,pending_publication=False))
    print(head,len(records),'reports',len(ids),'verified files')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--confirm', action='store_true')
    try:
        if parser.parse_args().confirm:
            confirm()
        else:
            build()
    finally:
        freeze(f.STATE/'overhead'/f'{time.time_ns()}.json',dict(at=now(),cpu_seconds=time.process_time(),kind='filing'))
