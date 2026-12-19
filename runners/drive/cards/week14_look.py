"""Random-price first positive lead reference."""
import numpy as np
import os
from pathlib import Path
from .week14 import require,report
from .week14_common import means,interval
from . import week13_look as L,week13 as old
for key in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):os.environ[key]='1'
def inputs(u):
    return {**L.inputs('LOOK-next'),Path(L.__file__):None,Path(old.__file__):None}
def fixture(u):
    require(abs(float(L.h.worth(1,0,0))-.687609)<.00001,'Wrong prize distribution')
    return dict(stop=25,worth=True)
def run(u,d):
    tasks=[t for t in L.setup() if t['layout']=='random']
    X,y,ok,p,task,meta=L.build(tasks,'paid',False)
    seen=(~ok[:,:25]).any(1)
    lead=X[:,0,11]>0
    ix=np.flatnonzero(lead)[np.unique(meta[lead,0],return_index=True)[1]]
    require([len(tasks),len(X),int(seen.sum()),len(ix)]==[2500,14561,11524,1287],'First lead support')
    require(np.max(abs((X[:,:,-1]-float(L.h.worth(1,0,0))*X[:,:,2]+X[:,:,1])[ok&~seen[:,None]]))<1e-8,'Entry identity')
    losses=[]
    for cols in (list(range(15)),[*range(15),16]):
        v,_=L.baseline(X[ix],y[ix],ok[ix],p[ix],task[ix],u,cols)
        losses.append(means(L.loss(v,y[ix],ok[ix]),p[ix]))
    dif=losses[0]-losses[1]
    name='Single-reveal gain'
    return report('Does one more look have predictive value at the first positive lead?', 'Callaway Experiment 5. All random-price tasks, with choice prediction restricted to the first positive best-option gap.',
        'Replay legal actions with stop. Check the exact opening price and weight identity. Compare five held-person conditional logit fits with 15 direct columns against adding discrete expected improvement. Resample person means 2,000 times.',
        [[name,float(dif.mean()),'nats per choice'],['Direct loss',float(losses[0].mean()),'nats per choice'],['Augmented loss',float(losses[1].mean()),'nats per choice'],['Random-price entries',2500,'tasks'],['Paid opportunities',len(X),'states'],['Before reveal',int((~seen).sum()),'states'],['After reveal',int(seen.sum()),'states'],['First positive gap',len(ix),'tasks'],['Excluded tasks',len(tasks)-len(ix),'tasks'],['Stopped at first gap',int(sum(y[ix]==25)),'tasks'],['People',len(dif),'people']],
        'The selected gap follows earlier choices. The direct rival is linear. This exposed reference cannot decide whether people compute value. Stronger rivals and controls are outstanding.',intervals={name:interval(dif,u)},sizes={name:len(dif)})
