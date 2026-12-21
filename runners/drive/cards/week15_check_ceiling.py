"""Independent payoff and dominance enumeration without primary imports.
DESIGN CHECK (2026-12-21)
Lessons read: LESSONS sections 2, 3 and 5 and CONTROLS section 1.
Gates, null/alternative/direction: under the null an incorrect complement
can misstate the sum. Under the alternative all signs and rounded means match.
The failure direction of counting dominated ties as efficient is upward.
Verdict bands per arm, exhaustive: hold every discrepancy. Agreement is a
computational check only.
"""
from pathlib import Path
import numpy as np
from .week15 import completed,report,read,require,result,DESIGN

GAME=completed('PARETO-bind')/'LOCAL_GAME.json'
NAMES=['food','water','firewood']
OPTIONS=np.array([[j//16,j//4%4,j%4] for j in range(64)])

def inputs(u):
    return {GAME:None,DESIGN/'BARGAIN.md':None}

def available(w):
    return np.array([[sum(x*y for x,y in zip(choice,w[0])),sum((3-x)*y for x,y in zip(choice,w[1]))] for choice in OPTIONS])

def boundary(a):
    wins=(a[None,:,:]>=a[:,None,:]).all(2)&(a[None,:,:]>a[:,None,:]).any(2)
    return a[~wins.any(1)]

def fixture(u):
    require(len(boundary(np.array([[1,1],[1,2],[0,3]])))==2 and (OPTIONS[1]==[0,0,1]).all(),'Boundary')
    return dict(independent=True)

def unpack():
    data=read(GAME)
    payouts=[]
    w=[]
    agree=[]
    for z in data:
        info=z['participant_info']
        order=sorted(info)
        rating=[]
        points=[]
        for k in order:
            v=info[k]
            mapped=[v['value2issue'][i].lower() for i in ('Low','Medium','High')]
            rating.append([3+mapped.index(i) for i in NAMES])
            points.append(v['outcomes']['points_scored'])
        w.append(rating)
        payouts.append(points)
        agree.append(z['chat_logs'][-1]['text']=='Accept-Deal')
    p=np.array(payouts)
    keep=np.array(agree)
    values=np.unique(p[~keep])
    d=float(values[0]) if len(values)==1 else 0.
    return data,np.array(w),p,keep,d

def run(u,directory):
    _,w,p,keep,d=unpack()
    records={}
    for pair,own in zip(w[keep],p[keep]):
        a=available(pair)
        front=boundary(a)
        feasible=a[(a>=d).all(1)]
        ideal=feasible.max(0)-d
        even=a[((OPTIONS==1)|(OPTIONS==2)).all(1)]
        def best(fn):
            return np.array([max(feasible,key=lambda v:(fn(v),-abs(v[0]-v[1])))])
        for key,v in [('Agreement',own[None]),('Even split',even),
          ('Nash',best(lambda z:np.prod(z-d))),('Maximum sum',best(lambda z:z.sum())),
          ('Proportional',best(lambda z:(min((z-d)/ideal),z.sum())))]:
            dist=np.min(abs(v[:,None]-front).sum(2),axis=1)
            for label,value in zip(('role A','role B','sum','product','lower payoff','distance','undominated'),
                       (v[:,0],v[:,1],v.sum(1),(v-d).prod(1),v.min(1),dist,dist==0)):
                records.setdefault(key+' '+label,[]).append(value.mean())
    check={'Agreements':int(keep.sum()),'Walk-aways':int((~keep).sum()),'Disagreement reference':d}
    check.update({k:np.mean(v) for k,v in records.items()})
    expected=result('PARETO-ceiling')['rows']
    bad=[label for label,x,_ in expected if label not in check or np.sign(check[label])!=np.sign(x) or round(float(check[label]),3)!=round(x,3)]
    return report('Does a second enumeration recover the bargaining ceiling?', 'All CaSiNo agreements and walk-aways.',
        'Rebuild allocations by base-four digits. Use a pairwise domination matrix and independent ranking rules. Check every aggregate and support count at three decimals.',
        [['Compared quantities',len(expected),'quantities'],['Mismatches',len(bad),'quantities'],['Agreements',int(keep.sum()),'dialogues']],
        'Both calculations share the recorded point sheets.',gate='closed' if bad else 'open',differences=bad)
