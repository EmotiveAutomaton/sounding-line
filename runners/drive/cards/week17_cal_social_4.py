"""Fatigue and truncation controls for couples and support conversations.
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

WORLDS=[('fatigue',0),('truncation',0),('small',.12),('medium',.25),('large',.4)]
LIMIT='Fatigue and truncation controls for couples and support conversations. Only artificial outcomes are tested.'


def inputs(u):
    return b.bound_inputs(c.__file__)


def fixture(u):
    result=c.fixture()
    for label,dose in WORLDS:
        result0=panel(label,dose,-1,np.random.default_rng(30))
        require(type(result0['call']) is bool and all(np.isfinite(x) for x in result0.values()),'Panel fixture')
    return dict(result,worlds=len(WORLDS))



def panel(label,dose,i,r):
    g=np.repeat(np.arange(86),28)
    t=np.tile(np.arange(28),86)
    satisfaction=r.normal(size=86)[g]
    weekend=(t%7>=5).astype(float)
    fatigue=r.normal(size=len(g))-.5*weekend
    vulnerable=fatigue-.2*satisfaction+r.normal(size=len(g))
    care=.5*satisfaction+.3*fatigue+dose*vulnerable+r.normal(size=len(g))
    activity=(r.normal(size=len(g))+.45*satisfaction-.5*fatigue+.2*weekend-dose*vulnerable>0).astype(float)
    pair=lambda y:c.partial(vulnerable,y,[weekend,fatigue],g,(g,))
    a=c.test(r,pair(care),both=False)
    b0=c.test(r,pair(-activity),both=False)
    fail=np.arange(1496)>=1300
    turns=9+r.poisson(15-7*fail)
    # Compare equal fractional thirds. Account for absolute length and initial distress.
    distress=r.normal(size=len(fail))+.3*fail
    earlier=distress+.05*turns+r.normal(size=len(fail))/np.sqrt(turns/3)
    later=.8*distress+.08*turns+dose*fail+r.normal(size=len(fail))/np.sqrt(turns/3)
    d=c.test(r,c.partial(fail.astype(float),later-earlier,[turns,distress],np.arange(len(fail))),both=False)
    conj=a['call'] and b0['call']
    return dict(call=bool(conj if label=='fatigue' else d['call'] if label=='truncation' else conj and d['call']),
        support=a['effect'],inhibition=b0['effect'],late=d['effect'])


def assemble(u,d,token,replay=False):
    return b.run(u,d,token,replay,WORLDS,panel,lambda rows:b.gate(rows),LIMIT)
