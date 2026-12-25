"""Static out-of-rater predictions for DERIVE-2 after all 10 synthetic banks.
DESIGN CHECK (2026-12-24)
Lessons read: LESSONS sections 2 to 5 and CONTROLS sections 1 and 6.
Gates, null/alternative/direction: a popular label can inflate agreement.
Fit one-topic noise without the test judges or comments. Preserve missingness
and never treat isolated judgments as forecasts.
Verdict bands per arm, exhaustive: retain failed controls as holds. Stop on
identity drift. Withhold degenerate intervals and small cells. All other
contrasts are descriptive and conditional on the annotation design.
"""
from pathlib import Path
import numpy as np
import pyarrow.parquet as pq
from runners.stage14.common import now,atomic,read,freeze,REPO
from .week15 import digest,require
from . import week17 as w,week17_distributions as short,week17_joint_records as auth

gate,bind=short.gate,short.bind
PARENTS=short.PARENTS
GRID={f'W17-DERIVE-2-votes-{i}':i for i in range(5)}
UNITS=list(GRID)
MEMORY,FORECAST=3,420


def ready():
    short.ready()
    null={}
    for unit,name in short.GRID.items():
        d=auth.engineering(unit)
        token=read(d/'COMPLETE.json')['review']
        a=read(d/'RESULT.json')
        require(a==short.assemble(unit,d,token,True),'Control replay')
        row,=a['rows']
        require(row['panels']==200 and row['world']==name,'Control set')
        if not short.WORLDS[name][1]:
            null[name]=int(row['calls'])
    require(len(null)==4,'Coverage')
    return null


def inputs(u):
    require(u in GRID,'Job')
    return short.inputs(short.UNITS[0])+[Path(short.__file__),Path(auth.__file__),
         REPO/'tools/week17_rater_successor.py',REPO/'tests/test_week17_rater_forecast.py',
         w.DESIGN/'RATER_FORECAST.md']+[w.RAW/v/f for v in short.UNITS
             for f in ('COMPLETE.json','CHECKS.json','RESULT.json')]


def vote(mark,seed):
    require(mark.shape[1]==28 and np.isin(mark,[0,1]).all() and (mark.sum(1)>0).all(),'Ballot')
    # The largest iid uniform on the marked columns is a uniform choice.
    return np.argmax(np.where(mark,np.random.default_rng(seed).random(mark.shape),-1.),1)


def cluster(x,wt,g,seed):
    lev,inv=np.unique(g,return_inverse=True)
    n=len(lev)
    require(n>=11 and (wt>0).all() and len(x)==len(wt)==len(g),'Disclosure')
    mass=np.bincount(inv,weights=wt)
    sums=np.zeros((n,x.shape[1]))
    np.add.at(sums,inv,x*wt[:,None])
    rng=np.random.default_rng(seed)
    draws=[]
    for _ in range(80):
        take=rng.integers(0,n,(25,n))
        # Reweight the paired contribution and denominator together.
        b=mass[take].sum(1)
        draws.append(np.column_stack([a[take].sum(1)/b for a in sums.T]))
    y=np.vstack(draws)
    avg=sums.sum(0)/mass.sum()
    require(len(y)==2000 and np.isfinite(y).all(),'Resampling')
    return [dict(withheld=True) if lo>=hi else dict(mean=float(m),low=float(lo),high=float(hi))
            for m,(lo,hi) in zip(avg,np.quantile(y,[.025,.975],axis=0).T)]


def run(seed,tick):
    shape=short.layout()
    c,r,cf,rf=shape
    fields=['id','rater_id']+short.FIELDS
    x=pq.read_table(short.DATA,columns=fields,use_threads=False).to_pandas(use_threads=False)
    require(len(x)==len(c) and not x.isna().any().any() and
            np.array_equal(np.unique(x.id,return_inverse=True)[1],c) and
            np.array_equal(np.unique(x.rater_id,return_inverse=True)[1],r),'Key order')
    marks=x[short.FIELDS].to_numpy()
    require(np.isin(marks,[0,1]).all(),'Indicator format')
    if np.any(marks.sum(1)==0):
        return dict(hold='Empty response, reassess assignment controls before prediction')
    v=vote(marks,1783900+seed)
    tick('cross validation')
    z,ok=short.score(v,shape,short.prepared(shape))
    require(ok.sum()==211155 and len(np.unique(r[ok]))==82 and len(np.unique(c[ok]))==57941,'Sample')
    weights=1./np.bincount(c)[c[ok]]
    delta=np.column_stack([z[ok,2]-z[ok,1],z[ok,2]-z[ok,0]])
    tick('whole comments')
    a=cluster(delta,weights,c[ok],1770422)
    tick('whole judges')
    b=cluster(delta,weights,r[ok],1770423)
    for l,h in zip(a,b):
        require(l.get('withheld') or h.get('withheld') or
                np.isclose(l['mean'],h['mean'],rtol=0,atol=1.e-9),'Point mismatch')
    return dict(comments=57941,people=82,draws=2000,comment=a,rater=b)


def fixture(u):
    require(u in GRID,'Seed')
    a=np.eye(28,dtype=int)
    require(np.array_equal(vote(a,100),np.arange(28)),'Support')
    x=np.arange(12)[:,None]
    z,=cluster(x,np.ones(12),x[:,0],91)
    require(z['mean']==5.5 and z['low']<5.5<z['high'],'Draws')
    return dict(annotations=211155,comments=57941,draws=2000,seed=GRID[u])


def assemble(u,d,token,replay=False):
    path=d/'cell-votes.json'
    null=ready()
    if not replay:
        def tick(phase):
            atomic(d/'WORK.json',dict(at=now(),phase=phase))
        result=(dict(hold='Static calibration failure') if max(null.values())>10
                else run(GRID[u],tick))
        freeze(path,dict(unit=u,review=token,null=digest(null),data=result,sha=digest(result)))
    cell=read(path)
    v=cell['data']
    require(cell['unit']==u and cell['review']==token and cell['null']==digest(null)
            and digest(v)==cell['sha'],'Changed output')
    if max(null.values())>10:
        require(v==dict(hold='Static calibration failure'),'Opened ineligible arm')
    if 'hold' not in v:
        require(v['people']==82 and v['draws']==2000 and v['comments']==57941 and all(
            len(v[name])==2 and all(row.get('withheld') or
              (row['low']<row['high'] and np.isfinite(row['mean'])) for row in v[name])
            for name in ('comment','rater')),'Summary')
    return dict(unit=u,sample=v.get('comments',0),rows=[dict(verified=True)],
                limit='Local rater description only. No temporal claim. One primary vote draw and four sensitivities.')
