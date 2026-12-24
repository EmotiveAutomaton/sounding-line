"""Hawkes bursts, raw novelty and prefix compression in constructed conversations.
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

WORLDS=[('burst',0),('jargon',0),('small',.10),('medium',.20),('large',.35)]
LIMIT='Hawkes bursts, raw novelty and prefix compression in constructed conversations. Only artificial outcomes are tested.'


def inputs(u):
    return b.bound_inputs(c.__file__)


def fixture(u):
    result=c.fixture()
    for label,dose in WORLDS:
        result0=panel(label,dose,-1,np.random.default_rng(30))
        require(type(result0['call']) is bool and all(np.isfinite(x) for x in result0.values()),'Panel fixture')
    return dict(result,worlds=len(WORLDS))



def panel(label,dose,i,r):
    n=260
    length=24
    shape=n,length
    popularity=r.normal(size=(n,1))
    novelty=r.normal(size=shape)+.4*popularity
    hype=.4*novelty+r.normal(size=shape)
    count=1+r.poisson(15,size=shape)
    jargon=label=='jargon'
    # Only past innovations determine the excitation state at each turn.
    rate=np.zeros(shape)
    arrivals=r.poisson(1,size=shape)
    for j in range(1,length):
        rate[:,j]=.6*rate[:,j-1]+.4*arrivals[:,j-1]
    change=.15*rate+.2*hype+.1*popularity+r.normal(size=shape)
    change-=novelty*(.8 if jargon else .15)
    compression=c.z((change/np.log1p(count)).ravel()).reshape(shape)
    authors=r.integers(0,4,size=shape)
    tendency=.35*popularity+.4*rate+.15*hype+.1*novelty
    # Propagate only to the other participants, one window per eligible prefix.
    outcome=tendency+r.normal(size=shape)
    for lag in range(1,5):
        outcome[:,lag:]+=dose*compression[:,:-lag]*(authors[:,lag:]!=authors[:,:-lag])
    total=np.zeros((n,length-4))
    weight=total.copy()
    for lag in range(1,5):
        eligible=authors[:,lag:length-4+lag]!=authors[:,:-4]
        total+=outcome[:,lag:length-4+lag]*eligible
        weight+=eligible
    ok=weight>0
    g=np.broadcast_to(np.arange(n)[:,None],total.shape)[ok]
    cols=[v[:,:-4][ok] for v in (novelty,rate,hype,np.log1p(count))]
    return c.test(r,c.partial(compression[:,:-4][ok],total[ok]/weight[ok],cols,g,(g,)),both=False)


def assemble(u,d,token,replay=False):
    return b.run(u,d,token,replay,WORLDS,panel,lambda rows:b.gate(rows,thresholds={3:165}),LIMIT)
