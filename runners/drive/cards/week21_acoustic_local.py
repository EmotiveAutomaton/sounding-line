"""Workstation C3 reserve allocation under NR. Synthetic panels only.

DESIGN CHECK (2026-12-31)
Lessons read: LESSONS §§3–5 and CONTROLS §6.
Gates, null/alternative/direction:
Under the null undercounting can hide false calls. Under the alternative
dropping low doses or duplicating high ones can create apparent recovery.
Verdict bands per arm, exhaustive:
Preserve the original <=5% each and <=9% joint null limits, leakage <.10
and both ordered plants >=92.5% at middle dose at all three depths.
Any miss holds the arm. Missing or changed proof stops the handoff.
"""
from . import week21_run as op
from . import week21_acoustic_prepare as nr, week21_shards as shards
from . import week20_geometry as engine, week20_reserve_handoff as prior
from .week21_run import read, sha, need, freeze, now, atomic
from pathlib import Path
import sys
import time

HUMAN, PEAK = False, 4
FILES = list(prior.FILES) + [
    'week20_reserve_handoff.py', 'week21_acoustic_prepare.py',
    'week21_acoustic_queue.py', 'week21_shards.py',
    '../../../tests/test_week21_acoustic_local.py',
    '../../../docs/design/stage-15/week21/ACOUSTIC_W.md',
    '../../../results/phase_2_4_stage_15/WEEK21/ACOUSTIC_DISPATCH.json']
KEY = 'c3'
DEPTH = nr.legacy.bank
BASE = nr.B/'geometry02'/'control'
ROOT = op.LOCAL.parent/'r1-c3'
WORLD = ROOT/'worlds'
ALLOC = nr.WORK/'ALLOCATION.json'
PREFIX = '71f420aa89c7bc8f3ff50a9e7408582b651a22173c4da7ddc3af278a268250b9'
PINS = {
    'calibration': '940a9b00be75aecafcfcd6ebc1a6f102356e5161c84419bc031061e5a50e5746',
    'recount': '197a31849a41c28fc70387eaa7a0fbd28a0c255b46a39a814a538de1421ac740',
    'primary': '8e210dd1fb4287052be28a2af783fd6aa28fb5e234a3b35766e3190a867f4930',
}
TAGS = tuple(f'nr-c3-{n}' for n in range(3))
JOBS = tuple(shards.slices([KEY]))


def eligibility():
    review = read(nr.REVIEW)
    need(review['priority'] == nr.priority() and review['files'] == nr.pins()
         and review['local_fixture'] is True, 'NR review')
    v, stamp = prior.receipt('readback-c3')
    p = prior.LOCAL/'acoustic-c3'
    table = prior.STAGE/'GEOMETRY02_C3_RECOUNT.json'
    a = prior.candidate(p.name, KEY)
    need(dict(calibration=stamp, recount=sha(table), primary=a) == PINS
         and read(p/'REVIEW.json')['parameters']['calibration'] == stamp
         and read(p/'RESULT.json')['checked_folds'] == 11
         and v['source'] == KEY and v['eligible'] is True and v['panels'] == 200
         and v['ticket'] == DEPTH.PARENT and not v['human_fold']
         and not (BASE/KEY/'FAILED.json').exists()
         and v['exit'] == sha(BASE/KEY/'EXIT.json')
         and v['result'] == sha(BASE/KEY/'RESULT.json'), 'C3 provenance')
    d = prior.LOCAL/'depth-fixture'
    test, _ = prior.receipt(d.name)
    need(test['verified'] and test['files'] == nr.legacy.code()
         and read(d/'REVIEW.json')['pins']['runners/drive/cards/week20_depth_check.py']
         == sha(nr.CARDS/'week20_depth_check.py'), 'Depth implementation')
    table = read(table)
    need(table['checkpoints'] == 1600 and all(table[t] == val for t, val in v.items())
         and DEPTH.decide(v['counts'], v['leakage'], 200)['eligible'], 'Recount drift')
    return dict(worlds=PREFIX, **{k:v[k] for k in ('counts','leakage','eligible','result','exit')})


def parent():
    v = eligibility()
    need(nr.legacy.parent.recount_source('geometry02', KEY) == prior.receipt('readback-c3')[0]
         and DEPTH.prefix(KEY, BASE/KEY) == v, 'Parent bytes')
    return v


def allocation():
    return dict(version='NR-W1', parent=DEPTH.PARENT, kernel=DEPTH.ENGINE,
                workstation={KEY:[200,2000]}, width=20, prefix=PREFIX,
                human_fold=False, release=False)


def verify_allocation():
    need(read(ALLOC) == allocation() and not ALLOC.is_symlink(), 'Wrong allocation')
    # Until the batch closes there is no B depth ticket. Any subsequent B
    # projection must exclude the entire source, including unfinished shards.
    other = nr.WORK/'TICKET.json'
    if other.exists():
        t = read(other)
        need(KEY not in t['jobs'] and KEY not in t['prefixes'], 'Overlapping B assignment')


def review(args):
    need(len(args)==1 and args[0] in ('0','1','2'), 'Worker')
    verify_allocation()
    origin = eligibility()
    plan = read(ROOT/'PLAN.json')
    need(plan == blueprint(origin), 'Changed allocation')
    return dict(lane=int(args[0]), plan=sha(ROOT/'PLAN.json'), parent=origin)


def blueprint(origin):
    return dict(allocator=sha(ALLOC), sources=op.pins(sys.modules[__name__]),
                parent=origin, dependencies=PINS, workers=list(TAGS),
                ranges=[list(x) for x in JOBS], human_fold=False, release=False)


def fixture():
    return (len(JOBS) == 90 and JOBS[0] == (KEY,200,220)
            and JOBS[-1] == (KEY,1980,2000) and shards.fixture()
            and nr.legacy.fixture() and engine.fixture())


def prepare():
    op.validate()
    need(op.q.width()==5 and not ROOT.exists() and not nr.WORK.exists()
         and not nr.CONTROL.exists() and not any(op.names(t).exists() for t in TAGS),
         'Wrong gear or existing assignment')
    origin = parent()
    need(fixture(), 'Known answers')
    nr.WORK.mkdir(exist_ok=False)
    freeze(ALLOC, allocation())
    ROOT.mkdir(exist_ok=False)
    WORLD.mkdir()
    (ROOT/'ranges').mkdir()
    freeze(ROOT/'PLAN.json', blueprint(origin))
    for i, tag in enumerate(TAGS):
        op.prepare(tag, 'acoustic_local', [str(i)])
    freeze(ROOT/'REVIEWS.json', {t:sha(op.names(t)/'REVIEW.json') for t in TAGS})


def claim(root, lane, index):
    need(lane in range(3) and index in range(len(JOBS)), 'Lane or index')
    if index < 3 and index != lane:
        return None
    p = root/'ranges'/str(JOBS[index][1])
    try:
        p.mkdir(exist_ok=False)
    except FileExistsError:
        need(p.is_dir() and not p.is_symlink(), 'Claim path')
        return None
    return p


def calculate(folder, job, parent_rec, owner, output, pulse, kernel):
    key, lo, hi = job
    need(job in JOBS and not (folder/'START.json').exists(), 'Duplicate claim')
    freeze(folder/'START.json', dict(at=now(), job=list(job), **owner))
    need(not any((output/f'panel{i:04d}.{j}.{s}').exists()
                 for i in range(lo,hi) for j in range(8) for s in ('json','part')),
         'Unowned checkpoint')
    t0 = time.process_time()
    seal = dict(primaries_complete=True, source=key, readback_verified=True,
                primary_verified=True, parent=parent_rec)
    result = shards.deep_slice(kernel, DEPTH, key, lo, hi, seal, output, pulse)
    proof = dict(at=now(), start=sha(folder/'START.json'), result=result,
                 worker_cpu=time.process_time()-t0)
    freeze(folder/'SLICE.json', proof)
    return sha(folder/'SLICE.json')


def ready():
    verify_allocation()
    need(op.q.width()==5 and not (prior.LOCAL/'STOP').exists()
         and not (ROOT/'YIELD').exists(), 'Gear or stop')
    op.validate()


def execute(d, rec):
    params = rec['parameters']
    lane = params['lane']
    need(d == op.names(TAGS[lane]) and rec['module']=='acoustic_local'
         and rec['parameters']==review(rec['args'])
         and read(ROOT/'REVIEWS.json')[d.name] == sha(d/'REVIEW.json')
         and parent() == params['parent'], 'Launch proof')
    from threadpoolctl import threadpool_info
    pools = threadpool_info()
    need(pools and all(pool['num_threads']==1 for pool in pools), 'Native thread pools')
    owner = dict(tag=d.name, native=sha(d/'NATIVE.json'), plan=params['plan'],
                 review=sha(d/'REVIEW.json'))
    freeze(d/'POOLS.json', dict(pools=[(x['internal_api'],x['num_threads']) for x in pools],
                                version=engine.np.__version__, **owner))
    done = {}
    last = 0.
    def pulse(step):
        nonlocal last
        if time.monotonic()-last >= 12:
            ready()
            atomic(d/'PROGRESS.json', dict(at=now(), finished=len(done), **step))
            last = time.monotonic()
    for index, job in enumerate(JOBS):
        ready()
        folder = claim(ROOT, lane, index)
        if folder is None:
            continue
        last = 0.
        stamp = calculate(folder, job, params['parent'], owner, WORLD, pulse, engine)
        done[str(job[1])] = stamp
        atomic(d/'PROGRESS.json', dict(at=now(), finished=len(done), through=job[2]))
    need(str(JOBS[lane][1]) in done, 'First range missing')
    return dict(plan=params['plan'], source=KEY, ranges=done, release=False, human_fold=False)


def launch():
    ready()
    reviews = read(ROOT/'REVIEWS.json')
    for i,t in enumerate(TAGS):
        d = op.names(t)
        lib, rec = op.verify(d)
        need(lib is sys.modules[__name__] and rec['args']==[str(i)]
             and sha(d/'REVIEW.json')==reviews[t] and not (d/'OWNER.json').exists()
             and not (d/'launcher.log').exists(), 'Re-entry')
    (ROOT/'dispatch').mkdir(exist_ok=False)
    for t in TAGS:
        ready()
        op.launch(t)


if __name__ == '__main__':
    # Ensure the dispatcher imports this library once with its canonical name.
    need(sys.argv[1:] in (['prepare'], ['launch']), 'Operation')
    getattr(op.package('acoustic_local'), sys.argv[1])()
