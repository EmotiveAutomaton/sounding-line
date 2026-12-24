"""Parallel arm assignment, confidence compression and drift in feedback-locked pupil signals.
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
WORLDS=[('arm',0),('pupil',0),('small',.15),('medium',.30),('large',.45)]
LIMIT='Parallel arm assignment, confidence compression and drift in feedback-locked pupil signals. Only artificial outcomes are tested.'


def inputs(u):
    return b.bound_inputs(c.__file__,[paired.__file__])


def fixture(u):
    result=dict(c.fixture(),**paired.fixture())
    for label,dose in WORLDS:
        result0=panel(label,dose,-1,np.random.default_rng(30))
        require(type(result0['call']) is bool and all(np.isfinite(x) for x in result0.values()),'Panel fixture')
    return dict(result,worlds=len(WORLDS))



def arm(r,dose):
    n=56
    m=108
    group=r.permutation(np.repeat(np.arange(3),[19,19,18]))
    p=r.uniform(.1,.9,(n,m,2))
    value=r.uniform(.25,1,(n,m,2))
    ev=c.z(np.diff(p*value,axis=2).ravel()).reshape(n,m)
    risk=c.z(np.diff(p*(1-p)*value**2,axis=2).ravel()).reshape(n,m)
    conflict=np.exp(-abs(ev))
    effect=(group==1)[:,None]*dose
    logit=ev*(1.25-.55*conflict+effect*conflict)+.15*risk
    # Equal lapse contamination in all three arms.
    choice=(r.random((n,m))<.04+.92/(1+np.exp(-logit))).astype(float)
    confidence=np.clip(1.8+(.8-effect)*abs(ev)+r.normal(size=(n,m))*r.uniform(.5,1.5,(n,1)),1,4)
    scores=[]
    for j in range(n):
        X=np.c_[np.ones(m),ev[j],risk[j],-ev[j]*conflict[j]]
        # Fixed ridge partial pooling toward the population origin.
        z=np.zeros(4)
        for _ in range(9):
            p0=1/(1+np.exp(-np.clip(X@z,-25,25)))
            z+=np.linalg.solve(X.T@((p0*(1-p0))[:,None]*X)+np.eye(4),X.T@(choice[j]-p0)-z)
        q=np.c_[np.ones(m),abs(ev[j]),risk[j]]
        scores.append([z[-1],np.linalg.lstsq(q,confidence[j],rcond=None)[0][1]])
    s=c.z(np.array(scores)).mean(1)
    estimates=[]
    for k in range(3):
        y=s[group==k]
        estimates.append((y.mean(),y[r.integers(len(y),size=(2000,len(y)))].mean(1)))
    return paired.combine(estimates,[.5,-1,.5])


def pupil(r,dose):
    # Consecutive t-2,t-1,t,t+1 within each artificial block.
    n,blocks,m=27,31,80
    shape=n*blocks,m
    g=np.repeat(np.arange(n),blocks*(m-3))
    noise=r.normal(size=shape)
    baseline=noise.copy()
    for t in range(2,m):
        baseline[:,t]+=.63*baseline[:,t-1]+.16*baseline[:,t-2]
    coherence=r.uniform(0,1,shape)
    error=(r.random(shape)<.45-.36*coherence).astype(float)
    rt=np.exp(.15*baseline-.5*coherence+.2*error+.18*r.normal(size=shape))
    feedback=.56*baseline+.5*rt+.1*rt**2+r.normal(size=shape)
    uncertain=error*(1-coherence)
    def mid(a):
        return a[:,2:-1].ravel()
    x=mid(feedback)
    R=mid(rt)
    C=[mid(baseline),baseline[:,1:-2].ravel(),baseline[:,:-3].ravel(),
       mid(coherence),mid(error),R,R**2,R**3,mid(uncertain),coherence[:,3:].ravel()]
    A=np.c_[np.ones(len(x)),*C]
    innovation=x-A@np.linalg.lstsq(A,x,rcond=1e-10)[0]
    interaction=innovation*mid(uncertain)
    eta=.35*mid(baseline)+.35*R-.4*mid(coherence)+dose*interaction
    switch=(r.random(len(x))<1/(1+np.exp(-eta))).astype(float)
    return c.draws(r,*c.partial(interaction,switch,C+[innovation],g,(g,)))


def panel(label,dose,i,r):
    h=arm(r,dose)
    p=pupil(r,dose)
    z1,z2=[1/v[1].std(ddof=1) for v in (h,p)]
    combined=paired.combine([h,p],np.array([z1,z2])/np.sqrt(2))
    joint=paired.positive(combined) and min(h[0],p[0])>0
    call=paired.positive(h) if label=='arm' else paired.positive(p) if label=='pupil' else joint
    return dict(call=bool(call),joint=combined[0],arm=h[0],pupil=p[0])


def assemble(u,d,token,replay=False):
    return b.run(u,d,token,replay,WORLDS,panel,lambda rows:b.gate(rows,pool=18),LIMIT)
