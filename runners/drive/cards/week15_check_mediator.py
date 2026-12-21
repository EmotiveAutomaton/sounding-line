"""Independent six-order forecast and bargaining reconstruction.
DESIGN CHECK (2026-12-21)
Lessons read: LESSONS sections 2, 3, 5 and CONTROLS section 1.
Gates, null/alternative/direction: under the null a leaked issue can alter
the proposed allocation. Under the alternative lawful prefixes recover
all five mean comparisons. The failure direction of an answer leak is upward.
Verdict bands per arm, exhaustive: disagreements hold the lead. Agreement
cannot establish acceptance.
"""
import re
import numpy as np
from pathlib import Path
from sklearn.linear_model import LogisticRegression
from . import week15_check_ceiling as audit
from .week15 import require,report,read,result,rng,completed,DESIGN

GROUP=audit.GAME.with_name('LOCAL_GROUPS.json')
TYPES=np.array([[3,4,5],[3,5,4],[4,3,5],[4,5,3],[5,3,4],[5,4,3]])

def inputs(u):return {**audit.inputs(u),Path(audit.__file__):None,GROUP:None,DESIGN/'MEDIATOR.md':None}

def text(log,k):
    own=[i for i,z in enumerate(log) if z['id']==k]
    words=re.findall(r'\w+',' '.join(log[i]['text'] for i in own).lower())
    offer=[log[i]['task_data']['issue2youget'] for i in own if log[i]['text']=='Submit-Deal']
    declines=[log[i-1]['task_data']['issue2theyget'] for i in own if log[i]['text']=='Reject-Deal']
    def values(v):return [int(v[n.title()]) for n in audit.NAMES]
    zero=[0,0,0]
    return [len(log),len(own),*[words.count(n) for n in audit.NAMES],len(offer),
        *(values(offer[-1]) if offer else zero),*np.sum([zero]+[values(v) for v in offer],0),
        *(values(declines[-1]) if declines else zero),len(declines)]

def fixture(u):
    require(text([dict(id='x',text='Water; food')],'x')[2:5]==[1,1,0],'Tokenizer')
    return dict(independent=True)

def run(u,directory):
    data,w,p,keep,d=audit.unpack()
    alloc=audit.OPTIONS
    left=alloc@TYPES.T
    right=(3-alloc)@TYPES.T
    A=w[:,0]@alloc.T
    B=w[:,1]@(3-alloc).T
    best=(A+B).max(1)
    groups=np.array(read(GROUP))
    folds=(rng('W15-MED-FOLD').permutation(groups.max()+1)%5)[groups]
    classes=[tuple(t) for t in TYPES]
    y=np.array([classes.index(tuple(row)) for row in w.reshape(-1,3)])
    out={}
    for cutoff in ['4','6','8','10','pre-offer']:
        rows=[]
        for row in data:
            log=row['chat_logs']
            end=next((j for j,r in enumerate(log) if r['text']=='Submit-Deal'),len(log)) if cutoff=='pre-offer' else int(cutoff)
            rows.extend(text(log[:end],k) for k in sorted(row['participant_info']))
        x=np.array(rows,dtype=float)
        belief=np.zeros((len(x),6))
        for j in range(5):
            test=folds.flatten()==j
            train=np.repeat(np.all(folds!=j,axis=1),2)
            scale=x[train].std(0)
            Z=(x-x[train].mean(0))/np.where(scale>0,scale,1)
            belief[test]=LogisticRegression(max_iter=1500).fit(Z[train],y[train]).predict_proba(Z[test])
        aa=belief[::2]@left.T
        bb=belief[1::2]@right.T
        # Integrate over all 36 order pairs, independent of the shortcut used in the first fit.
        joint=(belief[::2,:,None]*belief[1::2,None,:]).reshape(-1,36)
        score=joint@((left[:,:,None]-d)*(right[:,None,:]-d)).reshape(64,36).T
        score[np.minimum(aa,bb)<d-1e-10]=-np.inf
        which=np.argmin(np.where(score>=score.max(1)[:,None]-1e-10,np.round(abs(aa-bb),10),np.inf),1)
        selected=np.stack([A[np.arange(len(A)),which],B[np.arange(len(A)),which]],1)
        v=selected[keep]
        own=p[keep]
        for key,value in [('proposed sum',v.sum(1)),('proposed product',(v-d).prod(1)),('proposed worse off',v.min(1)),
                ('proposal dominates',((v>=own).all(1)&(v>own).any(1))),('agreement dominates',((v<=own).all(1)&(v<own).any(1))),
                ('captured',(v.sum(1)-36)/(best[keep].mean()-36)),('difference',v.sum(1)-own.sum(1))]:
            out[cutoff+' '+key]=float(np.mean(value))
    spec=result('PARETO-mediator')
    expected={label:v for label,v,_ in spec['rows']}
    bad=[k for k,v in out.items() if round(v,3)!=round(expected[k],3) or np.sign(v)!=np.sign(expected[k]) or spec['sizes'][k]!=int(keep.sum())]
    return report('Do independently constructed forecasts recover the pre-offer comparison?', 'Same bargaining projection, same eligibility and group split.',
        'Rebuild the public features and standardization. Integrate the product explicitly over all 36 pairs of orders and check signs, agreement denominators and rounding at all five cutoffs.',
        [['Means checked',len(out),'contrasts'],['Mismatches',len(bad),'contrasts'],['Agreements',int(keep.sum()),'dialogues']],
        'The held split and fitted model class are common to both implementations.',gate='closed' if bad else 'open',differences=bad)
