"""Resume the DERIVE-2 reduction from five complete, immutable parts.
DESIGN CHECK (2026-12-24)
Lessons read: LESSONS sections 2 to 5 and CONTROLS sections 1 and 6.
Gates, null/alternative/direction: partial banks can hide false positive calls
under the null or falsely depress recovery under the alternative. Verify full
coverage by cell and seed before the original decision function is called.
Verdict bands per arm, exhaustive: hold changed evidence, otherwise retain
the full registered comparison and its original qualification rules.
"""
from pathlib import Path
from runners.stage14.common import REPO, filehash, read, freeze
from . import week17 as w, week17_restore as original
from .week17_restore import UNIT, OLD, PARTS, GRID, KEEP, SPEC, tasks, name, expected, inventory, source
from .week15 import require, digest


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
    for output in ('result','checks','cost'):
        require(done[output+'_sha256']==filehash(d/(output.upper()+'.json')), 'Bad output hash')
    cost = read(d/'COST.json')
    require(cost['reservation_sha256']==filehash(d/'RESERVATION.json') and
            cost['usage_sha256']==filehash(d/'EXECUTE_JOB_USAGE.json') and
            cost['cpu_seconds']==read(d/'EXECUTE_JOB_USAGE.json')['cpu_seconds'], 'Charge')
    checks = read(d/'CHECKS.json')
    require(checks['replayed'] and checks['files']=={p.name:filehash(p) for p in d.glob('cell-*.json')},
            'Replay mismatch')
    approved = read(review)
    require(all(filehash(Path(p))==v for p,v in approved['pins'].items()) and
            set(checks['files'])=={original.name(t) for t in tasks(unit)} and
            read(d/'RESULT.json')['sample']==expected(unit), 'Partition drift')
    return d


def inputs(unit):
    require(unit==UNIT,'Join only')
    paths = [*original.inputs(PARTS[0]),Path(original.__file__),REPO/'tools/week17_rejoin.py',
             REPO/'tests/test_week17_rejoin.py',w.DESIGN/'DERIVE_JOIN.md']
    for part in PARTS:
        d = terminal(part)
        paths.extend(d/(s+'.json') for s in ('RESULT','COST','COMPLETE','CHECKS','RESERVATION'))
    return paths


def fixture(unit):
    require(unit==UNIT,'Join only')
    return dict(original.fixture(unit),assembled_names=digest([name(t) for t in GRID]))


def collect():
    incident = inventory()
    sources = [(UNIT,OLD,GRID[:KEEP],incident['prefix'])]
    for part in PARTS:
        base = terminal(part)
        sources.append((part,base,tasks(part),read(base/'CHECKS.json')['files']))
    seen = set()
    for u,folder,chunks,hashes in sources:
        key = read(folder/'RESERVATION.json')['review']['hash']
        for task in chunks:
            f = original.name(task)
            require(f not in seen and filehash(folder/f)==hashes[f], 'Overlap or changed source')
            seen.add(f)
            cell = original.validate(read(folder/f),u,key,task)
            yield f,cell,hashes[f]
    require(seen==set(map(original.name,GRID)) and len(seen)==1260,'Invalid partition')


def assemble(unit,d,token,replay=False):
    require(unit==UNIT and d!=OLD and d.parent==w.RAW,'Unexpected join')
    original.cal.bind()
    for f,cell,h in collect():
        record = dict(cell,unit=unit,token=token,source_sha256=h)
        if not replay:
            freeze(d/f,record)
        require(read(d/f)==record, 'Join mismatch')
    require({p.name for p in d.glob('cell-*.json')}==set(map(original.name,GRID)), 'Incomplete bank')
    return original.cal.assemble(UNIT,d,token,replay=True)
