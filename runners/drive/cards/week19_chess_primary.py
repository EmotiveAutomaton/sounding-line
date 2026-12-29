"""Week 19, MB–MG. Design check dated 28 December 2026.
Lessons 2, 3 and 5 and Controls 6. Leakage inflates null calls and noise hides
plants. Test constructed rivals and recoveries independently. Fail closed on
source drift, a missing condition or disagreement. No partial release.
"""

"""A1. Treat each player as one cluster. Persons with no pair remain zeros."""
import numpy as np
from .week19_kernel import rng
from .week19_run import LOCAL,sha,need,read,atomic,now
from . import week19_chess_cal as cal,week19_check_clock as check
from .week19_chess_match import GAME,START,TOTAL
from .week19_history import release_check
FILES=check.FILES+['week19_check_clock.py']
PEAK=5
HUMAN=True
def review(args):
    return dict(arm='SPILL-1-a1',basis=check.review(args),bootstrap='Whole roster, multinomial, inactive aggregated. Primary earliest lag with later gradient. Prior trend >25 percent and significant forces post-minus-lead. Strict elapsed sensitivity.')
def speed(tick,row,tc):
    i=row//2
    side=row%2
    start=tick[i,side].astype(np.float64)
    end=tick[i,side+8]
    seconds=(start-end)/4000+(tc[row]&0xffffffff)
    need((seconds>=0).all(),'Elapsed discrepancy')
    return -np.log1p(seconds)
def sums(g,y):
    h=np.bincount(g)
    return np.bincount(g,y)/np.maximum(h,1)
def fixture():
    q=np.array([[30000,30000,28000,30000,27000,30000,25000,30000,22000,30000]])
    v=speed(q,np.array([0,1]),np.array([0,1]))
    return bool(np.allclose(v,-np.log([3.,2.])) and np.allclose(sums([0,0,2],[2,4,1]),[3,0,1]))
def execute(d,rec):
    n,t,g,bins=cal.read_frame()
    need(n==read(LOCAL/'chess-whole-history'/'RESULT.json')['n']and release_check(range(n),[]),'R48')
    tc=GAME/'work'/'tc.npy';clock=START/'work'/'first-ten-ms.i4'
    need(sha(tc)==read(GAME/'STRUCTURE.json')['cache']['tc'] and
         sha(clock)==read(START/'RESULT.json')['clock_hash'],'Verified frame')
    tc=np.load(tc,mmap_mode='r',allow_pickle=False)
    tick=np.memmap(clock,dtype='<i4',shape=(TOTAL,10),mode='r')
    lead=speed(tick,t[:,:,1],tc)
    post=speed(tick,t[:,:,3],tc)
    scale=lead.std()
    need(np.isfinite(scale) and scale>0,'Reference scale')
    prior=(lead[:,0]-lead[:,1])/scale
    after=(post[:,0]-post[:,1])/scale
    z,placebo,gradient,diff=cal.estimator(n,g,bins,after,prior)
    final=after-prior if diff else after
    strict=(t[:,:,5]==1).all(axis=1)
    columns={}
    for label,mask,y in [('early',bins==0,final),('gradient',bins==2,final),
                        ('strict',(bins==0)&strict,final),('lead',np.ones(len(g),bool),prior)]:
        need(len(np.unique(g[mask]))>=11,'Contrast support')
        values=sums(g[mask],y[mask])
        v=np.zeros(g.max()+1)
        v[:len(values)]=values
        columns[label]=v if label!='gradient' else columns['early']-v
    x=np.column_stack(list(columns.values()))
    k=len(x)
    prob=np.full(k+1,1/n)
    prob[-1]=(n-k)/n
    rand=rng('a1','player-resample')
    boot=[]
    for i in range(0,2000,20):
        draws=rand.multinomial(n,prob,size=20)[:,:k]
        boot.append((draws@x)/n)
        if i%100==80:atomic(d/'STEP.json',dict(at=now(),source='a1',completed=i+20))
    lo,hi=np.quantile(np.vstack(boot),[.025,.975],axis=0)
    value=x.sum(axis=0)/n
    target={key:[float(value[i]),float(lo[i]),float(hi[i])]for i,key in enumerate(columns)}
    need(np.isfinite(np.array(list(target.values()))).all(),'Finite estimates')
    return dict(n=n,summary=target,z=float(z),pretrend_adjusted=bool(diff),decreasing=bool(gradient),
                target='universe',human_fold=True,release=False)
