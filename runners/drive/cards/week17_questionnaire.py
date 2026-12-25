"""DERIVE-2 M11 static rater check on the registered GoEmotions layout.
DESIGN CHECK (2026-12-24)
Lessons read: LESSONS sections 2 to 5 and CONTROLS sections 1 and 6.
Gates, null/alternative/direction: noisy judges of the same single concept
can mimic blends. Compare one-category and mixture predictions on new
judges, controlling the class prior and estimating agreement off-fold.
Verdict bands per arm, exhaustive: stop on clock, hash or layout changes,
withhold any gain failing its nulls, and report only aggregate descriptions
otherwise. A label distribution is not a temporal or subjective state.
"""
from pathlib import Path
import numpy as np
import pyarrow.parquet as pq
from runners.stage14.common import REPO,read,filehash,now,atomic,freeze
from .week15 import digest,require
from . import week17 as w,week17_bind as bind,week17_gate as gate

from . import week17_distributions as parent,week17_sequence_join as first

PARENTS=parent.PARENTS
MEMORY,FORECAST=parent.MEMORY,parent.FORECAST
WORLDS=parent.WORLDS
GRID={'W17-DERIVE-2-marked-'+name:name for name in WORLDS}
UNITS=list(GRID)
D=parent.D
prepared=parent.prepared
panel=parent.panel
predictions=parent.predictions


def ready():
    require(max(first.ready().values())<=10,'Original null gate')
    for v in first.UNITS:
        d=w.RAW/v
        reason=read(d/'FAILED.json')
        row=read(d/'cell-votes.json')
        require((d/'execute.stderr.log').read_text('utf8').strip().endswith('ValueError: Incomplete')
                and row['unit']==v and row['review']==reason['review'] and
                reason['cost_sha256']==filehash(d/'COST.json') and row['sha']==digest(row['data'])
                and row['data']==dict(hold='Empty response, reassess assignment controls before prediction'),
                'Different failure on original eligibility path')


def inputs(u):
    require(u in GRID,'Unit')
    return first.inputs(first.UNITS[0])+[Path(first.__file__),Path(__file__),
           REPO/'tests/test_week17_marked.py',w.DESIGN/'MARKED.md']+[
           w.RAW/k/n for k in first.UNITS for n in ('FAILED.json','cell-votes.json','COST.json','execute.stderr.log')]


def retained(shape,keep):
    c,r,cf,rf=shape
    require(keep.dtype==bool and len(keep)==len(c) and keep.any(),'Mask')
    old,new=np.unique(c[keep],return_inverse=True)
    require(len(np.unique(r[keep]))>=11,'Floor')
    return new,r[keep],cf[old],rf


def layout():
    # Qualification computes only an any-mark mask. No category counts.
    a=parent.layout()
    keep=np.zeros(len(a[0]),bool)
    for name in parent.FIELDS:
        col=pq.read_table(parent.DATA,columns=[name],use_threads=False).column(0).to_numpy()
        require(len(col)==len(keep) and np.isin(col,[0,1]).all(),'Binary input')
        keep|=col==1
    require(0<keep.sum()<len(keep),'Require exclusions')
    return retained(a,keep)


def fixture(u):
    require(u in GRID and len(UNITS)==10 and D==28,'Grid')
    p=np.full(D,1./D)
    z=np.zeros((2,D))
    z[0,1:3]=1
    a,b=predictions(p,.5,z)
    require(np.allclose(b[1],p) and np.allclose(a[1],p) and
            np.isclose(b[0,1],(1+p[1])/3) and np.isclose(a[0,1],a[0,2])
            and np.allclose(b.sum(1),1) and np.allclose(a.sum(1),1),'Posterior')
    return dict(votes=D,world=GRID[u],folds=25,panels=200)


def assemble(u,d,token,replay=False):
    label=GRID[u]
    allrows=[]
    if not replay:
        ready()
        shape=layout()
        c,r,_,_=shape
        census=dict(records=len(c),comments=len(np.unique(c)),eligible=int((np.bincount(c)[c]>=2).sum()),
                    raters=len(np.unique(r)),sha=digest([x.tolist() for x in shape]))
        freeze(d/'cell-layout.json',dict(unit=u,review=token,data=census,sha=digest(census)))
        folds=prepared(shape)
    current=read(d/'cell-layout.json')
    stamp=current['data']
    require(current['review']==token and current['unit']==u and digest(stamp)==current['sha']
            and stamp['raters']>=11 and 0<stamp['eligible']<=stamp['records']<211225,'Layout')
    for start in range(0,200,5):
        path=d/('cell-panel-%03d.json'%start)
        if not replay:
            atomic(d/'WORK.json',dict(at=now(),panels=start,total=200))
            vals=[panel(label,i,shape,folds) for i in range(start,start+5)]
            freeze(path,dict(unit=u,review=token,rows=vals,sha=digest(vals)))
        a=read(path)
        require(a['unit']==u and a['review']==token and digest(a['rows'])==a['sha']
                and [p['panel'] for p in a['rows']]==list(range(start,start+5)),'Panel record')
        allrows.extend(a['rows'])
    v=np.array([[x['dm_single'],x['dm_prior']] for x in allrows])
    require(v.shape==(200,2) and np.isfinite(v).all(),'Incomplete')
    return dict(unit=u,sample=200,rows=[dict(world=label,panels=200,layout=stamp,
                calls=int((v[:,0]>=.005).sum()),mean=v.mean(0).tolist())],
                limit='Invented static annotation controls only. No temporal inference or human score.')
