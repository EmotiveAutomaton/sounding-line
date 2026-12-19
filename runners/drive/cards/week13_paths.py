"""Count- and offer-stratified feedback paths on the final play.

DESIGN CHECK (2026-12-18)
Lessons read: LESSONS sections 2 to 5 and CONTROLS section 1.
Gates, null/alternative/direction: under the null, past and unrelated
shock paths are uninformative given exact current offer and time. Under
the alternative, the direction of feedback contributes beyond absolute
surprise. Selection into gambling can bias temporal contrasts in either
direction. Repeat on future and unrelated observations.
Verdict bands per arm, exhaustive: unmatched support or a singular
direction leaves the contrast unidentified. All identified signs are
exposed associations only, including placebo reversals.
"""
import numpy as np
from pathlib import Path
from .week13 import rng,report,require
from . import week13_heads as h
from runners.stage14.common import atomic

def inputs(u):return {**h.inputs('GAME-clock'),Path(h.__file__):None}
def within(v,group):
    count=np.bincount(group)
    return v-(np.bincount(group,weights=v)/count)[group]

def contrast(y,positive,magnitude,key,pid,seed):
    _,g=np.unique(key,axis=0,return_inverse=True)
    a=within(positive,g);b=within(magnitude,g);r=within(y,g)
    if a@a<1.e-9:return None
    if b@b>1.e-9:a=a-b*((a@b)/(b@b))
    if a@a<1.e-9:return None
    n=np.bincount(pid,weights=a*r);d=np.bincount(pid,weights=a*a)
    n,d=n[d>1.e-12],d[d>1.e-12]
    if len(d)<20:return None
    gen=rng('GAME-paths',seed)
    parts=np.empty(2000)
    for i in range(0,2000,50):
        draw=gen.integers(len(n),size=(50,len(n)))
        parts[i:i+50]=n[draw].sum(1)/d[draw].sum(1)
    return float(n.sum()/d.sum()),np.quantile(parts,[.025,.975]).tolist(),len(n)

def fixture(u):
    p=np.arange(60);group=np.repeat(np.arange(3),20)[:,None]
    a=p%2;b=p%5
    z=contrast(.125*a+.035*b+group[:,0],a,b,group,p,'known')
    require(abs(z[0]-.125)<1e-9 and z[2]==60,'direction')
    require(contrast(a,np.ones(60),b,group,p,'rank') is None,'singularity')
    return dict(plant=.125,singular=True)

def run(u,d):
    x,p,_=h.game_data()
    sizes=np.bincount(p);a=x[np.cumsum(sizes)-1]
    require(len(a)==15463 and a.shape[1]==30,'wrong roster')
    choice=a[:,:,6]
    signed=a[:,:,7]-.5*(a[:,:,3]+a[:,:,4])
    gain=a[:,:,4]>=0;loss=(a[:,:,3]<=0)&~gain
    klass=np.where(gain,0,np.where(loss,1,2))
    rows=[];ns={};ivs={};absent=0
    for pop,subset in [('2-3',sizes<4),('4+',sizes>=4)]:
        people=np.flatnonzero(subset)
        for lag in (1,2,4,8):
            order=rng(u,pop,lag,'negative').permutation(people)
            donor=np.arange(len(a));donor[order]=np.roll(order,1)
            for label in ('past','future','unrelated'):
                idx=np.arange(30-lag)+(0 if label=='future' else lag)
                other=np.arange(30-lag)+(lag if label=='future' else 0)
                src=donor if label=='unrelated' else np.arange(len(a))
                change=signed[src[:,None],other]
                selected=(choice[src[:,None],other]==1)&(change!=0)&subset[:,None]
                for code,name in enumerate(('gain','loss','mixed')):
                    keep=selected&(klass[:,idx]==code)
                    ii,jj=np.nonzero(keep);t=idx[jj];v=change[keep]
                    keys=np.column_stack([t,a[ii,t,2:5]])
                    q=f'{pop} plays / {name} / {label} {lag}'
                    rows.append([q+' eligible',len(v),'decisions'])
                    z=contrast(choice[ii,t],(v>0).astype(float),abs(v),keys,ii,q) if len(v) else None
                    if z is None:absent+=1;continue
                    effect,band,n=z
                    rows.append([q,effect,'gamble probability difference'])
                    ivs[q]=band;ns[q]=n
            atomic(d/'progress-paths.json',dict(pop=pop,lag=lag))
    rows.append(['unidentified cells',absent,'of 72 strata'])
    return report('Does the direction of earlier feedback matter after separating surprise size and current offer?',
        'One final play per returning player. Two or three plays and four or more are disjoint. Split the current offer into gains, losses and mixed options. Only earlier or comparator gambles with a nonzero shock supply a direction.',
        'Within exact trial and current offer, partial out absolute feedback size, then compare positive with negative surprises. Repeat at four lags, equivalent leads and unrelated whole paths matched on play-count group. Use 2,000 player-cluster draws on score contributions after adjustment. Require 20 contributing players.',
        rows,'These selected contrasts may reflect gambling propensity or dependence across trials. Unidentified cells give support only. Intervals hold the nuisance adjustment fixed. Future and unrelated paths test confounding, without identifying causation.',
        sizes=ns,intervals=ivs,headline='2-3 plays / gain / past 1',rival='absolute shock and exact current offer')
