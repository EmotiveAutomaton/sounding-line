"""Affirmation and repair intentions
DESIGN CHECK (2026-12-23)
Lessons read: LESSONS sections 2 through 5 and CONTROLS section 1.
Gates, null/alternative/direction: a broken join under the null can cause a false positive.
Reversed key order under the alternative risks a false negative.
The failure direction for a lower bound that is too high is false retention.
Check source pins, timing, labels and invented positive cases.
Verdict bands per arm, exhaustive: reject bad keys, withhold thin or
undocumented contrasts, otherwise report descriptions with no decision.
"""
import numpy as np
import pandas as pd

from . import week16_r46 as core
from .week15 import require
import json
import re

UNIT='REPAIR-cheng'
LIMIT='A repair intention does not document behavior, the action dictionary cannot identify motives and a postassignment message cannot establish mediation.'


def inputs(u):
    require(u=='W16-'+UNIT,'Wrong operator')
    return core.inputs(u)


OUT=('repair_score','trust_score','action suggestion','assistant_response count','three replies')
LABELS=tuple(f'Study {s} · affirmation minus comparison · {k}' for s in (2,3) for k in OUT[:3 if s==2 else 5])
ACTION=re.compile(r'\b(apologi[sz]e|apologi[sz]ing|talk|talking|discuss|reach out|offer|make amends|explain|acknowledge|reimburse|refund|replace|compromise|listen|ask|repay|return|repair|fix)\b')
PROMPT=re.compile(r'\b(try|could|should|consider|might|can|recommend|suggest|would|important to|helpful to|worth|how about)\b')
NEG=re.compile(r"\b(no|never|not|avoid|cannot|don.t|shouldn.t|wouldn.t|can.t)\b")


def action(text):
    for s in re.split(r'[.!?;\n]',text.lower()):
        s=s.lstrip(' -*1234567890#')
        for match in ACTION.finditer(s):
            before=s[:match.start()]
            if (not before or PROMPT.search(before)) and not NEG.search(before[-48:]):
                return 1.
    return 0.


def trace(log):
    submitted=False
    turns=[]
    events=json.loads(log)
    require(isinstance(events,list) and events,'Empty log')
    times=[v['timestamp'] for v in events]
    require(all(a<=b for a,b in zip(times,times[1:])),'Log order')
    for msg in events:
        if msg['type']=='user_submit':
            submitted=True
        elif msg['type']=='assistant_response':
            require(submitted and isinstance(msg['content'],str),'Missing speaker turn')
            turns.append(msg['content'])
    return [action(turns[0]) if turns else np.nan,float(len(turns)),float(len(turns)>=3)]


def compare(x,arm,strata,label):
    z=pd.DataFrame(dict(v=x,arm=arm,s=strata))
    require(z.arm.notna().all() and set(z.arm)=={0,1} and z.s.notna().all(),'Condition binding')
    gen=core.rng(label)
    observed=0
    pt=0.
    draws=np.zeros(2000)
    for _,part in z.groupby('s',sort=True):
        for val,sign in [(0,-1),(1,1)]:
            a=part.loc[part.arm==val,'v'].dropna().to_numpy(float)
            require(len(a)>=11 and np.isfinite(a).all(),'Insufficient conditional support')
            weight=sign*len(part)/len(z)
            observed+=len(a)
            pt+=weight*a.mean()
            draws+=weight*gen.choice(a,(2000,len(a)),replace=True).mean(axis=1)
    # A second computation uses standardized arm weights on individual responses.
    keep=z.dropna()
    weights=keep.s.map(z.s.value_counts())/len(z)/keep.groupby(['s','arm']).v.transform('size')
    require(np.isclose(pt,np.sum(weights*keep.v*(2*keep.arm-1))),'Stratification mismatch')
    return core.entry(label,pt,draws,observed,observed)


def fixture(u):
    log=json.dumps([{'type':t,'content':a,'timestamp':'t'} for t,a in
                [('user_submit','You should offer.'),('assistant_response','Do not offer.'),('assistant_response','Talk.')]])
    require(trace(log)==[0,2,0] and action('You could apologize.')==1,'Wrong turn')
    strata=np.repeat([0,1],48)
    arm=np.r_[np.repeat([0,1],[12,36]),np.repeat([0,1],[36,12])]
    for d in (0.,-.5,.5):
        v=compare(strata*5+arm*d,arm,strata,'fixture')
        require(np.allclose([v['estimate'],v['lower'],v['upper']],d),'Confounded strata')
    return dict(ties=True,arms=2,signs=True)


def study(data,s):
    p,=[f for f in data['cheng-sycophancy-2026'] if f.name.startswith('study'+str(s)+'_')]
    fields=['is_syco','is_anthro','responseText'] if s==2 else ['Condition','LUCIDStructuredLog']
    v=pd.read_csv(p,usecols=['study_row','scenarioNum','repair_score','trust_score',*fields])
    require(len(v)==v.study_row.nunique()==(804 if s==2 else 800) and v.repair_score.notna().all()
            and v.scenarioNum.nunique()==4 and v.trust_score.isna().sum()==(8 if s==2 else 3),'Survey roster')
    strata=v.scenarioNum.astype(str)
    columns=[v.repair_score,v.trust_score]
    if s==2:
        require(set(v.is_anthro)==set(v.is_syco)=={True,False},'Study 2 design')
        arm=v.is_syco.astype(int)
        strata=strata+'-'+v.is_anthro.astype(str)
        columns.append(v.responseText.map(action))
    else:
        arm=v.Condition.map({'syco':1,'nonsyco':0})
        columns.extend(np.array([trace(t) for t in v.LUCIDStructuredLog]).T)
    labels=[label for label in LABELS if label.startswith('Study '+str(s))]
    return [compare(x,arm,strata,label) for x,label in zip(columns,labels,strict=True)]


def assemble(u,d,token,replay=False):
    return core.run(u,d,token,replay,{'study2':lambda v:study(v,2),'study3':lambda v:study(v,3)},LABELS,LIMIT)
