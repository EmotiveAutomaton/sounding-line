"""Common paired whole-cluster contributions for the protected calibration comparisons.
DESIGN CHECK (2026-12-23)
Lessons read: LESSONS sections 2 to 5 and CONTROLS sections 1 and 6.
Gates, null/alternative/direction: under both the null and the alternative,
require valid clocks, keys, sources and independent groups. Leakage biases gain in the positive
direction, while broken links can cause a false negative. Refuse both before interpretation.
Verdict bands per arm, exhaustive: refuse an invalid execution, hold an
unqualified or unsafe contrast, otherwise release only the declared scope.

"""
import numpy as np
from .week15 import require


def paired(r,*effects):
    """Same index array for every contrast from one source."""
    a=np.array(effects,dtype=float)
    require(a.ndim==3 and a.shape[1]==2 and a.shape[-1]>=11,'Cluster alignment')
    estimate=a[:,0].sum(1)/a[:,1].sum(1)
    reps=[]
    for start in range(0,2000,100):
        idx=r.integers(a.shape[-1],size=(100,a.shape[-1]))
        v=a[:,:,idx].sum(-1)
        reps.append(v[:,0]/v[:,1])
    draws=np.column_stack(reps)
    require(np.isfinite(draws).all() and np.all(draws.std(1)>1.e-12),'Invalid contrast draws')
    return [(float(x),s) for x,s in zip(estimate,draws)]


def combine(effects,coeff=None):
    point=np.array([x for x,_ in effects])
    draws=np.stack([s for _,s in effects])
    if coeff is not None:
        weights=np.asarray(coeff,float)
    else:
        weights=1/draws.var(axis=1,ddof=1)
        weights/=weights.sum()
    return float(point@weights),weights@draws


def bounds(pair):
    return np.quantile(pair[1],[.025,.975])


def positive(pair,bar=0):
    return bool(pair[0]>bar and bounds(pair)[0]>0.)


def fixture():
    r=np.random.default_rng(3)
    x=r.normal(size=50)
    a,b=paired(r,(x,np.ones(50)),(x+3,np.ones(50)))
    delta=combine([a,b],[-1,1])
    require(abs(delta[0]-3)<1e-10 and max(abs(delta[1]-3))<1e-10,'Unpaired draws')
    return dict(paired=True)
