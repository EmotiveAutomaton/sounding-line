"""Actor and partner bargaining priorities under fixed-pie arithmetic.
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

WORLDS=[('random-priority',0)]
LIMIT='Actor and partner bargaining priorities under fixed-pie arithmetic. Only artificial outcomes are tested.'


def inputs(u):
    return b.bound_inputs(c.__file__)


def fixture(u):
    result=c.fixture()
    for label,dose in WORLDS:
        result0=panel(label,dose,-1,np.random.default_rng(30))
        require(type(result0['call']) is bool and all(np.isfinite(x) for x in result0.values()),'Panel fixture')
    return dict(result,worlds=len(WORLDS))



def panel(label,dose,i,r):
    n=1030
    priority=np.array([1,3,5])[r.random((n,2,3)).argsort(axis=-1)]
    divergence=abs(priority[:,0]-priority[:,1]).sum(1)
    owned=r.integers(0,4,(n,3))
    split=np.stack([owned,3-owned],axis=1)
    scores=(priority*split).sum(2)
    require(np.all(split.sum(1)==3),'Arithmetic')
    upper=3*priority.max(axis=1).sum(axis=1)
    surplus=scores.sum(1)/upper
    x=r.normal(size=(n,2))
    # Actor/partner exchangeability, one contributor per dialogue.
    social=x.mean(1)
    return c.test(r,c.partial(social*divergence,surplus,[social,divergence,divergence**2],np.arange(n)))


def assemble(u,d,token,replay=False):
    return b.run(u,d,token,replay,WORLDS,panel,lambda rows:b.gate(rows),LIMIT)
