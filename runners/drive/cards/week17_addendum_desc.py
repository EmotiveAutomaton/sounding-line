"""LD and LE primary descriptive calculations after unsuccessful recovery.
DESIGN CHECK (2026-12-23)
Lessons read: LESSONS sections 2 to 5 and CONTROLS sections 1 and 6.
Gates, null/alternative/direction: under both the null and the alternative,
require valid clocks, keys, sources and independent groups. Leakage biases gain in the positive
direction, while broken links can cause a false negative. Refuse both before interpretation.
Verdict bands per arm, exhaustive: refuse an invalid execution, hold an
unqualified or unsafe contrast, otherwise release only the declared scope.
"""
import numpy as np
import pandas as pd
from . import week17_addendum_io as io
from .week15 import digest,require


def z(x):
    return (x-x.mean())/x.std(ddof=0)


def composite(x,*keys):
    return sum(z(x[k]) for k in keys)/len(keys)


def groups(x):
    return pd.factorize(x,sort=True)[0]


def moment(x,g,n,label,seed):
    i,ix=np.unique(g,return_inverse=True)
    den=np.bincount(ix)
    totals=np.column_stack([np.bincount(ix,weights=v) for v in x.T])
    rng=np.random.default_rng(seed)
    draws=[]
    for _ in range(20):
        q=rng.integers(len(i),size=(100,len(i)))
        draws.append(totals[q].sum(1)/den[q].sum(1)[:,None])
    boot=np.concatenate(draws)
    return {k:list(map(float,[a,*ci])) for k,a,ci in zip(label,x.mean(0),np.quantile(boot,[.025,.975],axis=0).T)}


def smd(a,b):
    d=((a.var(0)+b.var(0))/2)**.5
    return [float((l-r)/s) if s else 0. if l==r else None for l,r,s in zip(a.mean(0),b.mean(0),d)]


def bins(x,k):
    return np.searchsorted(np.quantile(x,np.arange(1,k)/k),x)


def known():
    g=np.repeat(np.arange(12),2)
    x=np.arange(24)[:,None].astype(float)
    y=moment(x,g,12,['x'],4)['x']
    require(y[0]==11.5 and y[1]<11.5<y[2] and smd(x,x)==[0.],'Group fixture')
    return len(g)
