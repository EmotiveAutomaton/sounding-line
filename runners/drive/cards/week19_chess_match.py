"""Week 19, MB–MG. Design check dated 28 December 2026.
Lessons 2, 3 and 5 and Controls 6. Leakage inflates null calls and noise hides
plants. Test constructed rivals and recoveries independently. Fail closed on
source drift, a missing condition or disagreement. No partial release.
"""

"""Whole July frame. Never select pairs by post-shock behavior.
W-only cache of row offsets for predeclared matching and independent verification.
"""
from .week19_run import LOCAL,read,need,sha,freeze,atomic,now
from .week19_reconcile import local
from .week19_clocks import TOTAL
from .week19_cal import dependency
import numpy as np
from numba import njit
PEAK=9
HUMAN=False
FILES=['week19_run.py','week19_reconcile.py','week19_cal.py','week19_kernel.py','week19_bind.py',
       'week19_clocks.py','week19_chess_layout.py']
GAME=LOCAL/'chess-layout'
START=LOCAL/'chess-clocks'
PINS={'chess-layout':'9c81354cbcd97676068e7a842ecc07aa51078f0c6ecca2544568d1d2124b576f',
      'chess-clocks':'ba58934290ccdf89bb90eff59a8806efb86776294d259717b619c19a90aca2b8'}
def review(args):
    need(args==['a1'],'A1 support')
    for tag,h in PINS.items():need(local(tag)['terminal']==h,'Parent review')
    need(sha(GAME/'STRUCTURE.json')==read(GAME/'RESULT.json')['structure'],'Projection')
    return dict(sources=PINS,fields=dependency('spill-rebind','a1'),
     rule='Calendar order. Match distinct losses without reuse by player, rating decile, time control and lag interval. Require pre-event pace for the lead check. Flag explicit sensitivity separately.')
def cached(d):
    info=read(GAME/'STRUCTURE.json')
    data={}
    for key,digest in info['cache'].items():
        f=GAME/'work'/(key+'.npy')
        need(sha(f)==digest,'Input bytes')
        data[key]=np.load(f,mmap_mode='r',allow_pickle=False)
        need(len(data[key])==2*TOTAL,'Player frame')
        atomic(d/'STEP.json',dict(at=now(),source='a1',stage='verified arrays',completed=len(data)))
    p=START/'work'/'first-ten-ms.i4'
    need(p.stat().st_size==40*TOTAL and sha(p)==read(START/'RESULT.json')['clock_hash'],'Ply receipt')
    return data,np.memmap(p,dtype='<i4',mode='r',shape=(TOTAL,10))
@njit
def observed(clocks,r,tc):
    game=r//2
    inc=tc[r]&4294967295
    if inc>86400:return False
    for j in range(r%2,10,2):
        value=clocks[game,j]
        if value<0:return False
        if j>=2 and value-clocks[game,j-2]>1000*inc:return False
    return True
@njit
def eligible(order,stamp,person,opp,elapsed,cap,exposure,elo,tc,clocks):
    sites=np.empty((np.count_nonzero(exposure),8),np.int64)
    count=0
    for j in range(1,len(order)-1):
        a=order[j]
        if not exposure[a] or elapsed[a]<0 or elo[a]<=0:continue
        p=order[j-1];b=order[j+1]
        if person[p]!=person[a] or person[b]!=person[a] or elapsed[b]<0:continue
        if not stamp[p]<stamp[a]<stamp[b] or stamp[a]//86400!=stamp[b]//86400:continue
        if j>=2:
            t=order[j-2]
            if person[t]==person[p] and stamp[t]==stamp[p]:continue
        if j+2<len(order):
            t=order[j+2]
            if person[t]==person[b] and stamp[t]==stamp[b]:continue
        if opp[a]==opp[b]:continue
        dt=stamp[b]-stamp[a]
        ms=1000*dt-elapsed[a]
        if not 60000<=ms<=1800000:continue
        if not observed(clocks,p,tc) or not observed(clocks,b,tc):continue
        sites[count,0]=person[a]
        sites[count,1]=p
        sites[count,2]=a
        sites[count,3]=b
        sites[count,4]=ms
        sites[count,5]=1 if dt>cap[a] else 0
        sites[count,6]=0 if ms<300000 else 1 if ms<900000 else 2
        sites[count,7]=exposure[a]
        count+=1
    return sites[:count].copy()
def pairs(events,tc,elo,bounds):
    # Within fixed strata use source chronology. Never choose the better outcome.
    from collections import defaultdict,deque
    match=[];pending=defaultdict(deque)
    bands=np.searchsorted(bounds,elo[events[:,2]],side='right')
    for i,r in enumerate(events):
        k=(r[0],tc[r[2]],bands[i],r[6])
        wait=pending[k]
        if wait and events[wait[0],7]!=r[7]:
            j=wait.popleft()
            match.append((i,j) if r[7]>0 else (j,i))
        else:wait.append(i)
    return np.asarray(match,dtype=np.int32).reshape(-1,2)
def fixture():
    m=np.array([[2,0,1,2,60000,0,0,1],[2,3,4,5,61000,0,0,-1],
                [2,6,7,8,900000,1,2,1],[2,8,9,10,900000,1,2,-1]],dtype=np.int64)
    tc=np.full(12,15<<32,dtype=np.int64)
    elo=np.full(12,1250)
    elo[9]=1300
    need(pairs(m,tc,elo,[1280]).tolist()==[[0,1]],'Match boundaries')
    x=np.zeros((4,10),np.int32)
    x[0,2]=500
    return bool(not observed(x,0,tc) and observed(x,1,tc))
def execute(d,rec):
    data,clocks=cached(d)
    atomic(d/'STEP.json',dict(at=now(),source='a1',stage='project chronology',completed=0))
    seq='order stamp person opp elapsed cap exposure elo tc'.split()
    events=eligible(*(data[k] for k in seq),clocks)
    v=data['elo']
    hist=np.bincount(v[v>0])
    dec=np.searchsorted(hist.cumsum(),np.arange(1,10)*hist.sum()/10)
    need(np.min(np.diff(dec))>0,'Tied decile thresholds')
    match=pairs(events,data['tc'],v,dec)
    need(len(match)>0 and len(np.unique(match))==2*len(match),'Reused exposure')
    need(np.array_equal(events[match[:,0],0],events[match[:,1],0])and
         np.array_equal(events[match[:,0],6],events[match[:,1],6]),'Pair identity')
    out=d/'work'/'layout.npz'
    with out.open('xb') as f:np.savez(f,events=events,pairs=match,bounds=dec)
    n=read(GAME/'STRUCTURE.json')['players']
    freeze(d/'STRUCTURE.json',dict(universe=n,geometry=sha(out),candidate_count=len(events),
            support=np.bincount(events[match[:,0],6],minlength=3).tolist(),matched_people=len(np.unique(events[match[:,0],0]))))
    return dict(human_fold=False,release=False,structure=sha(d/'STRUCTURE.json'))
