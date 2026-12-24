"""Stationary choice gain and uneven diary intervals around switches.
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
from . import week17_bind as bb
WORLDS=[('habit',0),('gaps',0)]
LIMIT='Stationary choice gain and uneven diary intervals around switches. Only artificial outcomes are tested.'


def inputs(u):
    return b.bound_inputs(c.__file__,[bb.__file__,bb.one('openesm-0057','*_ts.tsv')])


def fixture(u):
    result=c.fixture()
    for label,dose in WORLDS:
        result0=panel(label,dose,-1,np.random.default_rng(30))
        require(type(result0['call']) is bool and all(np.isfinite(x) for x in result0.values()),'Panel fixture')
    return dict(result,worlds=len(WORLDS))



@lru_cache(None)
def times():
    import pandas as pd
    x=pd.read_table(inputs(None)[-1],usecols=['id','day','created_esm','interaction'])
    x=x.loc[x.interaction.isin([1,2])].copy()
    x['clock']=pd.to_datetime(x.created_esm,utc=True,format='mixed',errors='coerce')
    x=x.sort_values(['id','day','clock'])
    unique=~x.duplicated(['id','day','clock'],keep=False)
    elapsed=x.groupby(['id','day']).clock.diff().dt.total_seconds()/3600
    k=elapsed.gt(0)&unique&unique.shift(fill_value=False)
    return elapsed[k].to_numpy(),np.unique(x.loc[k,'id'],return_inverse=True)[1]


def panel(label,dose,i,r):
    if label=='habit':
        n=189
        pos=np.concatenate([np.arange(m) for m in (105,77,77)])
        g=np.repeat(np.arange(n),len(pos))
        # Invent clean windows at isolated reversals, away from run boundaries.
        rel=np.tile(pos%27-6,n)
        valid=np.concatenate([np.arange(m)//27*27+21<m for m in (105,77,77)])
        keep=(rel>=-5)&(rel<=15)&np.tile(valid,n)
        g=g[keep]
        rel=rel[keep]
        after=np.exp(-np.maximum(0,rel)/3)*(rel>=0)
        win=r.choice([-1.,1.],size=len(g))
        common=r.choice([-1.,1.],size=len(g),p=[.25,.75])
        interaction=win*common
        score=.4*win+.36*interaction+.1*common+r.normal(size=n)[g]*.3
        stay=(r.random(len(g))<1/(1+np.exp(-score))).astype(float)
        pair=c.partial(interaction*after,stay,[after,win,common,interaction],g,(g,))
    else:
        gap,g=times()
        require(len(gap)>0,'Diary clocks')
        switch=(r.random(len(gap))<1-np.exp(-.5*gap)).astype(float)
        start=r.normal(size=len(gap))
        decay=np.exp(-.4*gap)
        end=decay*start+r.normal(size=len(gap))*np.sqrt(1-decay**2)
        # Estimate persistence under the fixed-gain null without a switch effect.
        from scipy.optimize import minimize_scalar
        rate=minimize_scalar(lambda t:np.mean((end-start*np.exp(-gap*t))**2),bounds=(.001,5),method='bounded').x
        persist=np.exp(-rate*gap)*start
        pair=c.partial(switch*start,end,[persist,persist*gap,start,switch,gap],g,(g,))
    return c.test(r,pair)


def assemble(u,d,token,replay=False):
    return b.run(u,d,token,replay,WORLDS,panel,lambda rows:b.gate(rows),LIMIT)
