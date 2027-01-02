"""W20 • Independently verify the second DICES control return on W.

DESIGN CHECK (2026-12-29)
Lessons read: LESSONS §§2–5, CONTROLS §6.
Gates, null/alternative/direction:
Under the null an intact handoff reproduces all calls, invalid counts and
decisions. Under the alternative a corrupted tally, changed binary or wrong
worker must fail verification. Dropping a null biases toward a false pass.
An invalid fit cannot count as successful recovery or as a passed null.
Verdict bands per arm, exhaustive:
Check both 200 by 5 censuses. Per-null maxima 10, combined maximum 18,
monotone recovery and middle dose >=170 with no invalid cells qualify.
Otherwise retain a hold. Reject missing, corrupt or extra fields. No
rater identifiers, responses, estimates or new source access on W.
"""
import math
from . import week20_rater_fixture as bundle
from .week20_source import need, read, sha, completed

FILES = bundle.FILES + ['week20_rater_fixture.py']
HUMAN = False
PEAK = 1
DIGEST = '7979a7f3a989b312bdb0feb7bc5164185b4e7dead1c4925251dedafdd5df5a3c'
MODES = ('midpoint', 'slope')


def verify_ticket():
    folder = bundle.remote.SPARK / 'dices02'
    receipt = completed('rater-fixture')
    ticket = folder / 'TICKET.json'
    need(sha(ticket) == DIGEST and read(ticket) == bundle.expected(), 'DICES contract')
    need(receipt['verified'] and receipt['package'] == sha(folder / 'week20_dices.py')
         == read(ticket)['files']['week20_dices.py'], 'DICES code')
    return folder / 'control'


def census(row):
    need(type(row) is dict and set(row) == {'proof','counts','invalid','eligible'}, 'Fields')
    panels = row['proof']
    need(type(panels) is list and len(panels) == 200, 'Panel count')
    counts, invalid = [0]*5, [0]*5
    for panel in panels:
        need(type(panel) is list and len(panel) == 5, 'World count')
        for j, call in enumerate(panel):
            need(type(call) is int and -1 <= call <= 1, 'Call')
            if call < 0:
                invalid[j] += 1
            elif call:
                counts[j] += 1
    for key, observed in [('counts', counts), ('invalid', invalid)]:
        need(observed == row[key] and all(type(x) is int for x in row[key]), 'Census drift')
    nulls, planted = counts[:2], counts[2:]
    eligible = (sum(invalid) == 0 and max(nulls) <= 10 and sum(nulls) <= 18
                and sorted(planted) == planted and planted[1] >= 170)
    need(eligible is row['eligible'], 'Decision drift')
    return dict(counts=counts, invalid=invalid, eligible=eligible)


def validate(start, child, progress, outcome, exit0, end, digest):
    need(set(outcome) == {'source','scope','release','human_fold','panels','measures'}
         and outcome['source'] == 'dices' and outcome['scope'] == 'secondary calibration'
         and outcome['release'] is outcome['human_fold'] is False and outcome['panels'] == 200
         and set(outcome['measures']) == set(MODES), 'Output scope')
    need(start['ticket'] == end['ticket'] == DIGEST and start['jobs'] == ['dices']
         and end['exits'] == {'dices': exit0} and end['release'] is False
         and exit0['exit'] == 0 and exit0['result'] == digest
         and 0 < exit0['cpu_seconds'] < math.inf, 'Exit')
    need(0 < start['at'] <= child['at'] <= progress['at'] <= exit0['at'] <= end['at'] < math.inf,
         'Chronology')
    worker = progress['worker']
    for k in ('pid','start_ticks'):
        need(type(worker[k]) is int and worker[k] == child['native'][k] > 0, 'Native worker')
    need(worker['threads'] == 1 and progress['measure'] == 'slope'
         and progress['completed'] == 200, 'Unfinished')
    return {mode:census(outcome['measures'][mode]) for mode in MODES}


def inspect_return():
    root = verify_ticket()
    worker = root / 'dices'
    need(not any((p/'FAILED.json').exists() for p in (root, worker)), 'Failed batch')
    paths = [root/'START.json', worker/'START.json', worker/'PROGRESS.json',
             worker/'RESULT.json', worker/'EXIT.json', root/'BLOCK_DONE.json']
    need(all(p.resolve(strict=True) == p and p.stat().st_size <= 65536 for p in paths), 'File')
    pins = list(map(sha, paths))
    measures = validate(*map(read, paths), pins[3])
    need(pins == list(map(sha, paths)), 'Concurrent change')
    return dict(ticket=DIGEST, receipts=pins, measures=measures, panels=200,
                human_fold=False, release=False)


def fixture():
    from copy import deepcopy
    def rows(v, ok):
        return dict(proof=[[int(i<n) for n in v] for i in range(200)],
                    counts=v, invalid=[0]*5, eligible=ok)
    primary = rows([10,8,140,170,190], True)
    secondary = rows([9,9,140,170,190], False)
    secondary['proof'][199][0] = -1
    secondary['invalid'][0] = 1
    data = dict(source='dices', scope='secondary calibration', human_fold=False,
                release=False, panels=200, measures=dict(midpoint=primary, slope=secondary))
    identity = dict(pid=123, start_ticks=555, threads=1)
    exit0 = dict(at=4, result='sample', exit=0, cpu_seconds=1.)
    args = [dict(at=1, ticket=DIGEST, jobs=['dices']), dict(at=2, native=identity),
            dict(at=3, worker=identity.copy(), measure='slope', completed=200),
            data, exit0, dict(at=5, ticket=DIGEST, release=False, exits={'dices':exit0}), 'sample']
    result = validate(*args)
    need(result['midpoint']['eligible'] and not result['slope']['eligible'], 'Boundary')
    for v in ([10,9,140,170,190],[11,5,140,170,190],[6,6,140,169,190],[7,7,140,180,179]):
        need(not census(rows(v, False))['eligible'], 'Missed hold')
    for kind in range(7):
        x = deepcopy(args)
        row = x[3]['measures']['midpoint']
        if kind == 0: x[2]['worker']['start_ticks'] += 1
        if kind == 1: x[6] = 'different'
        if kind == 2: row['proof'].pop()
        if kind == 3: row['proof'][0][0] = True
        if kind == 4: row['counts'][0] -= 1
        if kind == 5: x[3]['measures']['slope']['eligible'] = True
        if kind == 6: x[3]['other'] = []
        try:
            validate(*x)
        except ValueError:
            continue
        raise ValueError('Accepted bad receipt')
    return True


def review(args):
    need(args in (['check'], ['dices02']), 'Unknown operation')
    verify_ticket()
    if args == ['check']:
        return dict(ticket=DIGEST)
    return dict(ticket=DIGEST, receipts=inspect_return()['receipts'])


def execute(d,rec):
    if rec['args'] == ['check']:
        return dict(verified=fixture(), ticket=DIGEST, release=False,
                    human_fold=False, scope='constructed receipt only')
    return inspect_return()
