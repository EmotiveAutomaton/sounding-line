"""Do lower belief ratings persist for two months?
DESIGN CHECK (2026-12-23)
Lessons read: LESSONS sections 2 through 5 and CONTROLS section 1.
Gates, null/alternative/direction: a broken join under the null can cause a false positive.
Reversed key order under the alternative risks a false negative.
The failure direction for a lower bound that is too high is false retention.
Check source pins, timing, labels and invented positive cases.
Verdict bands per arm, exhaustive: reject bad keys, withhold thin or
undocumented contrasts, otherwise report descriptions with no decision.
"""
from pathlib import Path
import numpy as np
import pandas as pd
from . import week16 as w, week16_reserve as ctl
from .week15 import require,digest
from runners.stage14.common import filehash,read,REPO,freeze,atomic,now

UNIT="COOL-costello"

from tools import week16_handoffs as handoff
KEY='costello-durable-belief-2024'
LIMIT='The corrected sample and follow-up losses limit generalization. Remaining below the starting belief rating cannot establish calm or acceptance of a particular reply.'
TIMES=('Pre_Belief_Specific','Post_Belief_Specific','followUp_SpecificConspiracyDV_1','followUp2_SpecificConspiracyDV_1')
ARMS=('Treatment','Control')
COMMON=('reduction from baseline','immediate reduction on same people','rebound from post',
        'decline sustained','ten-point decline sustained')
BOUNDS=('observed share difference','missing worst case','missing best case')
LABELS=tuple(t+' · '+s for t in ('2 months','10 days') for s in COMMON+BOUNDS)+tuple(
    t+' · immediate reduction' for t in ('Study 1','Study 2a','Study 2b'))


def sources():
    path=ctl.root()/'_handoffs/repo-requests'/handoff.COMMISSION/'READY.json'
    state=read(w.STATE/'R46.json')
    require(path.resolve()==path and filehash(path)==state['receipt'],'Receipt drift')
    meta=handoff.relevant(read(path))[KEY]
    require(handoff.validate(ctl.root(),meta)==state['checked'][KEY],'Changed Costello input')
    part,=read(ctl.root()/meta['manifest']['path'])['files']
    p=ctl.root()/part['path']
    require(p.name=='costello_belief_panel.csv','Wrong table')
    return [p]+[ctl.root()/meta[k]['path'] for k in ('manifest','source','receipt','schema')]


def inputs(u):
    return ctl.inputs(UNIT,u)+sources()


def trajectory(t):
    early=t[:,0]-t[:,1]
    late=t[:,0]-t[:,2]
    smaller=np.minimum(early,late)
    return np.column_stack((late,early,early-late,smaller>0,smaller>=10))


def extremes(x,treated):
    seen=np.isfinite(x[:,2])
    lo=x[:,0]-np.where(seen,x[:,2],100 if treated else 0)
    hi=x[:,0]-np.where(seen,x[:,2],0 if treated else 100)
    return np.column_stack([seen,lo,hi])


def fixture(u):
    z=np.array([[40.,25.,0.],[50.,46.,50.],[45.,55.,21.],[70.,60.,np.nan]])
    require(np.array_equal(trajectory(z[:3])[:,3:],[ [1,1],[0,0],[0,0] ])
            and np.allclose(extremes(z,True)[3],[0,-30,70])
            and np.allclose(extremes(z,False)[3],[0,70,-30]),'Trajectory logic')
    return dict(zeros=True,missing=True,direction=True)


def contrast(key,labels,values):
    g=ctl.rng([UNIT,key,labels[0]])
    draws=np.zeros((2000,len(labels)))
    p=np.zeros(len(labels))
    for sign,x in zip([1,-1],values,strict=True):
        require(len(x)>=11 and np.isfinite(x).all(),'Arm support')
        p+=sign*x.mean(0)
        draws+=sign*(g.multinomial(len(x),np.full(len(x),1/len(x)),2000)@x)/len(x)
    n=sum(map(len,values))
    return [ctl.entry(key+' · '+label,v,row,n,n) for label,v,row in zip(labels,p,draws.T,strict=True)]


def follow(table,idx,key):
    values=[]
    outer=[]
    for arm in ARMS:
        v=table.loc[(table.StudyNumber==1)&table.ExperimentalCondition.eq(arm),[TIMES[0],TIMES[1],TIMES[idx]]].to_numpy(float)
        outer.append(extremes(v,arm==ARMS[0]))
        valid=np.isfinite(v[:,2])
        require(min(valid.sum(),(~valid).sum())>=11,'Attrition support')
        y=trajectory(v[valid])
        require(np.all((y[:,3:].sum(0)>=11)&((1-y[:,3:]).sum(0)>=11)),'Sustained event support')
        require(np.allclose(y[:,0],y[:,1]-y[:,2]),'Change identity')
        values.append(y)
    return contrast(key,COMMON,values)+contrast(key,BOUNDS,outer)


def early(table):
    out=[]
    for i,name in enumerate(['Study 1','Study 2a','Study 2b'],1):
        y=[table.loc[(table.StudyNumber==i)&table.ExperimentalCondition.eq(k),list(TIMES[:2])].to_numpy(float) for k in ARMS]
        out+=contrast(name,['immediate reduction'],[(x[:,0]-x[:,1])[:,None] for x in y])
    return out


def assemble(u,d,token,replay=False):
    t=None
    if not replay:
        a=pd.read_csv(sources()[0])
        require(len(a)==a.public_response_id.nunique()==2094 and set(a.ExperimentalCondition)==set(ARMS)
                and set(a.isIncludedInAnalysis)=={0,1} and set(a.StudyNumber)=={1,2,3}
                and all((a[k].isna()|a[k].between(0,100)).all() for k in TIMES)
                and a.loc[a.StudyNumber.ne(1),list(TIMES[2:])].isna().all().all(),'Source support')
        t=a[a.isIncludedInAnalysis==1]
        require(t[list(TIMES[:2])].notna().all().all() and len(t)==2044,'Corrected inclusion')
    return ctl.assemble(UNIT,d,token,replay,{'month2':lambda:follow(t,3,'2 months'),
              'day10':lambda:follow(t,2,'10 days'),'early':lambda:early(t)},LIMIT)
