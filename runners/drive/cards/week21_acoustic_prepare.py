"""W-only preparation and readback of the NR scheduler. No launch or transfer.

DESIGN CHECK (2026-12-30)
Lessons read: LESSONS §§2–5 and CONTROLS §6.
Gates, null/alternative/direction:
Under the null, the independently counted false calls must stay at or
below 5 percent per arm and 9 percent combined. Under the alternative,
ordered recovery must reach 92.5 percent at the middle dose in both plants.
Lost null calls bias toward admission and lost planted calls toward a miss.
Any missing or duplicated native receipt invalidates the cost and census.
Verdict bands per arm, exhaustive:
The existing W ticket and all three independent depth decisions must
reproduce. Require exact ownership, costs and data hashes or stop.
"""
from collections import Counter
from pathlib import Path
import sys
from . import week20_depth_check as legacy
from . import week21_acoustic_queue as queue
from . import week21_shards as shards

CARDS = Path(__file__).resolve().parent
W21 = legacy.LOCAL.parents[2]/'WEEK21'
B = legacy.parent.SPARK
WORK = B/'geometry-r1'
CONTROL = B/'geometry-r1-nr'
REVIEW = W21/'ACOUSTIC_DISPATCH.json'
sha, need, read = queue.digest, queue.need, queue.read


def priority():
    expected = {
        'ROW_STATUS.json': 'ede693e5fdb3ad172877f6dfabf5bbfd2b44d6494512a63a35b8eeab8a254536',
        'RESERVE_VERIFIED.json': '06798cba6ea423743d3c6c9ef106fb79c2bed55f716cd5ccfb755f2b24968a18',
        'R1_SLICES.json': '724519258c6be8d0c61bb798c21c04c18607fc992ce26a982448ea5c17b7430c',
    }
    for name, pin in expected.items():
        need(sha(W21/name) == pin, 'Recheck Week 21 priority and review')
    status = read(W21/'ROW_STATUS.json')
    reserve = read(W21/'RESERVE_VERIFIED.json')
    need(status['local'] == status['total'] == len(status['positions']) == 62
         and Counter(row[0] for row in status['positions'].values()) ==
             {'local': 55, 'closed': 7}
         and len(reserve['verified']['fixed']) == 5
         and reserve['terminal'] == sha(W21/'private/workstation/reserve-reconciliation/BLOCK_DONE.json')
         and reserve['release'] is False, 'Incomplete priority receipts')
    need(sha(CARDS/'week21_shards.py') == queue.SHARDS
         and sha(CARDS/'week20_depth.py') == queue.DEPTH and shards.fixture()
         and legacy.fixture(), 'Construction checks')
    return expected


def pins():
    return {p.name: sha(p) for p in (
        CARDS/'week20_depth_check.py', CARDS/'week21_shards.py', Path(__file__),
        CARDS/'week21_acoustic_queue.py',
        CARDS.parents[2]/'docs/design/stage-15/week21/ACOUSTIC_SLICES.md',
        CARDS.parents[2]/'tests/test_week21_acoustic_queue.py')}


def proposal():
    review = read(REVIEW)
    need(review['files'] == pins() and review['priority'] == priority()
         and review['local_fixture'] is True, 'Review or fixture changed')
    # Read the original reviewed W ticket builder on every entry, even reentry.
    need(not (B/'geometry02/control/FAILED.json').exists()
         and (B/'geometry02/control/BLOCK_DONE.json').is_file(), 'Pending geometry02')
    return legacy.ticket()


def prepare():
    ticket = proposal()
    if not WORK.exists():
        legacy.prepare()
    need(read(WORK/'TICKET.json') == ticket, 'Prior ticket differs')
    seal = queue.plan(sha(WORK/'TICKET.json'), sha(CARDS/'week21_acoustic_queue.py'))
    if not CONTROL.exists():
        CONTROL.mkdir()
        legacy.freeze(CONTROL/'PLAN.json', seal)
    need(read(CONTROL/'PLAN.json') == seal, 'Prior scheduler differs')
    return sha(CONTROL/'PLAN.json')


def audit():
    ticket = proposal()
    pin = sha(CONTROL/'PLAN.json')
    root = WORK/'control'
    intro, end = read(root/'START.json'), read(root/'BLOCK_DONE.json')
    need(read(WORK/'TICKET.json') == ticket and read(CONTROL/'PLAN.json') ==
         queue.plan(sha(WORK/'TICKET.json'), sha(CARDS/'week21_acoustic_queue.py'))
         and pin == end['plan'] == intro['plan'] and end['release'] is False
         and set(end['exits']) == set(ticket['jobs']) and end['ticket'] == intro['ticket']
         and intro['ticket'] == sha(WORK/'TICKET.json')
         and not any((root/n).exists() for n in ('FAILED.json', 'HOLD.json')),
         'Unverified block')
    verified = {}
    for k in ticket['jobs']:
        d = root/k
        start, last = read(d/'START.json'), read(d/'PROGRESS.json')
        status = read(d/'EXIT.json')
        rows, cost, stamps = queue.entries(shards, root, k, pin)
        need(end['exits'][k] == status and start['job'] == [k,2000,2000]
             and start['plan'] == pin and queue.same(status['native'], last['worker'])
             and queue.same(start['native'], status['native'])
             and status['start'] == sha(d/'START.json')
             and status['progress'] == sha(d/'PROGRESS.json')
             and status['slices'] == sha(d/'SLICES.json')
             and read(d/'SLICES.json') == dict(plan=pin, cpu_seconds=cost, receipts=stamps)
             and status['reduction_cpu'] > 0 and status['cpu_seconds'] == cost + status['reduction_cpu']
             and status['at'] <= end['at'], 'Source cost or identity')
        result = shards.merge(legacy.bank, k, ticket['prefixes'][k], d, rows)
        need(result == read(d/'RESULT.json'), 'Changed ordered stream')
        verified[k] = legacy.audit(k)
    return verified


if __name__ == '__main__':
    need(sys.argv[1:] in (['check'], ['prepare'], ['audit']), 'Operation')
    if sys.argv[1] == 'check':
        print('Confirmed eligible sources', proposal()['jobs'])
    elif sys.argv[1] == 'prepare':
        print(prepare())
    else:
        print('Verified on W', sorted(audit()))
