"""Planning choices after a reveal.
DESIGN CHECK (2026-12-21)
Lessons read: LESSONS sections 2 to 5 and CONTROLS section 1.
Gates, null/alternative/direction: under the null, exact improvement suffices.
Under the alternative, hidden-cell count improves prediction.
The failure direction of counting the chosen reveal is inflated gain.
Verdict bands per arm, exhaustive: stop on broken pins, withhold cells
below eleven contributors, otherwise descriptions only.
"""
from pathlib import Path
from collections import Counter, defaultdict
import numpy as np
from .week15 import require, report, rng, result, completed, DESIGN
from . import week15_bind as b

from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression

L=b.look.L
def inputs(u):
    return {**b.inputs(b.H),Path(b.__file__):None,Path(L.__file__):None,DESIGN/'HORIZON.md':None}

def panel(tasks):
    for t in tasks:
        target=None
        for k,i,rem,scores,lead,last in L.states(t):
            if i<0:continue
            if last>=0 and rem[last]==0:
                target=last%5
                surprise=abs(t['prizes'][last]-5)
            if target is None:continue
            v=L.values(t['weights'],lead,rem)[0]
            valid=rem>0
            own=np.arange(25)%5==target
            stay=v[valid&own]; shift=v[valid&~own]
            yield t['pid'],int(i%5!=target),[max(shift,default=-10.),max(stay,default=-10.),int(len(stay)==0),surprise,int(valid.sum())]

def fixture(u):
    t=dict(price=np.ones(25,int),paid=[0,5,1],weights=np.ones(25),prizes=np.full(25,5),ms=1,pid=0)
    x=list(panel([t]))
    require([v[1] for v in x]==[0,1] and x[0][2][-1]==24,'State ordering')
    return dict(switch=True,stay=True)

def run(u,d):
    pid,y,x=zip(*panel([t for t in L.setup() if t['layout']=='random']))
    x=np.array(x);y=np.array(y)
    ids,g=np.unique(pid,return_inverse=True)
    bound=dict((label,value) for label,value,_ in result(b.H)['rows'])
    require(len(y)==bound['After reveal excluding stops'] and len(ids)>=11,'Mask')
    fold=(rng(u).permutation(len(ids))%5)[g]
    ll=np.zeros((4,len(y)))
    for j,cols in enumerate(([0,1,2],[0,1,2,3],[0,1,2,4],[0,1,2,3,4])):
        for k in range(5):
            train=fold!=k
            test=~train
            values=x[:,cols]
            scale=StandardScaler().fit(values[train])
            fit=LogisticRegression(max_iter=1500).fit(scale.transform(values[train]),y[train])
            require(fit.n_iter_.max()<1500,'Head')
            ll[j,test]=-fit.predict_log_proba(scale.transform(values[test]))[np.arange(test.sum()),y[test]]
    per=np.stack([np.bincount(g,weights=r)/np.bincount(g) for r in ll])
    rows=[['People',len(ids),'people'],['Continuing choices',len(y),'choices']]
    ci={}
    n=len(ids)
    draws=rng('horizon').multinomial(n,np.ones(n)/n,2000)/n
    for key,a in zip(['Improvement alone','Plus surprise','Plus hidden count','Both'],per):
        rows.append([key+' loss',float(a.mean()),'nats per choice'])
    for name,a in zip(['Surprise','Hidden count','Joint','Hidden count given surprise'],[per[0]-per[1],per[0]-per[2],per[0]-per[3],per[1]-per[3]]):
        rows.append([name+' gain',float(a.mean()),'nats per choice'])
        ci[name+' gain']=np.quantile(draws@a,[.025,.975]).tolist()
    passed=a.mean()>=.005 and ci['Hidden count given surprise gain'][0]>0
    return report('Does the number of hidden cells improve forecasts of changing targets?', 'Callaway Experiment 5, random prices.',
        'After a reveal, predict whether the next paid choice changes option column relative to the last revealed one. Use the exact best improvement inside and outside that option, availability and absolute prize departure from five for surprise. Hold out people in five folds and resample their mean gains 2,000 times.',
        rows,'Conditional on paying again, including partial payments. The extra count '+('paid' if passed else 'did not pay')+' for itself given surprise by the .005 nat rule. A cell count cannot establish planning depth.',intervals=ci)
