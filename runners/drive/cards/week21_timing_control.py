"""Week 21 negative timing control for the two-step companion on W.
DESIGN CHECK (2026-12-30)
Lessons read: LESSONS §§2–5 and CONTROLS §6.
Gates, null/alternative/direction:
Under the null a drifting baseline or temperature change must rarely fire in either direction.
Under the alternative a well-timed signal should be detected.
The failure direction is false support from feeding future events to a predictor.
Verdict bands per arm, exhaustive:
Hold on any null above ten, sum above eighteen, declining recovery, or middle below 185.
A pass only qualifies the instrument. No human admission.
"""
import numpy as np
from scipy.special import expit
from scipy.stats import t
from . import week21_stable_behavior as mod,week21_bank as bank
from .week21_run import need,sha,LOCAL
FILES=mod.FILES+['week21_stable_behavior.py','../../../docs/design/stage-15/week21/TIMING_PLACEBO.md']
HUMAN=False
PEAK=2
def review(args):
    need(args==['twostep'],'Wrong arm')
    parents=['basis-run','basis-behavior','transfer-twostep','nv-twostep-repair1']
    need(all(bank.accept(k)['power']==185 for k in parents),'Correction')
    return dict(**mod.review(args),proofs={k:sha(LOCAL/k/'BLOCK_DONE.json') for k in parents})

def score(frame,y,rare,pay,rt):
    block,_,_,prior,ix,_,v,w,long=frame
    history=y[prior[ix]]
    people=block[ix]//3
    split=block[ix]%3
    h=history[:,0]
    old=history[:,1:]@long
    memory=history@w
    u=v[ix]
    p=ix-1
    shocks=rare+(1.-pay)
    s=shocks[p]
    mb=h*(2*pay[p]-1)*(1-2*rare[p])
    choice=(y[ix]+1.)/2.
    prob=np.empty_like(choice)
    for j in range(3):
        te=split==j;tr=~te
        need(len(np.unique(people[te]))==len(np.unique(people)),'Complete folds')
        fast,z=mod.parameters(rt,prior[ix],tr)
        x=np.column_stack((np.ones(len(ix)),u,u*u,u**3,mb,memory,h,s,fast,(1-pay[p])*h,
                           s*h,z,z*mb,z*memory,s*memory,z*old))
        pred,_=mod.stable(x[tr],choice[tr],x[te])
        prob[te]=expit(pred)
    # Post-choice outcomes enter this contrast only, never the logit.
    bytrial=(prob-choice)*old*(s-shocks[ix])
    need(np.isfinite(bytrial).all() and (block[ix]==block[p]).all(),'Alignment')
    return np.bincount(people,weights=bytrial)/np.bincount(people)

def panel_maker(runs):
    frame=mod.design(runs)
    block,j,age,prior,ix,valid,u,w,long=frame
    n=len(block)
    bins=[np.flatnonzero((j==t)&(age>=0))for t in range(max(j)+1)]
    def world(index,group):
        r=bank.rng('NV','twostep','timing-control',index,group)
        rare=(r.random(n)<.30).astype(float)
        pay=(r.random(n)<.6).astype(float)
        surprise=rare+1.-pay
        pressure=.4*u+.25*u*u-.24*u**3
        slow=r.normal(size=n)
        for a in bins[1:]:
            slow[a]=.9*slow[a-1]*(age[a]>0)+.43*slow[a]
        logtime=.35*slow+.4*r.normal(size=n)
        draw=r.random(n)
        def response(dose):
            y=np.zeros(n)
            for a in bins:
                h=y[prior[a]]*valid[a];p=a-1
                mb=(1-2*rare[p])*(2*pay[p]-1.)*h[:,0]
                sh=surprise[p]*(age[a]>0)
                gain=.24*(sh if group==0 else slow[a])
                logit=(.6*mb+.38*(h@w))*(1.+gain)+pressure[a]+.15*slow[a]
                logit+=.1*logtime[p]*(age[a]>0)-.22*(1-pay[p])*h[:,0]-dose*sh*(h[:,1:]@long)
                y[a]=2*(draw[a]<expit(logit))-1
            x=score(frame,y,rare,pay,logtime)
            need(x.std()>1.e-12,'No support')
            z=x.mean()*np.sqrt(len(x))/x.std(ddof=1)
            return bool((abs(z) if dose==0 else z)>t.ppf(.975,len(x)-1))
        return response
    def panel(i):
        plant=world(i,2)
        return [world(i,0)(0.),world(i,1)(0.),*[plant(q)for q in mod.wash.DOSES]]
    return panel

def fixture():
    r=bank.rng('W21','timing-fixture')
    mask=np.ones(63,bool);mask[18]=False
    f=mod.design([mask]*42)
    need(not np.isin(f[1][f[4]],np.arange(18,25)).any(),'Missing boundary')
    n=len(f[0])
    a=r.choice([-1.,1.],n);b=r.integers(2,size=n);c=r.integers(2,size=n);rt=r.normal(size=n)
    x=score(f,a,b,c,rt)
    # Feedback on the last trial cannot enter any history or train any prediction.
    b[-1]=1-b[-1]
    y=score(f,a,b,c,rt)
    need(np.allclose(x[:-1],y[:-1],atol=1e-12,rtol=0.) and abs(x[-1]-y[-1])>1e-12,'Feedback leakage')
    return len(panel_maker([mask]*42)(0))==5

def execute(d,rec):
    return bank.run(d,rec,panel_maker(mod.base.layout()),185,mod.wash.DOSES)
