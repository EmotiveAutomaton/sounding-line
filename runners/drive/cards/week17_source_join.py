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
from . import week17 as w,week17_questionnaire as short,week17_joint_records as auth
from .week17_sequence_join import cluster,vote

gate,bind=short.gate,short.bind
PARENTS=short.PARENTS
GRID=short.first.GRID
UNITS=list(GRID)
MEMORY,FORECAST=3,420


def layout_summary():
    stamps=[read(w.RAW/u/'cell-layout.json')['data'] for u in short.UNITS]
    require(len(stamps)==10 and all(s==stamps[0] for s in stamps),'Corrected population mismatch')
    return stamps[0]


def ready():
    short.ready()
    stamp=layout_summary()
    null={}
    for unit,name in short.GRID.items():
        d=auth.engineering(unit)
        token=read(d/'COMPLETE.json')['review']
        a=read(d/'RESULT.json')
        require(a==short.assemble(unit,d,token,True),'Control replay')
        row,=a['rows']
        require(row['panels']==200 and row['world']==name and row['layout']==stamp,'Control set')
        if not short.WORLDS[name][1]:
            null[name]=int(row['calls'])
    require(len(null)==4,'Coverage')
    return null


def inputs(u):
    require(u in GRID,'Job')
    return short.inputs(short.UNITS[0])+[Path(auth.__file__),
         REPO/'tools/week17_marked_successor.py',REPO/'tests/test_week17_retained.py',
         w.DESIGN/'RETAINED_FORECAST.md']+[w.RAW/v/f for v in short.UNITS
             for f in ('COMPLETE.json','CHECKS.json','RESULT.json','cell-layout.json')]


def run(seed,tick):
    origin=short.parent.layout()
    fields=['id','rater_id']+short.parent.FIELDS
    x=pq.read_table(short.parent.DATA,columns=fields,use_threads=False).to_pandas(use_threads=False)
    require(len(x)==len(origin[0]) and not x.isna().any().any() and
            np.array_equal(np.unique(x.id,return_inverse=True)[1],origin[0]) and
            np.array_equal(np.unique(x.rater_id,return_inverse=True)[1],origin[1]),'Key order')
    marks=x[short.parent.FIELDS].to_numpy()
    require(np.isin(marks,[0,1]).all(),'Binary input')
    use=marks.astype(bool).any(1)
    shape=short.retained(origin,use)
    c,r,cf,rf=shape
    stamp=layout_summary()
    require(stamp['sha']==digest([a.tolist() for a in shape]) and stamp['records']==len(c),
            'Uncalibrated layout')
    v=vote(marks[use],1783900+seed)
    tick('cross validation')
    z,ok=short.parent.score(v,shape,short.prepared(shape))
    comments,judges=len(np.unique(c[ok])),len(np.unique(r[ok]))
    require(ok.sum()==stamp['eligible'] and min(comments,judges)>=11,'Contributors')
    weights=1./np.bincount(c)[c[ok]]
    delta=np.column_stack([z[ok,2]-z[ok,1],z[ok,2]-z[ok,0]])
    tick('whole comments')
    a=cluster(delta,weights,c[ok],1770422)
    tick('whole judges')
    b=cluster(delta,weights,r[ok],1770423)
    for l,h in zip(a,b):
        require(l.get('withheld') or h.get('withheld') or
                np.isclose(l['mean'],h['mean'],rtol=0,atol=1.e-9),'Point mismatch')
    return dict(comments=comments,people=judges,eligible=int(ok.sum()),draws=2000,comment=a,rater=b)


def fixture(u):
    require(u in GRID,'Seed')
    a=np.eye(28,dtype=int)
    require(np.array_equal(vote(a,100),np.arange(28)),'Support')
    x=np.arange(12)[:,None]
    z,=cluster(x,np.ones(12),x[:,0],91)
    require(z['mean']==5.5 and z['low']<5.5<z['high'],'Draws')
    return dict(screened=211225,draws=2000,seed=GRID[u])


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
        require(v['people']>=11 and v['draws']==2000 and v['comments']>=11 and v['eligible']==layout_summary()['eligible'] and all(
            len(v[name])==2 and all(row.get('withheld') or
              (row['low']<row['high'] and np.isfinite(row['mean'])) for row in v[name])
            for name in ('comment','rater')),'Summary')
    return dict(unit=u,sample=211225,rows=[dict(verified=True,eligible=v.get('eligible',0),scored='hold' not in v)],
                limit='Local rater description only. No temporal claim. One primary vote draw and four sensitivities.')
