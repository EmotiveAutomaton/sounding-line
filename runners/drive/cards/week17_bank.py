"""Common reproducible simulation and checkpoint policy. Never reads an outcome.
DESIGN CHECK (2026-12-23)
Lessons read: LESSONS sections 2 to 5 and CONTROLS sections 1 and 6.
Gates, null/alternative/direction: under both the null and the alternative,
require valid clocks, keys, sources and independent groups. Leakage biases gain in the positive
direction, while broken links can cause a false negative. Refuse both before interpretation.
Verdict bands per arm, exhaustive: refuse an invalid execution, hold an
unqualified or unsafe contrast, otherwise release only the declared scope.

"""
import time
from pathlib import Path
import numpy as np
from runners.stage14.common import freeze,read,filehash
from . import week17 as w
from .week15 import require, digest


def row(family,name):
    d=w.completed(family+'-bind')
    values=[v for v in read(d/'RESULT.json')['rows'] if v['source']==name]
    require(len(values)==1,'Missing source shape '+name)
    return values[0]


def bound_inputs(module,extras=()):
    return [Path(__file__),Path(module),*map(Path,extras)]


def rng(unit,world,i):
    return np.random.default_rng(int(digest([20261223,unit,world,int(i)])[:16],16))


def resample(r,stat,cluster,draws=2000):
    """Draw clusters, not rows. Preserve the original observation-weighted estimand."""
    _,g=np.unique(cluster,return_inverse=True)
    sizes=np.bincount(g)
    sums=np.bincount(g,weights=stat)
    n=len(sums)
    require(n>=2 and np.isfinite(sums).all(),'Need independent finite contributions')
    ind=r.integers(n,size=(draws,n))
    return sums[ind].sum(1)/sizes[ind].sum(1)


def stats(values):
    require(len(values)>0 and all(np.isfinite(values)),'Nonfinite diagnostic')
    return dict(mean=float(np.mean(values)),min=float(min(values)),max=float(max(values)))


def gate(rows,pool=None,thresholds=None,cap=None):
    counts=[v['calls'] for v in rows]
    n=sum(1 for v in rows if not v['dose'])
    require(all(not v['dose'] for v in rows[:n]) and n>0,'Null ordering')
    worst=([10]*n if cap is None else cap)
    require(len(worst)==n,'Need all null thresholds')
    flags=dict(nulls=all(c<=lim for c,lim in zip(counts[:n],worst)),
               pooled=pool is None or sum(counts[:n])<=pool,
               ordered=counts[n:]==sorted(counts[n:]),
               recovery=all(counts[i]>=a for i,a in (thresholds or {}).items()))
    return dict(passed=all(flags.values()),checks=flags)


def run(u,d,token,replay,worlds,evaluate,conclude,limit):
    rows=[]
    for label,dose in worlds:
        panels=[]
        for start in [0,1]+list(range(10,200,10)):
            stop=1 if not start else 10 if start==1 else start+10
            f=d/f'cell-{label}-{start:03d}.json'
            if not replay:
                stamp=time.process_time()
                tests=[evaluate(label,dose,i,rng(u,label,i)) for i in range(start,stop)]
                freeze(f,dict(unit=u,token=token,label=label,dose=dose,start=start,tests=tests,
                              simulation_sha256=digest(tests),cpu=time.process_time()-stamp))
            saved=read(f)
            require((saved['unit'],saved['token'],saved['label'],saved['dose'],saved['start'])==
                    (u,token,label,dose,start) and len(saved['tests'])==stop-start and
                    saved['simulation_sha256']==digest(saved['tests']),'Checkpoint mismatch')
            if not start:
                pilot=saved['cpu']
            panels.extend(saved['tests'])
        require(len(panels)==200 and all(type(p['call']) is bool for p in panels),'Need 200 binary decisions')
        fields=sorted(set(panels[0])-{'call'})
        require(all(sorted(set(t)-{'call'})==fields for t in panels),'Different diagnostics')
        rows.append(dict(world=label,dose=dose,panels=200,calls=sum(p['call'] for p in panels),
                         timing=pilot,forecast=pilot*200,diagnostics={k:stats([x[k] for x in panels]) for k in fields}))
    return dict(unit=u,sample=200*len(rows),rows=rows,decision=conclude(rows),limit=limit)
