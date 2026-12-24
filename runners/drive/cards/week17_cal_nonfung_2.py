"""Prior-game placebo under time, fatigue, rating and stopping selection.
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

WORLDS=[('preceding',0)]
LIMIT='Prior-game placebo under time, fatigue, rating and stopping selection. Only artificial outcomes are tested.'


def inputs(u):
    return b.bound_inputs(c.__file__)


def fixture(u):
    result=c.fixture()
    for label,dose in WORLDS:
        result0=panel(label,dose,-1,np.random.default_rng(30))
        require(type(result0['call']) is bool and all(np.isfinite(x) for x in result0.values()),'Panel fixture')
    return dict(result,worlds=len(WORLDS))



def panel(label,dose,i,r):
    n=800
    g=np.repeat(np.arange(n),12)
    m=len(g)
    t=np.tile(np.arange(12),n)
    midnight=r.uniform(-np.pi,np.pi,n)[g]
    phase=midnight+.15*t
    control=r.integers(0,3,n)[g]
    tendency=r.normal(size=n)[g]
    fatigue=.4*np.cos(phase)+.11*t+.1*control
    gap=r.normal(size=m)
    loss=r.integers(2,8,m)
    upset=(r.normal(size=m)+.35*gap+.15*loss+.2*tendency+fatigue>1).astype(float)
    continued=r.random(m)<1/(1+np.exp(.22*t+.4*upset-2.4))
    previous=tendency+fatigue+.3*gap+.1*loss+r.normal(size=m)
    controls=[np.sin(phase),np.cos(phase),gap,t]
    # Match within player, fixed time control and exact points lost.
    match=g*10+loss
    k=continued & (t>0)
    return c.test(r,c.partial(upset[k],previous[k],[x[k] for x in controls],g[k],(match[k],)))


def assemble(u,d,token,replay=False):
    return b.run(u,d,token,replay,WORLDS,panel,lambda rows:b.gate(rows),LIMIT)
