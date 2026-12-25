"""Out-of-component paired forecasts at one and five seconds for DERIVE-2.
DESIGN CHECK (2026-12-25)
Lessons read: LESSONS sections 2 to 5 and CONTROLS sections 1 and 6.
Gates, null/alternative/direction: enforce the two masks before fitting
and compare the same sides against both rivals on the same holdouts.
Verdict bands per arm, exhaustive: reject drift. Withhold for a failed
null, common scale or unavailable fold. Keep eligible outputs local.
"""
from pathlib import Path
import numpy as np
from runners.stage14.common import read,freeze,now,atomic
from .week15 import require,digest
from . import week17_dyad_clock as clock

c=clock.c
w=c.w
PARENTS=c.PARENTS
MEMORY,FORECAST=4,600
GRID={f'W17-DERIVE-2-call-at{h}-{fold}':(h,fold) for h in (1,5) for fold in range(4)}
UNITS=list(GRID)


def inputs(u):
    require(u in GRID,'Forecast scope')
    return (clock.inputs(clock.UNITS[0])+[Path(clock.__file__)]+clock.outputs(clock.UNITS)
            +[w.RAW/k/f for k in clock.UNITS for f in ('cell-paired.json','paired.npy')])


def ready():
    keep=clock.ready()
    for u in clock.UNITS:
        d=clock.auth.engineering(u)
        result=read(d/'RESULT.json')
        require(clock.assemble(u,d,read(d/'COMPLETE.json')['review'],True)==result,
                'Measurement replay')
        row,=result['rows']
        require(row['methods']==keep and not row['unsupported'],'Changed eligibility or support')
    return keep


def measurements(keep):
    x=np.empty((1065,2,21,14))
    seen=[]
    for i,u in enumerate(clock.UNITS):
        d=clock.auth.engineering(u)
        cell=read(d/'cell-paired.json')
        require(cell['calls']==clock.offsets(i) and cell['methods']==keep
                and not cell['missing'],'Different support')
        x[cell['calls']]=clock.load(d,cell['sha'],len(cell['calls']))
        seen.extend(cell['calls'])
    require(sorted(seen)==list(range(len(x))),'Duplicate or missing call')
    return x.reshape(-1,21,14)


def data(x,h):
    require(h in (1,5) and x.shape[1:]==(21,14),'Clock length')
    return c.pack(x[:,:16],x[:,15+h])


def assignment(g,fold):
    _,te=list(c.bank.folds(g,np.ones(len(g),bool),True))[fold]
    sizes=np.bincount(g[te,0])
    return {int(k):int(sizes[k]) for k in np.flatnonzero(sizes)}


def validate(out,methods,sizes):
    if 'hold' in out:
        require(out==dict(hold='Degenerate common variance' if methods else 'No eligible method'),
                'Unknown hold')
        return
    rows=out['rooms']
    require(methods and out['n']==sum(sizes.values()) and len(rows)==len(sizes)
            and {r['group']:r['n'] for r in rows}==sizes,'Lost group')
    gains=np.array([r['gain'] for r in rows])
    require(gains.shape==(len(sizes),1+len(methods)) and np.isfinite(gains).all(),'Partial order')


def fixture(u):
    h,f=GRID[u]
    x=np.broadcast_to(np.arange(21)[None,:,None],(8,21,14)).astype(float)
    x[::2]+=100
    a=data(x,h)
    require(np.all(a['other'][1::2,-1]==115) and np.all(a['history'][1::2,-1]==15)
            and np.all(a['future'][1::2]==15+h),'Future leakage')
    return dict(h=h,fold=f,history=16)


def assemble(u,d,token,replay=False):
    h,fold=GRID[u]
    path=d/'cell-forecast.json'
    g=c.layout()
    sizes=assignment(g,fold)
    keep=read(w.RAW/clock.UNITS[0]/'cell-paired.json')['methods']
    methods=keep[str(h)]
    require(methods==[j for j in c.METHODS if j in methods],'Method order')
    if not replay:
        def tick(i):
            atomic(d/'WORK.json',dict(at=now(),outer=fold,inner=i,horizon=h))
        tick(-1)
        if methods:
            x=measurements(keep)
            out=c.learner.estimate(data(x,h),g,fold,methods,tick)
        else:
            out=dict(hold='No eligible method')
        validate(out,methods,sizes)
        freeze(path,dict(unit=u,review=token,methods=methods,data=out,sha=digest(out)))
    r=read(path)
    require(r['unit']==u and r['review']==token and r['methods']==methods
            and r['sha']==digest(r['data']),'Forecast identity')
    validate(r['data'],methods,sizes)
    return dict(unit=u,sample=sum(sizes.values()),rows=[dict(h=h,fold=fold,scheduled=True,
                hold=r['data'].get('hold'),methods=methods,checkpoint=r['sha'])],
                limit='Assignment count only. Require all folds before paired component uncertainty.')
