"""Joint participant and task exclusion at observed after-reveal decisions.

DESIGN CHECK (2026-12-19)
Failure direction: under the null, allowing the same person into training makes a false positive more likely and the held loss too low. Under the alternative, dropping rare switches can make a true gain look too small. A positive gain has lower candidate loss than rival loss. Reject coverage below or above one per decision.
Lessons read: LESSONS sections 2, 3 and 5, CONTROLS section 1.
Gates, null/alternative/direction: under the null, the added score should not improve held log loss.
Under the alternative the added score should improve held log loss.
Failure direction: Training on either held axis inflates the apparent gain and causes a false positive.
Failure in the other direction: a sign error reverses a true gain into a false negative.
Coverage must equal one under both the null and the alternative, otherwise omitted hard cases bias the gain upward.
Verdict bands per arm, exhaustive: missing intersections, support loss or leakage invalidate the fit.
Every finite covered comparison stays descriptive until the stronger rivals and regenerated controls qualify.
"""
import numpy as np
from pathlib import Path
from runners.stage14.common import atomic
from .week14 import require,report,DESIGN
from .week14_common import interval,means
from . import week14_look as first
L=first.L

def inputs(u):
    return {**first.inputs(u),Path(first.__file__):None,DESIGN/'DEPTH.md':None}

def fixture(u):
    a,b=np.indices((5,5))
    require(sum(((a!=i)&(b!=j)).sum() for i,j in np.ndindex(5,5))==400,'Joint folds')
    return first.fixture(u)

def run(u,d):
    data=[t for t in L.setup() if t['layout']=='random']
    X,y,ok,p,task,meta=L.build(data,'paid',False)
    ix=(~ok[:,:25]).any(1)
    X,y,ok,p,task,meta=[a[ix] for a in (X,y,ok,p,task,meta)]
    require(len(y)==11524,'Reveal support')
    pf=L.st.folds(p,'W14-people')
    tf=L.st.folds(task,'W14-tasks')
    hit=np.zeros(len(y),int)
    losses=np.zeros((2,len(y)))
    for i,j in np.ndindex(5,5):
        train=(pf!=i)&(tf!=j)
        test=(pf==i)&(tf==j)
        require(train.any() and test.any(),'Empty joint cell')
        for k,cols in enumerate([list(range(15)),[*range(15),16]]):
            pred,_=L.fit(X[:,:,cols],y,ok,train,test)
            losses[k,test]=L.loss(pred,y[test],ok[test])
        hit[test]+=1
        atomic(d/'progress-fold.json',dict(done=5*i+j+1,total=25))
    require((hit==1).all(),'Lost intersections')
    last=meta[:,2]
    stop=y==25
    again=(y==last)&~stop
    same=((y%5)==(last%5))&~again&~stop
    switch=~(same|again|stop)
    rows=[['States evaluated',len(y),'states'],['Stop',int(stop.sum()),'choices'],['Same cell',int(again.sum()),'choices'],['Other cell in same option',int(same.sum()),'choices'],['Other option',int(switch.sum()),'choices'],['Switch among continuations',float(switch.sum()/(~stop).sum()),'fraction']]
    iv={};sizes={}
    for axis,key in [('Participant',p),('Task',task)]:
        gain=means(losses[0]-losses[1],key)
        label=axis+' gain'
        rows.extend([[label,float(gain.mean()),'nats per decision'],[axis+' direct loss',float(means(losses[0],key).mean()),'nats per decision'],[axis+' augmented loss',float(means(losses[1],key).mean()),'nats per decision']])
        iv[label]=interval(gain,label)
        sizes[label]=len(gain)
    return report('Does the one-step feature help after a reveal on unseen people and problems?', 'Experiment 5 random-price opportunities after a reveal. Stop remains eligible.',
        'Exclude all training rows sharing either held fold. Predict each of 25 intersections exactly once. Compare direct and augmented conditional logit and resample each evaluation axis separately 2,000 times.',rows,
        'Observed paths only. No policy regeneration, selection correction or recovery claim. Earlier transfer remains void.',intervals=iv,sizes=sizes,headline='Participant gain')
