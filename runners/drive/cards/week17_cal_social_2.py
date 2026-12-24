"""Pleasure inertia, endpoint censoring and concurrent Meaning attenuation on invented diary transitions.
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
WORLDS=[('inertia',0),('bounded',0),('small',.06),('medium',.12),('large',.22)]
LIMIT='Pleasure inertia, endpoint censoring and concurrent Meaning attenuation on invented diary transitions. Only artificial outcomes are tested.'


def inputs(u):
    return b.bound_inputs(c.__file__,[paired.__file__])


def fixture(u):
    result=dict(c.fixture(),**paired.fixture())
    for label,dose in WORLDS:
        result0=panel(label,dose,-1,np.random.default_rng(30))
        require(type(result0['call']) is bool and all(np.isfinite(x) for x in result0.values()),'Panel fixture')
    return dict(result,worlds=len(WORLDS))



def cohort(r,n,m,dose,bounded,first=False):
    g=np.repeat(np.arange(n),m)
    size=len(g)
    dt=r.uniform(.1,4.,size)
    inertia=np.exp(-.45*dt)
    person=r.normal(size=n)[g]
    pleasant=r.normal(size=size)
    prior=.35*pleasant+.3*person+r.normal(size=size)
    error=r.normal(size=size)
    noisy= -.10*error+np.sqrt(.99)*r.normal(size=size)
    play=.65*pleasant+.25*person+error
    next_play=r.normal(size=size)+.4*pleasant
    k=next_play<np.repeat(np.median(next_play.reshape(n,m),axis=1),m)
    outcome=.3*person+.3*pleasant+inertia*prior+dose*play+r.normal(size=size)
    cues=[pleasant,pleasant**2,prior,dt,inertia*prior]
    carry=c.partial(play[k],outcome[k],[v[k] for v in cues],g[k],(g[k],))
    if not first:
        return c.draws(r,*carry),None
    need=r.normal(size=size)
    meaning=.5*pleasant+.5*need+.35*person+noisy-dose*play*need
    if bounded:
        play=np.clip(play,-1.25,1.25)
        meaning=np.clip(meaning,-1.25,1.25)
    interaction=c.partial(play*need,meaning,[play,need,pleasant,pleasant**2,pleasant**3,need**2],g,(g,))
    return paired.paired(r,carry,interaction)


def panel(label,dose,i,r):
    a,x=cohort(r,174,50,dose,label=='bounded',True)
    b0,_=cohort(r,1678,20,dose,False)
    c0,_=cohort(r,1284,9,dose,False)
    lead=paired.combine([a,b0,c0])
    negative=bool(paired.bounds(x)[1]<0)
    call=paired.positive(lead) if label=='inertia' else negative if label=='bounded' else (paired.positive(lead,.02) and negative)
    return dict(call=call,carry=lead[0],attenuation=x[0],lower=float(paired.bounds(lead)[0]))


def assemble(u,d,token,replay=False):
    return b.run(u,d,token,replay,WORLDS,panel,lambda rows:b.gate(rows,pool=18,thresholds={3:160}),LIMIT)
