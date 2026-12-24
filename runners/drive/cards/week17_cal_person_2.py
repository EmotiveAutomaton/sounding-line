"""Reciprocal first-call scale and target test on artificial dyadic components.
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

WORLDS=[('round-robin',0)]
LIMIT='Reciprocal first-call scale and target test on artificial dyadic components. Only artificial outcomes are tested.'


def inputs(u):
    return b.bound_inputs(c.__file__)


def fixture(u):
    result=c.fixture()
    for label,dose in WORLDS:
        result0=panel(label,dose,-1,np.random.default_rng(30))
        require(type(result0['call']) is bool and all(np.isfinite(x) for x in result0.values()),'Panel fixture')
    return dict(result,worlds=len(WORLDS))



def panel(label,dose,i,r):
    n=160
    # Each stranger pair enters only once, in both directions, in a connected quartet.
    people=np.arange(4*n).reshape(n,4)
    a=people[:,[0,0,0,1,1,2]].ravel()
    b0=people[:,[1,2,3,2,3,3]].ravel()
    actor,peer=np.r_[a,b0],np.r_[b0,a]
    groups=actor//4
    trait,voice,leniency,target=r.normal(size=(4,4*n))
    x=trait[actor]
    cue=voice[peer]
    def signed(k):
        def scale(y):
            return np.rint(k*np.clip(.57+.14*y,0,1))/k
        perceived=scale(.5*leniency[actor]+.7*target[actor]+.25*cue+r.normal(size=len(x)))
        actual=scale(.6*leniency[peer]+target[actor]+.2*cue+r.normal(size=len(x)))
        return perceived-actual
    error=signed(9)-signed(6)
    return c.test(r,c.partial(x*cue,error,[x,cue,voice[actor],trait[peer]],groups))


def assemble(u,d,token,replay=False):
    return b.run(u,d,token,replay,WORLDS,panel,lambda rows:b.gate(rows),LIMIT)
