"""AQ11. Consecutive responder choices and experienced ratings.

DESIGN CHECK (2026-12-16)
Lessons read: LESSONS §§2–5, L73 and L132, CONTROLS §1.
Gates, null/alternative/direction: Under the null or alternative both decisions
must occur on low offers in at least 100 responders. The direction of failure is as follows.
gaps or crossing between people overstate the usable transitions.
Verdict bands per arm, exhaustive: below 100 close by support. Otherwise report both
contrasts with the next offer held. No causal or directional reading.
"""
import pandas as pd
import numpy as np
from . import week11_ij as ij,week11_ih_11 as prior
from .week11_r44_common import op,check

def design(unit):
    pins=prior.design('U10-AQ11-bind')['expected']
    needs=['AQ11-bind']
    if ij.key(unit)=='AQ11-first':
        if ij.cells('AQ11-next')['both']<100:raise ValueError('Closed by support')
        needs+=['AQ11-next']
    return ij.design_for(unit,'Ultimatum game ordered responder rounds',pins,needs,[prior,prior.src],cap=1200,peak=1.7)

def pairs(x,first):
    x=x[x.role.eq('self')].sort_values(['sub','trial']).copy()
    cutoff=x.reward.quantile(1/3)
    x['low']=x.reward.le(cutoff)
    both=x[x.low].groupby('sub').choice.nunique().eq(2).sum()
    if first:x=x[x.groupby('sub').cumcount()<6].copy()
    g=x.groupby('sub')
    ok=g.trial.diff().eq(1)
    x['refused_low']=g.low.shift().eq(True)&g.choice.shift().eq(1)
    x['accepted_low']=g.low.shift().eq(True)&g.choice.shift().eq(0)
    ok&=g.reward.shift().notna()&g.choice.shift().notna()
    return x[ok].dropna(subset=['reward']),dict(both=int(both),cutoff=cutoff,people=x['sub'].nunique(),
           low_offers=int(x.low.sum()),trials=len(x),low_share=x.low.mean())

def fixture():
    x=pd.DataFrame(dict(sub=[1,1,1,1,2,2],trial=[1,2,3,6,1,2],role='self',
                        reward=[1,1,4,5,1,3],choice=[1,0,1,0,1,1]))
    z,s=pairs(x,False)
    assert s['both']==1 and len(z)==3 and z.accepted_low.sum()==1 and z.refused_low.sum()==2
    return dict(gaps=True,whole_ties=True,choice_direction=True)

def run(unit,d,mode):
    path=next(iter(prior.src.ugm_inputs()))
    outcomes=['choice','feedback_X1','feedback_Y1']
    x=pd.read_csv(path,usecols=['role','sub','trial','reward']+outcomes)
    if prior.bind(x)['trials']!=ij.cells('AQ11-bind')['trials']:raise ValueError('Coverage changed')
    z,v=pairs(x,ij.key(unit)=='AQ11-first')
    if v['both']<100:
        ij.finish(d,unit,v,'closed by support')
        return
    levels=pd.get_dummies(z.reward,drop_first=True,dtype=float)
    names=['refused_low','accepted_low']+['offer_'+str(i) for i in levels]
    X=np.column_stack((z.refused_low,z.accepted_low,levels)).astype(float)
    v.update(pairs=len(z),after_refusal=z.refused_low.sum(),after_acceptance=z.accepted_low.sum(),
             after_other=(~(z.refused_low|z.accepted_low)).sum(),offer_levels=z.reward.nunique())
    operator=op('pairs')
    for col in outcomes:
        fit=operator.run(z[col],X,z['sub'],x_names=names,linear=False,
            contrasts={'refused_minus_accepted':{'refused_low':1,'accepted_low':-1}})
        v[col]=dict(counts=fit['counts'],reason=fit['reason'],**{k:fit['coef'].get(k) for k in names[:2]},**fit['contrast'])
    ij.finish(d,unit,v)
