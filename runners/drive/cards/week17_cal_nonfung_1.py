"""Correlated imperfect sliders and a censored two-axis rival on paired spillover and repair tests.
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
from . import week17_paired as paired
WORLDS=[('two-axes',0),('small',.08),('medium',.16),('large',.28)]
LIMIT='Correlated imperfect sliders and a censored two-axis rival on paired spillover and repair tests. Only artificial outcomes are tested.'


def inputs(u):
    return b.bound_inputs(c.__file__,[paired.__file__])


def fixture(u):
    result=dict(c.fixture(),**paired.fixture())
    for label,dose in WORLDS:
        result0=panel(label,dose,-1,np.random.default_rng(30))
        require(type(result0['call']) is bool and all(np.isfinite(x) for x in result0.values()),'Panel fixture')
    return dict(result,worlds=len(WORLDS))



def cohort(r,n,m,dose,which):
    # Two independent indicator sets allow an errors-in-variables moment.
    g=np.repeat(np.arange(n),m)
    size=len(g)
    v,a=r.normal(size=(2,size))
    lag=r.uniform(.1,4,size)
    person=r.normal(size=n)[g]
    truth=.22*v+.35*a+.15*v*a+.25*person-.13*lag
    def proxies():
        e,h=r.normal(size=(2,size))
        return v+e/np.sqrt(3),a+(-.1*e+np.sqrt(.99)*h)/np.sqrt(3)
    v1,a1=proxies()
    v2,a2=proxies()
    # The two sets of sensor errors are independent conditional on the latent axes.
    # Correct the second moments with the repeat proxy as an instrument.
    def basis(x,y):
        return np.c_[x,y,x*y,x*x,y*y,x**3-1.*x,y**3-1.*y,lag]
    base=basis(v1,a1)
    inst=basis(v2,a2)
    pairs=[]
    for sign in which:
        hit=.28*v+sign*.30*a+r.normal(size=size)
        outcome=truth+dose*hit+r.normal(size=size)
        y=c.z(np.maximum(outcome-np.quantile(outcome,.8),0))
        X=c.absorb(np.c_[base,hit],g)
        Z=c.absorb(np.c_[inst,hit],g)
        yc=c.absorb(y[:,None],g)[:,0]
        score=Z.T@X
        coeff=np.linalg.solve(score,Z.T@yc)
        influence=(Z@np.linalg.inv(score)[-1])*(yc-X@coeff)
        groups=np.bincount(g,influence)
        pairs.append((coeff[-1]+n*groups,np.ones(n)))
    return paired.paired(r,*pairs)


def panel(label,dose,i,r):
    left,right=cohort(r,1678,20,dose,[1,-1])
    partner=cohort(r,100,40,dose,[1])[0]
    game=cohort(r,961,11,dose,[-1])[0]
    spill=paired.combine([left,partner])
    repair=paired.combine([right,game])
    index=paired.combine([spill,repair])
    return dict(call=paired.positive(index,.02),effect=index[0],lower=float(paired.bounds(index)[0]),
                spillover=spill[0],repair=repair[0])


def assemble(u,d,token,replay=False):
    return b.run(u,d,token,replay,WORLDS,panel,lambda rows:b.gate(rows,thresholds={2:165}),LIMIT)
