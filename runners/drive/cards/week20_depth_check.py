"""Week 20 R1 • Dimension-only acoustic continuation from a verified parent.

DESIGN CHECK (2026-12-29)
Lessons read: LESSONS §§2–5 and CONTROLS §6.
Gates, null/alternative/direction:
Under the null, spurious selection stays below the individual and joint
maxima. Under the alternative, sparse and switching recovery must each
increase or stay level and reach 92.5 percent at the middle dose. Excess
null calls or leakage bias toward a positive claim. Loss of a planted world
or loss of recovery can conceal a real contrast.
Verdict bands per arm, exhaustive:
At 200, 1000, 2000 use the inclusive 5 percent and 9 percent of panel-count
limits for each and combined nulls. Require leakage strictly below .10 at
each depth. A miss holds the dependent comparison. Missing worlds or
changed inputs stop execution. No failed parent, no human data and no
resampling of the first 200 panels.
"""
from . import week20_depth as bank
from . import week20_readback as parent
from .week20_run import HERE, need, sha, read, freeze, LOCAL
from .week20_source import completed

FILES = parent.FILES + ['week20_depth.py', 'week20_readback.py']
HUMAN = False
PEAK = 1
ATTEMPT = 'geometry-r1'


def code():
    t = parent.ticket('geometry02')
    need(t['files'] == {'week20_geometry.py':bank.ENGINE, 'week20_spark.py':bank.SENSOR}
         and parent.DIGESTS['geometry02'] == bank.PARENT and t['jobs'] == list(bank.SOURCES),
         'Wrong W20 kernel')
    return dict(t['files'], **{'week20_depth.py': sha(HERE/'week20_depth.py')})


def ticket():
    """Seal only after the primary block, W recounts and eligible W primaries."""
    pins = code()
    v = completed('depth-fixture')
    need(v['verified'] and v['files'] == pins
         and read(LOCAL/'depth-fixture/REVIEW.json')['pins'][
             'runners/drive/cards/week20_depth_check.py'] == sha(HERE/'week20_depth_check.py'),
         'Unverified implementation')
    root = parent.SPARK/'geometry02/control'
    end = read(root/'BLOCK_DONE.json')
    need(not (root/'FAILED.json').exists() and end['ticket'] == bank.PARENT
         and end['release'] is False and set(end['exits']) == set(bank.SOURCES), 'Parent terminal')
    prefixes = {}
    for key in bank.SOURCES:
        tag = 'readback-'+key
        receipt = completed(tag)
        need(receipt == parent.recount_source('geometry02',key)
             and read(root/key/'EXIT.json') == end['exits'][key], 'Unreconciled source')
        if not receipt['eligible']:
            continue
        # Validate primary dependency on W. No human figure or identifier in ticket.
        d = LOCAL/('acoustic-'+key)
        candidate = completed(d.name)
        need(candidate['source'] == key and candidate['human_fold'] and not candidate['release']
             and candidate['candidate'] == sha(d/'CANDIDATE.json')
             and read(d/'REVIEW.json')['parameters']['calibration'] == sha(LOCAL/tag/'BLOCK_DONE.json'),
             'Primary incomplete')
        prefixes[key] = bank.prefix(key,root/key)
    need(prefixes, 'No passing acoustic calibration')
    return dict(attempt=ATTEMPT,batch='geometry-depth',threads=1,gear=2,panels=2000,
                parent=bank.PARENT,files=pins,jobs=list(prefixes),prefixes=prefixes,
                outcomes=False,gpu=False)


def prepare():
    payload = ticket()
    folder = parent.SPARK/ATTEMPT
    folder.mkdir(exist_ok=False)
    freeze(folder/'TICKET.json',payload)
    need(payload == read(folder/'TICKET.json'), 'Ticket readback')
    return sha(folder/'TICKET.json')


def recount(rows, leakage):
    n = len(rows)
    need(n in bank.DEPTHS and len(leakage) == n and all(len(r)==8 for r in rows),
         'Census')
    totals = list(map(sum,zip(*rows)))
    scale = n//200
    passed = max(leakage) < .10 and max(totals[:2]) <= 10*scale and sum(totals[:2]) <= 18*scale
    for start in (2,5):
        low, mid, high = totals[start:start+3]
        passed = passed and low <= mid <= high and mid >= 185*scale
    return dict(counts=totals,leakage=max(leakage),eligible=passed)


def audit(key):
    import hashlib
    import math
    folder = parent.SPARK/ATTEMPT
    t = ticket()
    need(read(folder/'TICKET.json') == t and key in t['jobs'], 'Deep ticket')
    sig = sha(folder/'TICKET.json')
    root = folder/'control'
    d = root/key
    need(not (d/'FAILED.json').exists(), 'Failed source')
    intro = read(root/'START.json')
    start = read(d/'START.json')
    status = read(d/'PROGRESS.json')
    end = read(d/'EXIT.json')
    need(intro['ticket'] == sig and intro['jobs'] == t['jobs']
         and end['exit'] == 0 and end['result'] == sha(d/'RESULT.json')
         and 0 < end['cpu_seconds'] < math.inf and status['completed'] == 2000
         and status['worker']['threads'] == 1 and all(
             status['worker'][k] == start['native'][k] > 0 for k in ('pid','start_ticks'))
         and intro['at'] <= start['at'] <= status['at'] <= end['at'], 'Native exit')
    records, leakage, depths, roots = [], [], {}, {}
    first = 0
    for target in bank.DEPTHS:
        home = parent.SPARK/'geometry02/control'/key if first == 0 else d
        dig = hashlib.sha256()
        for i in range(first,target):
            calls = []
            for j in range(8):
                path = home/f'panel{i:04d}.{j}.json'
                dig.update(bytes.fromhex(sha(path)))
                rec = read(path)
                v = bank.world(rec,key,i,j)
                calls.append(v['call'])
                if j == 0:
                    leakage.append(v['leakage'])
            records.append(calls)
        roots[str(target)] = dig.hexdigest()
        depths[str(target)] = recount(records,leakage)
        first = target
    eligible = all(v['eligible'] for v in depths.values())
    expected = dict(source=key, depths=depths, roots=roots, panels=2000, parent=t['prefixes'][key],
                    eligible=eligible, release=False, human_fold=False)
    need(read(d/'RESULT.json') == expected and roots['200'] == t['prefixes'][key]['worlds']
         and end['result'] == sha(d/'RESULT.json'), 'Deep decision drift')
    return dict(verified=True, source=key, eligible=eligible, depths=depths,
                ticket=sig, result=end['result'], exit=sha(d/'EXIT.json'),
                cpu_seconds=end['cpu_seconds'], release=False, human_fold=False)


def fixture():
    need(bank.fixture(), 'Depth fixture')
    for n in bank.DEPTHS:
        for values in ([10,8,172,185,200,154,185,191], [10,9,172,185,200,154,185,191],
                       [11,6,172,185,200,154,185,191], [9,9,172,184,200,154,185,191],
                       [9,9,172,185,200,154,185,184]):
            v = [j*(n//200) for j in values]
            rows = [[int(i<k) for k in v] for i in range(n)]
            for leak in (.099,.1):
                need(recount(rows,[leak]*n) == bank.decide(v,leak,n), 'Recount')
    return True


def review(args):
    if args == ['check']:
        return dict(files=code())
    key, = args
    need(key in bank.SOURCES, 'Source')
    d = parent.SPARK/ATTEMPT
    need(read(d/'TICKET.json') == ticket(), 'Parents')
    return dict(ticket=sha(d/'TICKET.json'),native=sha(d/'control'/key/'EXIT.json'))


def execute(d,rec):
    if rec['args'] != ['check']:
        return audit(*rec['args'])
    data = dict(call=0,leakage=0.,stable=1.,void=.4,corner=.7,tail=.01,deblur=.1)
    def fake(path,i,arm):
        freeze(path,dict(code=bank.ENGINE,source='c3',index=i,arm=arm,stats=data))
    folder = d/'work'
    a = [0]*8
    test = bank.collect('c3',folder,200,202,a,0.,fake)
    need(test == bank.collect('c3',folder,200,202,a,0.), 'Checkpoint reuse')
    for key, first, last, create in [('a2',200,202,None), ('c3',200,203,None), ('c3',0,1,fake)]:
        try:
            bank.collect(key,folder,first,last,a,0.,create)
        except ValueError:
            continue
        raise ValueError('Accepted changed or incomplete input')
    return dict(files=code(), verified=fixture(), release=False,human_fold=False,
                scope='constructed controls and checkpoint reuse only')
