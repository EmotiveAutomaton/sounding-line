"""Read-only check of the three original W17 R2 blocks on W.

DESIGN CHECK (2026-12-27)
Lessons read: LESSONS sections 2 to 5 and CONTROLS sections 1 and 6.
Gates, null/alternative/direction: missing and doubled partitions bias coverage
downward and upward in either world. Reconcile source groups and attempts.
Verdict bands per arm, exhaustive: missing receipt means pending. Mismatch,
failed attempt or retry requires review. Exact totals permit joint review
only. Never edit worker files, release results, launch work or acknowledge.
"""
import argparse
from collections import Counter
import math

from runners.drive.cards.week15 import digest
from runners.stage14.common import REPO, filehash, read

STATE = REPO / '.agent-state/drive-20261223/week17'
RAW = REPO / 'results/phase_2_4_stage_15/raw/drive-week17-20261223'
CHESS = 'W17-R2-chess-coverage'
ICSI = tuple('W17-R2-icsi-' + str(i) for i in range(1, 5))
SPEECH = tuple('W17-R2-naturalistic-' + str(i) for i in range(1, 6))
BLOCKS = {
    '1798409122027441800': ((CHESS,), '6fbaf02a80e0289090837db1c2e0210a54fc5c7a76804f7c47bee90a14cda010'),
    '1798409371459265900': (ICSI, 'e18d193b594de0241c511dd1ce4813374e923bc5af57b82c80c050880402e3d2'),
    '1798409693827964400': (SPEECH, 'ef5fdc005e04f17e7a5d0df801b17f5a6fad2b9d8e5a8dffa17dcca0419f5c04'),
}


def check(ok, why):
    if not ok:
        raise ValueError(why)


def verify_charge(d, term):
    cost = read(d / 'COST.json')
    usage = read(d / 'EXECUTE_JOB_USAGE.json')
    cpu = cost['cpu_seconds']
    check(term['cost_sha256'] == filehash(d / 'COST.json')
          and cost['usage_sha256'] == filehash(d / 'EXECUTE_JOB_USAGE.json')
          and cost['reservation_sha256'] == filehash(d / 'RESERVATION.json')
          and usage['includes_all_descendants_and_exited_processes']
          and usage['exit_code'] == 0 and math.isfinite(cpu)
          and cpu == usage['cpu_seconds'] >= usage['measured_cpu_seconds'] > 0, 'Charge or exit')
    return cpu


def verify_cells(d, token, result):
    unit = result['unit']
    if unit == CHESS:
        row = read(d / 'cell-census.json')
        data = row['data']
        months = data['months']
        check(row['token'] == token and row['unit'] == unit and row['outcomes'] is False
              and row['release'] is False and len(months) == 2
              and all(sum(m['bands'].values()) == m['games'] > 0 for m in months)
              and result['sample'] == sum(m['games'] for m in months), 'Month census')
        sides = sum(2*m['games'] - m['unidentified_sides'] for m in months)
        check(0 <= data['both_months'] <= data['repeats']['all'] <= data['unique']
              and sides == sum(data['appearances'].values()) + data['unique'] - data['repeats']['all'],
              'Unbalanced appearances')
        return
    totals = Counter()
    cells = sorted(d.glob('cell-*.json'))
    for i, p in enumerate(cells):
        row = read(p)
        if unit in ICSI:
            part = row['data']
            check(p.name == f'cell-{i:03d}.json' and part['index'] == i, 'Meeting ordinal')
            totals.update(part['counts'])
        else:
            part = row['body']
            check(p.name == f'cell-{64*i:05d}.json' and part['offset'] == 64*i
                  and part['totals']['sides'] == 2*min(64, 9362-64*i), 'Pair offset')
            totals.update(part['totals'])
        check(part['token'] == token and digest(part) == row['checksum'], 'Cell drift')
    if unit in ICSI:
        check(dict(totals) == result['coverage']
              and result['sample'] == sum(totals[k+'_signals'] for k in ('turn','unresolved','unassigned')),
              'Meeting coverage')
    else:
        check(len(cells) == 147 and result['summary'] == dict(totals)
              and result['sample'] == totals['sides'] == 18724, 'Pair coverage')


def verify_total(rows):
    expected = {CHESS, *ICSI, *SPEECH}
    check(len(rows) == len(expected) and {r['unit'] for r in rows} == expected, 'Missing or duplicate job')
    meetings = [r for r in rows if r['unit'] in ICSI]
    check(len({r['partition'] for r in meetings}) == 1
          and sum(r['sample'] for r in meetings) == 624
          and [sum(r['coverage'].get(t+'_signals', 0) for r in meetings)
               for t in ('turn','unresolved','unassigned')] == [333, 135, 156], 'Channel scope')
    check(all(r['sample'] == 18724 for r in rows if r['unit'] in SPEECH), 'Pair scope')


def audit():
    checked = []
    blocks = 0
    costs = []
    for block, (units, key) in BLOCKS.items():
        folder = STATE / 'blocks' / block
        plan = read(folder / 'PLAN.json')
        check(plan['approval'] == key == digest(plan['items'])
              and tuple(it['unit'] for it in plan['items']) == units
              and plan['planned'] == len(units), 'Block admission')
        done = folder / 'BLOCK_DONE.json'
        closed = done.exists()
        if closed:
            receipt = read(done)
            check(receipt['block'] == block and receipt['plan'] == filehash(folder / 'PLAN.json')
                  and receipt['states'] == dict.fromkeys(units, 'complete'), 'Block terminal')
            blocks += 1
        for it in plan['items']:
            unit = it['unit']
            d = RAW / unit
            review = STATE / 'reviews' / it['review']
            spec = read(review)
            reservation = read(d / 'RESERVATION.json')
            check(it['attempt'] == unit == spec['unit'] == spec['attempt'] == reservation['unit']
                  and reservation['block'] == block and reservation['review'] == it
                  and reservation['threads'] == spec['threads'] == 1
                  and it['hash'] == filehash(review) and it['review'] == digest(spec)+'.json',
                  'Review or reservation')
            check(not (d / 'FAILED.json').exists() and not (folder / (unit+'-hold.json')).exists()
                  and not any(RAW.glob(unit+'-repair*')), 'Reconcile failed or additional attempts')
            if not (d / 'COMPLETE.json').exists():
                check(not closed, 'Incomplete terminal set')
                continue
            start = read(d / 'START.json')
            term = read(d / 'COMPLETE.json')
            check(start['review'] == it and start['native'] == plan['owner']
                  and start['reservation_sha256'] == filehash(d / 'RESERVATION.json')
                  and start['gear'] == 2 and start['threads'] == 1
                  and all(n == 1 for _, n in read(d / 'THREADS.json')['pools']), 'Execution profile')
            check(term['unit'] == unit and term['review'] == it['hash'] and term['verified'] is True
                  and term['checks_sha256'] == filehash(d / 'CHECKS.json')
                  and term['result_sha256'] == filehash(d / 'RESULT.json'), 'Terminal drift')
            costs.append(verify_charge(d, term))
            result = read(d / 'RESULT.json')
            checks = read(d / 'CHECKS.json')
            files = {p.name: filehash(p) for p in d.glob('cell-*.json')}
            check(result['unit'] == unit and result['rows'] == [dict(checked=True, release=False)]
                  and checks['replayed'] is True and files and checks['files'] == files,
                  'Replay or inventory')
            if unit == CHESS:
                check(set(files) == {'cell-census.json'}, 'Chess inventory')
            verify_cells(d, it['hash'], result)
            checked.append(result)
    if blocks == len(BLOCKS):
        verify_total(checked)
        check(sum(len(list((RAW / unit).glob('cell-*.json'))) for unit in ICSI) == 75, 'Meeting count')
        return dict(state='ready for joint source review', jobs=len(checked), blocks=blocks,
                    child_cpu_seconds=math.fsum(costs))
    return dict(state='pending', jobs=len(checked), blocks=blocks)


def fixture():
    rows = [dict(unit=CHESS)]
    for i, unit in enumerate(ICSI):
        a, b, c = (84 if i == 0 else 83), (33 if i == 0 else 34), 39
        rows.append(dict(unit=unit, sample=a+b+c, partition='test',
                         coverage=dict(turn_signals=a, unresolved_signals=b, unassigned_signals=c)))
    rows.extend(dict(unit=u, sample=18724) for u in SPEECH)
    verify_total(rows)
    for bad in (rows[:-1], rows[:-1]+[rows[-2]], rows[:-1]+[dict(rows[-1], sample=18722)],
                [rows[0], dict(rows[1], partition='changed'), *rows[2:]],
                [rows[0], dict(rows[1], coverage=dict(rows[1]['coverage'], turn_signals=83)), *rows[2:]]):
        try:
            verify_total(bad)
        except ValueError:
            continue
        raise AssertionError('Damaged fixture accepted')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--status', action='store_true', help='Allow incomplete blocks')
    args = parser.parse_args()
    fixture()
    state = audit()
    print(state)
    if state['state'] == 'pending' and not args.status:
        raise SystemExit(2)
