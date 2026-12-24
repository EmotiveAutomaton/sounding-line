"""Visit-order and repeated-date randomization controls by source.
DESIGN CHECK (2026-12-23)
Lessons read: LESSONS sections 2 to 5 and CONTROLS sections 1 and 6.
Gates, null/alternative/direction: under both the null and the alternative,
require valid clocks, keys, sources and independent groups. Leakage biases gain in the positive
direction, while broken links can cause a false negative. Refuse both before interpretation.
Verdict bands per arm, exhaustive: refuse an invalid execution, hold an
unqualified or unsafe contrast, otherwise release only the declared scope.

"""
import numpy as np
from . import week17_bank as b,week17_coef as c
from .week15 import require
from functools import lru_cache
from . import week17 as w,week17_bind as bb
WORLDS=[('simon',0),('pst',0),('amphetamine',0),('chakroun',0),('face',0),('disgust',0)]
LIMIT='Visit-order and repeated-date randomization controls by source. Only artificial outcomes are tested.'


def inputs(u):
    return b.bound_inputs(c.__file__,[bb.__file__,w.STATE/'verified-clock-keys.json']+[bb.one(s,'*.csv') for s in bb.F['WASH'].split()[-2:]])


def fixture(u):
    result=c.fixture()
    for label,dose in WORLDS:
        result0=panel(label,dose,-1,np.random.default_rng(30))
        require(type(result0['call']) is bool and all(np.isfinite(x) for x in result0.values()),'Panel fixture')
    return dict(result,worlds=len(WORLDS))



@lru_cache(None)
def counts(key):
    import pandas as pd
    if key in ('face','disgust'):
        p=inputs(None)[-2 if key=='face' else -1]
        frame=pd.read_csv(p,usecols=['oc_id','date']).dropna().drop_duplicates()
        counts=frame.groupby('oc_id').date.count().to_numpy()
        require((len(counts),counts.sum())==((598,3842) if key=='face' else (375,2276)),'Jones shape')
        return counts
    m=2 if key in ('simon','pst') else 3
    n={'simon':27,'pst':27,'amphetamine':23,'chakroun':31}[key]
    return np.full(n,m)


def panel(label,dose,i,r):
    lengths=counts(label)
    n=len(lengths)
    who=np.repeat(np.arange(n),lengths)
    t=np.arange(len(who))-np.repeat(lengths.cumsum()-lengths,lengths)
    base=r.normal(size=n)[who]
    y=base+.55*np.log1p(t)+r.normal(size=len(t))
    if label in ('face','disgust'):
        # Simulate separate visit and repeated observation components, recombine
        # before permuting. No independent votes from nested face or item rows.
        repeats=3 if label=='disgust' else 120
        y+=r.normal(size=len(y))/np.sqrt(repeats)
        hormone=.2*t+r.normal(size=len(y))
        permuted=hormone[np.lexsort((r.random(size=len(t)),who))]
        pair=c.partial(permuted,y,[np.log1p(t)],who,(who,))
    else:
        dose_ix=np.argsort(r.random((n,lengths[0])),axis=1).ravel()
        # Visit effects stay attached to each outcome when drug labels move.
        pair=c.partial(dose_ix,y,[t,t*t],who,(who,))
    return c.test(r,pair)


def assemble(u,d,token,replay=False):
    return b.run(u,d,token,replay,WORLDS,panel,lambda rows:b.gate(rows),LIMIT)
