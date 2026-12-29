"""Week 19, MB–MG. Design check dated 28 December 2026.
Lessons 2, 3 and 5 and Controls 6. Leakage inflates null calls and noise hides
plants. Test constructed rivals and recoveries independently. Fail closed on
source drift, a missing condition or disagreement. No partial release.
"""
from .week19_run import R,need,read,freeze,atomic,now,sha,LOCAL
from . import week19_bind as b,week19_kernel as k
from .week19_cal import dependency
import numpy as np
import pandas as pd
from scipy.optimize import linear_sum_assignment

HUMAN=False
PEAK=1
FILES=['week19_kernel.py','week19_bind.py','week19_run.py','week19_cal.py']
NEEDS=['str.satis_'+str(i) for i in (1,2,6)]
AFFECT=['emotions.daily_'+str(i) for i in range(10,19)]
ARM='NONFUNG-AUDIT-1-bw'
def review(args):
    need(args==['model-rebind'],'Unconditional diary specification')
    return dict(arm=ARM,bind=dependency(args[0],'bw'),bank=R['arms'][ARM])

def mask():
    base=pd.read_csv(b.one('bw','baseline'),usecols=['ID'],dtype={'ID':str})
    need(base.ID.notna().all() and base.ID.is_unique,'Roster')
    core=base.set_index('ID').index
    grid=[]
    for t in range(1,8):
        f=pd.read_csv(b.one('bw',f'followup{t} '),usecols=['ID']+NEEDS+AFFECT,dtype={'ID':str})
        need(f.ID.is_unique and f.ID.isin(core).all(),'Unmapped diary key')
        grid.append(f.set_index('ID').reindex(core).notna().all(axis=1).values)
    return np.array(grid).T

def match(eligible,contrast,intensity):
    # Maximum-cardinality, minimum distance. Unmatched waves retain zero.
    pairs=[]
    for g,row in enumerate(eligible):
        a=np.flatnonzero(row & (contrast[g]>0))
        b0=np.flatnonzero(row & (contrast[g]<0))
        if not a.size or not b0.size:continue
        dist=abs(intensity[g,a,None]-intensity[g,None,b0].reshape(1,-1))
        price=np.where(dist<=.50,dist,100.)
        i,j=linear_sum_assignment(price)
        pairs.extend((g,int(a[u]),int(b0[v]))for u,v in zip(i,j)if price[u,v]<100)
    return np.array(pairs,dtype=int).reshape(-1,3)

def weights(pairs,n,y):
    g,t,u=pairs.T
    count=np.bincount(g,minlength=n)
    diff=np.bincount(g,weights=y[g,t]-y[g,u],minlength=n)
    return diff/np.maximum(1,count),diff*n/max(1,len(g))

def simulate(m,i):
    n,t=m.shape
    out=[]
    for world in ('unrelated','shared','plant'):
        r=k.rng(ARM,world,i)
        cue=r.normal(size=m.shape)
        intensity=r.normal(size=m.shape)+.3*r.normal(size=(n,1))
        reliability=np.sqrt(.65)
        noisy=lambda x:reliability*x+np.sqrt(.35)*r.normal(size=m.shape)
        contrast=noisy(cue)
        match_on=noisy(intensity)
        pairs=match(m,contrast,match_on)
        base=.4*r.normal(size=(n,1))+r.normal(size=m.shape)
        if world=='shared':base+=.4*intensity
        residual=noisy(base)
        for dose in ([.15,.25] if world=='plant' else [0.]):
            y=residual+reliability*dose*cue
            a,b0=weights(pairs,n,y)
            score=k.test(a)
            out.append(score if world=='plant' else abs(score))
    return out

def fixture():
    m=np.ones((2,4),bool)
    a=np.array([[2,-2,2,-2],[1,1,1,1.]])
    i=np.array([[0,.1,.42,.81],[1,1,1,1]])
    pairs=match(m,a,i)
    need(pairs.tolist()==[[0,0,1],[0,2,3]],'One-to-one pairing')
    person,episodes=weights(pairs,2,a)
    need(person.tolist()==[4,0] and episodes.tolist()==[8,0],'Whole population')
    return True

def execute(d,rec):
    m=mask()
    need(len(m)==337,'Check diary universe')
    freeze(d/'STRUCTURE.json',dict(n=len(m),waves=m.shape[1],mask=k.hashlib.sha256(m.tobytes()).hexdigest()))
    bank={}
    for i in range(200):
        bank[i]=simulate(m,i)
        freeze(d/'work'/f'{i:04d}.json',dict(panel=i,statistics=bank[i]))
        if i%5==4:atomic(d/'STEP.json',dict(at=now(),source=ARM,completed=i+1))
    return dict(release=False,human_fold=False,arm=ARM,structure=sha(d/'STRUCTURE.json'),
                panels={str(i):sha(d/'work'/f'{i:04d}.json') for i in bank},
                decision=k.summarize(bank,R['arms'][ARM]))
