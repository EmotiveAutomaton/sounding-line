"""Whole-cluster paired regression calculations for the simulation controls.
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


def z(x):
    x=np.asarray(x,float)
    return (x-x.mean(0))/np.maximum(x.std(0),1.e-12)


def absorb(a,g):
    _,i=np.unique(g,return_inverse=True)
    q=np.zeros((i.max()+1,a.shape[1]))
    np.add.at(q,i,a)
    return a-(q/np.bincount(i)[:,None])[i]


def partial(x,y,c,g,effects=(),weights=None):
    """Residual cross-products. Nuisance functions are fixed before resampling."""
    a=np.column_stack([x,y,*c]).astype(float)
    if effects:
        for _ in range(60):
            before=a
            for group in effects:
                a=absorb(a,group)
            if len(effects)==1 or np.max(np.abs(a-before))<1.e-9:
                break
        else:
            raise ValueError('Fixed effects did not converge')
    else:
        a=np.c_[a,np.ones(len(x))]
    if weights is not None:
        a*=np.sqrt(weights)[:,None]
    if a.shape[1]>2:
        q=a[:,2:]
        v=a[:,:2]-q@np.linalg.lstsq(q,a[:,:2],rcond=1.e-10)[0]
    else:
        v=a[:,:2]
    _,i=np.unique(g,return_inverse=True)
    return np.bincount(i,v[:,0]*v[:,1]),np.bincount(i,v[:,0]**2)


def draws(r,numerator,denominator,n=2000):
    require(len(numerator)>=11 and np.isfinite(numerator).all() and denominator.sum()>1.e-10,'Degenerate statistic')
    result=[]
    for i in range(0,n,100):
        ix=r.integers(len(numerator),size=(min(100,n-i),len(numerator)))
        result.extend(numerator[ix].sum(1)/denominator[ix].sum(1))
    require(np.isfinite(result).all(),'Degenerate bootstrap')
    return float(numerator.sum()/denominator.sum()),np.array(result)


def test(r,pair,bar=0.,both=True):
    beta,samples=draws(r,*pair)
    lo,hi=np.quantile(samples,[.025,.975])
    return dict(call=bool((beta>bar and lo>0) or (both and beta< -bar and hi<0)),
                effect=beta,lower=float(lo),upper=float(hi))


def fixture():
    r=np.random.default_rng(17)
    g=np.repeat(np.arange(30),6)
    x=r.normal(size=len(g))
    u=r.normal(size=len(g))
    y=2*x+.7*u+g
    actual=test(r,partial(x,y,[u],g,(g,)))
    require(abs(actual['effect']-2)<1e-8 and abs(actual['lower']-2)<1e-8,'Known slope')
    require(abs(partial(x,y-2*x,[u],g,(g,))[0].sum())<1.e-8,'Null slope')
    return dict(known=True,cluster=True,null=True,draws=2000)
