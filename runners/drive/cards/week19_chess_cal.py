"""Week 19, MB–MG. Design check dated 28 December 2026.
Lessons 2, 3 and 5 and Controls 6. Leakage inflates null calls and noise hides
plants. Test constructed rivals and recoveries independently. Fail closed on
source drift, a missing condition or disagreement. No partial release.
"""

"""Fixed-geometry early pace controls. Calendar times, exposure and perfect
player matching only. No next-game outcomes are opened."""
import numpy as np
from .week19_run import R,LOCAL,need,sha,freeze,read,atomic,now
from .week19_reconcile import local
from .week19_kernel import rng,summarize
from .week19_chess_match import GAME,PINS
FILES=['week19_chess_match.py','week19_chess_layout.py','week19_clocks.py','week19_kernel.py',
       'week19_reconcile.py','week19_run.py','week19_cal.py','week19_bind.py']
HUMAN=False
PEAK=3
D=LOCAL/'chess-match'
PIN='1c68ceaaf964f3262b3f3cbe9a8ef69e6514c3eda1178b44a67f0e4f44f8f706'
def review(args):
    need(args==['a1'] and local(D.name)['terminal']==PIN,'July mask')
    need(sha(D/'STRUCTURE.json')==read(D/'RESULT.json')['structure'],'Mask digest')
    return dict(match=PIN,arm='SPILL-1-a1',bank=R['arms']['SPILL-1-a1'],
        outcome='Early pace is minus log one plus mean seconds for focal plies two through five after increment adjustment. Standardize against preceding games. Aggregate within lag then player. Absent players contribute zero. For equal-mass data the pretrend determines post vs change. Use signed three-bin gradient for recovery. No exposure interchange.')
def read_frame():
    meta=read(D/'STRUCTURE.json')
    p=D/'work'/'layout.npz'
    need(meta['geometry']==sha(p),'Pair indices')
    with np.load(p,allow_pickle=False)as f:
        pairs=f['events'][f['pairs']]
    pid,groups=np.unique(pairs[:,0,0],return_inverse=True)
    need(len(pid)==meta['matched_people'] and (pairs[:,:,7]==[1,-1]).all(),'Participants')
    return meta['universe'],pairs,groups,pairs[:,0,6]
def pooled(n,g,y):
    sz=np.bincount(g);tot=np.bincount(g,y)
    v=tot/np.maximum(1,sz)
    s=v.sum()
    sd=np.sqrt(max(0.,(n*v.dot(v)-s*s)/(n-1)))
    return s/n,(s/sd if sd else 0.)
def estimator(n,groups,bins,after,before):
    mu,_=pooled(n,groups,after)
    b,lead=pooled(n,groups,before)
    diff=abs(lead)>1.959963984540054 and abs(b)>.25*abs(mu)
    d=after-before if diff else after
    means=[];z=[]
    for i in range(3):
        pick=bins==i
        m,t=pooled(n,groups[pick],d[pick])
        means.append(m);z.append(t)
    return z[0],lead,bool(means[0]>means[1]>means[2]),diff
def fixture():
    x=np.arange(60)%3
    g=np.arange(60)
    a=np.exp(-x*.8)
    z,v,ok,change=estimator(100,g,x,a,np.zeros(60))
    need(ok and z>2 and not v and not change,'Known lag pattern')
    return bool(estimator(100,g,x,a,.9*a)[3])
def prepare():
    n,t,g,bins=read_frame()
    idx=t[:,:,[1,2,3]]
    # Repeated event references share one process realization.
    rows,back=np.unique(idx.ravel(),return_inverse=True)
    stamp=GAME/'work'/'stamp.npy'
    need(sha(stamp)==read(GAME/'STRUCTURE.json')['cache']['stamp'],'Clock stamps')
    secs=np.load(stamp,mmap_mode='r',allow_pickle=False)[rows]
    p=np.empty(len(rows),np.int64)
    p[back]=np.repeat(g,6)
    need((p[back]==np.repeat(g,6)).all(),'Exposure crosses player')
    order=np.lexsort((secs,p));start=np.flatnonzero(np.r_[True,np.diff(p[order])!=0])
    signal=np.exp(-t[:,0,4]/480000)
    return n,g,bins,signal,p,back.reshape(idx.shape),order,start,secs
from numba import njit
@njit
def serial(order,p,noise):
    for i in range(1,len(order)):
        j=order[i];k=order[i-1]
        if p[j]==p[k]:noise[j]=.6*noise[k]+.8*noise[j]
def panel(info,i,spec):
    n,g,bins,signal,p,idx,order,_,secs=info
    r=rng('a1',i,'series')
    y=r.normal(size=len(p))
    serial(order,p,y)
    y+=r.normal(size=int(p.max())+1)[p]+.15*np.cos(2*np.pi*(secs%86400)/86400)
    prior=y[idx[:,0,0]]-y[idx[:,1,0]]
    after=y[idx[:,0,2]]-y[idx[:,1,2]]
    z,lead,_,_=estimator(n,g,bins,after,prior)
    powers=[]
    for dose in spec['doses']:
        u,_,gradient,_=estimator(n,g,bins,after+signal*dose,prior)
        powers.append(u if gradient else 0.)
    return [abs(z),abs(lead),*powers]
def execute(d,rec):
    spec=rec['parameters']['bank']
    info=prepare()
    freeze(d/'STRUCTURE.json',dict(match=PIN,N=info[0],lag='closed 60 to 1800 seconds'))
    bank={}
    for i in range(200):
        bank[i]=list(map(float,panel(info,i,spec)))
        freeze(d/'work'/f'{i:04d}.json',dict(panel=i,statistics=bank[i]))
        if i%5==4:atomic(d/'STEP.json',dict(at=now(),source='a1',completed=i+1))
    return dict(arm='SPILL-1-a1',release=False,human_fold=False,structure=sha(d/'STRUCTURE.json'),
                 panels={str(i):sha(d/'work'/f'{i:04d}.json')for i in bank},decision=summarize(bank,spec))
