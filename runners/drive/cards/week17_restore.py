"""Reconstruct the interrupted DERIVE-2 bank without changing the experiment.
DESIGN CHECK (2026-12-24)
Lessons read: LESSONS sections 2 to 5 and CONTROLS sections 1 and 6.
Gates, null/alternative/direction: partial banks can hide false positive calls
under the null or falsely depress recovery under the alternative. Verify full
coverage of the 200 original index seeds per world in either direction.
Verdict bands per arm, exhaustive: incomplete coverage holds the bank.
Only the original full-bank reducer can return a calibration decision.
"""
import math
from pathlib import Path
import time
from runners.stage14.common import REPO, filehash, read, freeze
from . import week17 as w, week17_cal_derive_2 as cal
from .week15 import require, digest

UNIT = 'W17-DERIVE-2-cal'
OLD = w.RAW/UNIT
ROOT = w.STATE/'derive-recovery'
SPEC = w.DESIGN/'DERIVE_RECOVERY.md'
PARTS = [UNIT+'-part'+str(j) for j in range(5)]
GRID = [(name, dose, start, 1 if not start else 10 if start==1 else start+10)
        for name,dose in cal.WORLDS for start in [0,1,*range(10,200,10)]]
KEEP = 1060
INCIDENT = 'b61b3d2d4339f86e55ab9bd9327e2bc1e580490a38c4c03535ff4a9aedeaf53c'


def qualification():
    return dict(implementation=filehash(Path(__file__)), design=filehash(SPEC),
                tests=filehash(REPO/'tests/test_week17_restore.py'),
                launcher=filehash(REPO/'tools/week17_restore.py'), incident=INCIDENT, passed=4)


def tasks(unit):
    return GRID if unit==UNIT else GRID[KEEP+PARTS.index(unit)::len(PARTS)]


def expected(unit):
    return sum(b-a for _,_,a,b in tasks(unit))


def name(task):
    return f'cell-{task[0]}-{task[2]:03d}.json'


def validate(cell, unit, token, task):
    label,dose,a,b = task
    tests = cell['tests']
    require((cell['unit'],cell['token'],cell['label'],cell['dose'],cell['start'])==
            (unit,token,label,dose,a) and len(tests)==b-a and
            digest(tests)==cell['simulation_sha256'] and math.isfinite(cell['cpu']) and cell['cpu']>=0
            and all(type(t['call']) is bool and all(math.isfinite(x) for x in t.values()) for t in tests),
            'Invalid chunk '+name(task))
    return cell


def source():
    require(filehash(OLD/'INTERRUPTED.json')==INCIDENT, 'Inventory drift')
    incident = read(OLD/'INTERRUPTED.json')
    item = incident['review']
    review = w.STATE/'reviews'/item['review']
    fail, cost = read(OLD/'FAILED.json'), read(OLD/'COST.json')
    require(item==read(OLD/'RESERVATION.json')['review'] and item['unit']==item['attempt']==UNIT
            and item['hash']==filehash(review)==fail['review'] and not (OLD/'COMPLETE.json').exists()
            and fail['cost_sha256']==filehash(OLD/'COST.json') and cost['incident_sha256']==INCIDENT
            and cost['reservation_sha256']==filehash(OLD/'RESERVATION.json')
            and cost['progress_sha256']==filehash(OLD/'PROGRESS.json')
            and cost['cpu_seconds']==incident['last_sample']['cpu_seconds'] and not cost['final_total_known'],
            'Original review or incident mismatch')
    return incident,review


def inventory():
    incident,review = source()
    original = read(review)
    require(all(filehash(Path(p))==h for p,h in original['pins'].items()) and
            original['fixture']==cal.fixture(UNIT), 'Changed original inputs')
    prefix = {p.name:filehash(p) for p in OLD.glob('cell-*.json')}
    require(prefix==incident['prefix'] and set(prefix)=={name(t) for t in GRID[:KEEP]} and
            incident['retained_panels']==expected(UNIT)-sum(map(expected,PARTS))==10090,
            'Bad prefix')
    for task in GRID[:KEEP]:
        validate(read(OLD/name(task)),UNIT,incident['review']['hash'],task)
    return incident


def terminal(unit):
    candidates = [d.parent for d in w.RAW.glob(unit+'*/COMPLETE.json')
                  if d.parent.name==unit or d.parent.name.removeprefix(unit+'-repair').isdigit()]
    require(unit in [*PARTS,UNIT] and len(candidates)==1, 'Missing or duplicate completion')
    d = candidates[0]
    done = read(d/'COMPLETE.json')
    res = read(d/'RESERVATION.json')
    item = res['review']
    review = w.STATE/'reviews'/item['review']
    require(done['verified'] and item['unit']==done['unit']==unit and item['attempt']==d.name
            and item['hash']==done['review']==filehash(review) and not (d/'FAILED.json').exists(),
            'Unverified completion')
    for name in ('result','checks','cost'):
        require(done[name+'_sha256']==filehash(d/(name.upper()+'.json')), 'Bad output hash')
    cost = read(d/'COST.json')
    require(cost['reservation_sha256']==filehash(d/'RESERVATION.json') and
            cost['usage_sha256']==filehash(d/'EXECUTE_JOB_USAGE.json') and
            cost['cpu_seconds']==read(d/'EXECUTE_JOB_USAGE.json')['cpu_seconds'], 'Charge')
    checks = read(d/'CHECKS.json')
    require(checks['replayed'] and checks['files']=={p.name:filehash(p) for p in d.glob('cell-*.json')},
            'Replay mismatch')
    approved = read(review)
    require(all(filehash(Path(p))==v for p,v in approved['pins'].items()) and
            set(checks['files'])=={name(t) for t in tasks(unit)} and
            read(d/'RESULT.json')['sample']==expected(unit), 'Partition drift')
    return d


def inputs(unit):
    _,original = source()
    paths = [SPEC, REPO/'tools/week17_restore.py', REPO/'tests/test_week17_restore.py',
             Path(cal.__file__), original, *map(Path,read(original)['pins']),
             *(OLD/(s+'.json') for s in ('INTERRUPTED','FAILED','COST','RESERVATION','PROGRESS'))]
    if unit==UNIT:
        for part in PARTS:
            d = terminal(part)
            paths.extend(d/(key+'.json') for key in ('RESULT','COST','COMPLETE','CHECKS','RESERVATION'))
    return paths


def fixture(unit):
    require(unit in [UNIT,*PARTS] and len(GRID)==len(set(map(name,GRID)))==1260 and
            sorted(t for u in PARTS for t in tasks(u))==sorted(GRID[KEEP:])
            and expected(UNIT)==12000 and sum(map(expected,PARTS))==1910, 'Bad continuation')
    return dict(original=cal.fixture(UNIT), incident=INCIDENT,
                assignment=digest(tasks(unit)), panels=expected(unit))


def generate(task,unit,token):
    label,dose,a,b = task
    stamp = time.process_time()
    tests = [cal.panel(label,dose,i,cal.b.rng(UNIT,label,i)) for i in range(a,b)]
    return dict(unit=unit,token=token,label=label,dose=dose,start=a,tests=tests,
                simulation_sha256=digest(tests),cpu=time.process_time()-stamp)


def assemble(unit,d,token,replay=False):
    cal.bind()
    if unit in PARTS:
        rows = []
        for task in tasks(unit):
            f = d/name(task)
            if not replay:
                freeze(f,generate(task,unit,token))
            cell = validate(read(f),unit,token,task)
            rows.append(dict(chunk=f.name,panels=len(cell['tests']),digest=cell['simulation_sha256']))
        require({p.name for p in d.glob('cell-*.json')}=={r['chunk'] for r in rows}, 'Stray chunk')
        return dict(unit=unit,sample=expected(unit),rows=rows,limit='Execution partition only')
    require(unit==UNIT and d!=OLD, 'Bad reducer')
    incident = inventory()
    sources = [(UNIT,OLD,GRID[:KEEP],incident['prefix'])]
    for part in PARTS:
        base = terminal(part)
        sources.append((part,base,tasks(part),read(base/'CHECKS.json')['files']))
    for u,folder,chunks,hashes in sources:
        key = read(folder/'RESERVATION.json')['review']['hash']
        for task in chunks:
            src,dst = folder/name(task),d/name(task)
            old = validate(read(src),u,key,task)
            require(hashes[src.name]==filehash(src), 'Changed chunk')
            joined = dict(old,unit=unit,token=token,source_sha256=hashes[src.name])
            if not replay:
                freeze(dst,joined)
            require(read(dst)==joined, 'Join mismatch')
    require({p.name for p in d.glob('cell-*.json')}==set(map(name,GRID)), 'Incomplete bank')
    return cal.assemble(UNIT,d,token,replay=True)
