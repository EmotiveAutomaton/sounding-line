"""Independent separation loss accounting on the minimal role projection.
DESIGN CHECK (2026-12-21)
Lessons read: LESSONS sections 2, 3 and 5 and CONTROLS section 1.
Gates, null/alternative/direction: under the null the prior alone can
match the held predictor. Under the alternative the two scores differ.
The failure direction of including held roles in fitting is an upward gain.
Verdict bands per arm, exhaustive: any sign, rounding or support discrepancy
holds the comparison. Agreement only validates the calculation.
"""
from .week15 import report,completed,read,result,require,rng,DESIGN
from sklearn.linear_model import LogisticRegression
from pathlib import Path
import numpy as np
from . import week15_check_mediator as chk

def inputs(u):return {**chk.inputs(u),Path(chk.__file__):None,DESIGN/'SEPARATION.md':None}

def fixture(u):return chk.fixture(u)

def run(u,d):
    groups=np.array(read(chk.GROUP))
    x=[]
    y=[]
    for row in read(chk.audit.GAME):
        for who,role in sorted(row['participant_info'].items()):
            x.append(chk.text(row['chat_logs'][:4],who)[2:5])
            y.append(chk.audit.NAMES.index(role['value2issue']['High'].lower()))
    x=np.array(x)
    y=np.array(y)
    def compute(f):
        a=np.zeros(len(x))
        for j in range(5):
            test=f.flatten()==j
            train=np.repeat((f[:,0]!=j)&(f[:,1]!=j),2)
            model=LogisticRegression(max_iter=500).fit(x[train],y[train])
            ref=(1+np.bincount(y[train]))/(3+train.sum())
            prob=model.predict_proba(x[test])[np.arange(test.sum()),y[test]]
            a[test]=np.log(prob/ref[y[test]])
        return a
    base=compute(np.repeat(rng('DYAD-casino').permutation(len(groups))%5,2).reshape(-1,2))
    rows={'Target':[], 'Both':[]}
    for i in range(10):
        f=rng('W15-split',i).permutation(groups.max()+1)[groups]%5
        m=compute(f)
        for name,ix in [('Target',np.ones(len(x),bool)),('Both',np.repeat(f[:,0]==f[:,1],2))]:
            rows[name].append(np.c_[m[ix],base[ix]-m[ix],np.flatnonzero(ix)//2])
    ref={k:v for k,v,_ in result('PARETO-separate')['rows']}
    fail=0
    for label,lst in rows.items():
        a=np.concatenate(lst)
        for key,z in [('gain by dialogue',a[:,0].mean()),('paired drop by dialogue',a[:,1].mean()),
                      ('role tests',len(a)),('unique dialogues',len(np.unique(a[:,2])))]:
            v=ref[label+' '+key]
            fail+=int(round(v,3)!=round(float(z),3) or np.sign(v)!=np.sign(z))
    return report('Do held-key scores and paired drops reproduce?', 'Original dialogue order and frozen grouping.',
        'Recount issue tokens, pool individual held predictions and compare test counts and point estimates in both scopes.',
        [['Discrepancies',fail,'of eight checks'],['Role records',len(x),'roles']],
        'Agreement does not independently establish participant identity.',gate='closed' if fail else 'open')
