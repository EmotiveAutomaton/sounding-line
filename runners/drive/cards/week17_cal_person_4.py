"""Three-wave latent change under baseline-dependent exposure and family sampling.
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

WORLDS=[('baseline',0),('small',.12),('medium',.22),('large',.35)]
LIMIT='Three-wave latent change under baseline-dependent exposure and family sampling. Only artificial outcomes are tested.'


def inputs(u):
    return b.bound_inputs(c.__file__)


def fixture(u):
    result=c.fixture()
    for label,dose in WORLDS:
        result0=panel(label,dose,-1,np.random.default_rng(30))
        require(type(result0['call']) is bool and all(np.isfinite(x) for x in result0.values()),'Panel fixture')
    return dict(result,worlds=len(WORLDS))



def panel(label,dose,i,r):
    n=3294
    fam=np.arange(n)
    fam[1::5]-=1
    x=r.normal(size=n)
    latent=.55*x+.5*r.normal(size=n)[fam]+np.sqrt(1-.55**2-.5**2)*r.normal(size=n)
    shock=(r.random(size=(2,n)) < 1/(1+np.exp(1.35+.6*x))).astype(float)
    observed=[]
    for j in range(3):
        observed.append(latent+np.sqrt(.35/.65)*r.normal(size=n))
        if j<2:
            latent=latent-.4*shock[j]+dose*shock[j]*x
    start,end=np.concatenate(observed[:2]),np.concatenate(observed[1:])
    xx=np.tile(x,2)
    exposure=shock.ravel()
    interval=np.repeat([0,1],n)
    # Change outcome fixes the coefficient of a stable latent baseline to one.
    # Correct its observed covariance with change for shared baseline error.
    X=np.column_stack([np.ones(len(xx)),interval,xx,exposure,start,exposure*xx])
    y=end-start
    G=X.T@X
    G[4,4]-=len(y)*.35/.65
    rhs=X.T@y
    rhs[4]+=len(y)*.35/.65
    coeff=np.linalg.solve(G,rhs)
    sensitivity=np.linalg.inv(G)[-1]
    score=(X@sensitivity)*(y-X@coeff)+sensitivity[4]*(1+coeff[4])*.35/.65
    group=np.tile(fam,2)
    loads=np.bincount(group)
    active=loads>0
    influence=np.bincount(group,score)[active]
    den=loads[active]
    return c.test(r,(coeff[-1]*den+len(y)*influence,den),both=False)


def assemble(u,d,token,replay=False):
    return b.run(u,d,token,replay,WORLDS,panel,lambda rows:b.gate(rows),LIMIT)
