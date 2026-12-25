"""R1. Synthetic five-thousand-draw sensitivities and errors-in-variables grids.
DESIGN CHECK (2026-12-25)
Lessons read: LESSONS sections 2 to 5 and CONTROLS sections 1 and 6.
Gates, null/alternative/direction: conditioning on a weak control can bias
null estimates upwards, and extra noise can depress apparent power. Retain
the calibrated measurement laws separately from each reliability setting.
Verdict bands per arm, exhaustive: hold missing evidence and failed banks.
Review every eligible world. Never upgrade the original scientific decisions.
"""
from pathlib import Path
import numpy as np
from runners.stage14.common import REPO,filehash,freeze,atomic,now,read
from .week15 import require,digest
from . import week17 as w,week17_bank as bank,week17_reserve_bank as base
from . import week17_r1_laws as laws,week17_r1_precision as precision


DOC=w.DESIGN/'R1_SENSITIVITY.md'
EVIDENCE=w.STATE/'r1'/'PRECISION.json'
PARENTS=[*base.PARENTS,'DERIVE-emogator','DERIVE-cremad']
MEMORY,FORECAST=6,14000
LEADS=tuple(k for k in w.LEADS if k in base.BANKS)
GRID={f'W17-R1-{level or "original"}-{k}-{label}':(origin,level)
      for level in (None,*laws.LEVELS)
      for origin,(k,label,dose) in base.GRID.items() if level or k in LEADS}
UNITS=list(GRID)
CHUNK=10


def prior():
    require(EVIDENCE.is_file(),'First verify every continuation')
    proof=read(EVIDENCE)
    require(proof['intake']==w.poll(),'Recheck newly delivered sources')
    require(proof['review']==filehash(Path(precision.__file__)) and
            proof['code']==filehash(Path(__file__)),'Reviewer drift')
    return proof


def ready():
    base.ready()
    require(set(base.BANKS)==set(laws.LAWS) and set(w.LEADS)-set(LEADS)=={'WASH-1','PERSON-1'},
            'Protected roster changed')
    proof=prior()
    paths=proof['terminal']
    require(set(paths)==set(base.UNITS),'Incomplete bank evidence')
    for unit,item in paths.items():
        name=item['attempt']
        require((name==unit or (name.startswith(unit+'-repair') and
                name[len(unit+'-repair'):].isdigit())) and
                filehash(w.RAW/name/'COMPLETE.json')==item['sha'] and
                not (w.RAW/name/'FAILED.json').exists(),'Continuation changed')


def inputs(u):
    origin,_=GRID[u]
    item=prior()['terminal'][origin]
    terminal=w.RAW/item['attempt']/'COMPLETE.json'
    require(terminal.resolve().parent.parent==w.RAW.resolve() and filehash(terminal)==item['sha'],
            'Prior proof changed')
    return [DOC,REPO/'tools/week17_r1_slots.py',REPO/'tests/test_week17_r1_laws.py',
            REPO/'tests/test_week17_r1_sensitivity.py',REPO/'tests/test_week17_r1_precision.py',
            w.DESIGN/'R1_PRECISION.md',Path(precision.__file__),Path(laws.__file__),Path(base.__file__),
            Path(laws.paired.__file__),Path(laws.c.__file__),Path(laws.m.__file__),
            Path(laws.temporal.__file__),Path(base.OPS['PERSON-3'].__file__),
            terminal,EVIDENCE,*base.inputs(origin)]


def fixture(u):
    origin,level=GRID[u]
    k,label,dose=base.GRID[origin]
    require(k in laws.LAWS and (level in laws.LEVELS or level is None and k in LEADS),'Invalid setting')
    x=np.arange(18,dtype=float)
    z=laws.measure(x,np.random.default_rng(74),level)
    require(np.isfinite(z).all() and np.array_equal(z,x)==(level is None),'Known measurement')
    seeds={bank.rng(origin,key,j).bytes(16) for j in (0,1,999) for key in ('R1-data','R1-error')}
    require(len(seeds)==6,'Duplicated streams')
    return dict(source=origin,level=level,panels=1000,draws=5000 if k in LEADS else
                (None if k=='DERIVE-2' else 2000),test=digest(z.tolist()))


def evaluate(unit,index,shape=None):
    require(type(index) is int and 0<=index<1000,'Bad panel')
    origin,level=GRID[unit]
    k,label,dose=base.GRID[origin]
    data=bank.rng(origin,'R1-data',index)
    error=bank.rng(origin,'R1-error',index)
    kw={'shape':shape} if k=='DERIVE-1' else {}
    return laws.LAWS[k](label,dose,index,data,error,level,**kw)


def chunk(unit,d,token,j,replay,shape=None):
    require(type(j) is int and 0<=j<1000 and j%CHUNK==0,'Chunk boundary')
    path=d/f'cell-grid-{j:03d}.json'
    if not replay:
        tests=[evaluate(unit,i,shape) for i in range(j,j+CHUNK)]
        freeze(path,dict(unit=unit,review=token,start=j,tests=tests,sha=digest(tests)))
    cell=read(path)
    tests=cell['tests']
    require((cell['unit'],cell['review'],cell['start'])==(unit,token,j) and
            len(tests)==CHUNK and digest(tests)==cell['sha'] and
            all(type(row['call']) is bool and all(np.isfinite(v) for v in row.values()) for row in tests),
            'Invalid grid checkpoint')
    return tests


def assemble(u,d,token,replay=False):
    spec=fixture(u)
    k,label,dose=base.GRID[spec['source']]
    shape=None
    if not replay:
        ready()
        if k=='DERIVE-1':
            shape=base.OPS[k].layout()
        elif k=='DERIVE-2':
            laws.temporal.bind()
    rows=[]
    for j in range(0,1000,CHUNK):
        if not replay:
            atomic(d/'WORK.json',dict(at=now(),completed=j,total=1000))
        rows.extend(chunk(u,d,token,j,replay,shape))
    require(len(rows)==1000 and all(v.keys()==rows[0].keys() for v in rows),'Incomplete sensitivity')
    result=precision.interval(sum(v['call'] for v in rows),1000)
    stats={key:bank.stats([v[key] for v in rows]) for key in sorted(rows[0].keys()-{'call'})}
    return dict(unit=u,sample=1000,rows=[dict(spec,bank=k,world=label,dose=dose,
           counts=result,diagnostics=stats)],limit='Synthetic sensitivity only. No revised decision.')
