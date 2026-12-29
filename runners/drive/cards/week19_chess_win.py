"""Week 19, MB–MG. Design check dated 28 December 2026.
Lessons 2, 3 and 5 and Controls 6. Leakage inflates null calls and noise hides
plants. Test constructed rivals and recoveries independently. Fail closed on
source drift, a missing condition or disagreement. No partial release.
"""

"""Separate pre-score support and measurement check for the intervening-win
question. No next-game outcome is scored. Keep the frozen one-step study."""
from .week19_run import read,sha,need,LOCAL,STAGE,freeze,atomic,now,R
from . import week19_chess_match as m,week19_chess_cal as cal
from .week19_reconcile import local
from .week19_bind import one
from .week19_kernel import rng,summarize
from numba import njit
import numpy as np
import pyarrow.parquet as pq
import pyarrow.compute as pc

FILES=m.FILES+['week19_chess_cal.py','week19_chess_match.py']
PEAK=11
HUMAN=False
def review(args):
    need(args==['a1'] and local('chess-cal-pace')['eligible'],'Scope')
    need(local('check-pace-source')['terminal']=='ee53cc99e01584ffcf20467309bd2da594a444f92a7c2f064a1db6076c448e24','Census')
    return dict(source=m.review(args),parent=sha(STAGE/'SPILL_PACE.json'),bank=R['arms']['SPILL-1-a1'],
        study='Pre-specified question, secondary operationalization. Loss, win and return contiguous, three different opponents. Win against a rival at least 200 Elo below or at least equal, measured before play. Compare each separately on the same three lag grid from the loss end to return start, requiring both changes of opponent after 60 seconds or more. Pair acute and outplayed in the same player, time control, rating and lag. Require sensitivity for each measurement before comparing. No new Holm slot.')
def win_class(advantage):
    return 1 if advantage>=200 else -1 if advantage<=0 else 0
typed=njit(win_class)
@njit
def select(order,stamp,person,opp,elapsed,cap,exposure,elo,tc,clocks,won):
    out=np.empty((np.count_nonzero(exposure),9),np.int64);cnt=0
    for j in range(1,len(order)-2):
        a=order[j]
        if not exposure[a] or elo[a]<=0 or elapsed[a]<0:continue
        k=order[j+1]
        if not won[k] or elapsed[k]<0 or min(elo[k],elo[k^1])<=0:continue
        group=typed(int(elo[k])-int(elo[k^1]))
        if not group:continue
        p=order[j-1];b=order[j+2]
        if person[p]!=person[b] or elapsed[b]<0:continue
        if not stamp[p]<stamp[a]<stamp[k]<stamp[b] or stamp[a]//86400!=stamp[b]//86400:continue
        if j>1 and person[order[j-2]]==person[p] and stamp[order[j-2]]==stamp[p]:continue
        if j+3<len(order) and person[order[j+3]]==person[b] and stamp[order[j+3]]==stamp[b]:continue
        if opp[a]==opp[k] or opp[a]==opp[b] or opp[k]==opp[b]:continue
        if 1000*(stamp[k]-stamp[a])-elapsed[a]<60000:continue
        if 1000*(stamp[b]-stamp[k])-elapsed[k]<60000:continue
        delta=stamp[b]-stamp[a];ms=delta*1000-elapsed[a]
        if ms>1800000 or not m.observed(clocks,p,tc) or not m.observed(clocks,b,tc):continue
        out[cnt,0]=person[a];out[cnt,1]=p;out[cnt,2]=a;out[cnt,3]=b;out[cnt,4]=ms
        out[cnt,5]=int(stamp[k]-stamp[a]>cap[a] and stamp[b]-stamp[k]>cap[k])
        out[cnt,6]=0 if ms<300000 else 1 if ms<900000 else 2
        out[cnt,7]=exposure[a];out[cnt,8]=group
        cnt+=1
    return out[:cnt].copy()
def fixture():
    need([win_class(x)for x in (-1,0,1,199,200)]==[-1,-1,0,0,1],'Gap')
    p=np.arange(4,dtype=int)*2
    a=np.zeros(8,np.int32);t=a.copy();t[::2]=[0,100,180,245]
    e=a.copy();e[2]=1
    w=a.copy();w[4]=1
    elo=a+1200;elo[4]=1400
    opp=np.arange(8)
    def ex():return select(p,t,a,opp,a,a,e,elo,a.astype('int64'),np.zeros((4,10),np.int32),w)
    need(ex().shape==(1,9),'First possible interval')
    opp[6]=opp[2]
    return len(ex())==0 and cal.fixture()
def worlds(events,n,times,spec,group):
    pid,g=np.unique(events[:,0,0],return_inverse=True)
    bins=events[:,0,6]
    support=[len(np.unique(g[bins==i]))>=11 for i in range(3)]
    if not all(support):return dict(qualified=False,reason='Insufficient independent lag support')
    keys,inv=np.unique(events[:,:,[1,2,3]].ravel(),return_inverse=True)
    p=np.empty(len(keys),int)
    p[inv]=np.repeat(g,6)
    need(np.array_equal(p[inv],np.repeat(g,6)),'Player identity')
    order=np.lexsort((times[keys],p))
    geom=(n,g,bins,np.exp(-events[:,0,4]/480000),p,inv.reshape(-1,2,3),order,None,times[keys])
    bank={i:[float(t)for t in cal.panel(geom,'win-'+str(group)+'-'+str(i),spec)]for i in range(200)}
    decision=summarize(bank,spec)
    return dict(qualified=decision['pass_gate'],decision=decision,statistics=list(bank.values()))
def execute(d,rec):
    a,ticks=m.cached(d)
    won=np.zeros(2*m.TOTAL,np.bool_);pos=0
    with pq.ParquetFile(one('a1'))as pf:
        for batch in pf.iter_batches(batch_size=524288,columns=['game_idx','Result'],use_threads=False):
            k,r=batch.columns
            end=pos+len(batch)
            need(np.array_equal(k.to_numpy(),np.arange(pos,end)),'Frame')
            for i,result in enumerate(('1-0','0-1')):
                won[pos*2+i:end*2:2]=pc.fill_null(pc.equal(r,result),False).to_numpy(zero_copy_only=False)
            pos=end
            atomic(d/'STEP.json',dict(source='a1',stage='win eligibility',completed=end,at=now()))
    need(pos==m.TOTAL,'Edition')
    events=select(*(a[q] for q in 'order stamp person opp elapsed cap exposure elo tc'.split()),ticks,won)
    with np.load(cal.D/'work/layout.npz',allow_pickle=False) as f:bounds=f['bounds']
    need(sha(cal.D/'work/layout.npz')==read(cal.D/'STRUCTURE.json')['geometry'],'Deciles')
    n=read(cal.D/'STRUCTURE.json')['universe']
    records={}
    for group,label in [(1,'lower'),(-1,'peer')]:
        ev=events[events[:,8]==group]
        matches=m.pairs(ev,a['tc'],a['elo'],bounds)
        sub=ev[matches]
        dest=d/'work'/(label+'.npy')
        with dest.open('xb')as f:np.save(f,sub,allow_pickle=False)
        out=worlds(sub,n,a['stamp'],rec['parameters']['bank'],group)
        freeze(d/'work'/(label+'.json'),out)
        records[label]=dict(pairs=sha(dest),control=sha(d/'work'/(label+'.json')),qualified=out['qualified'])
        atomic(d/'STEP.json',dict(at=now(),completed=len(records),source='a1',stage='controls'))
    freeze(d/'STRUCTURE.json',dict(universe=n,inputs=records))
    return dict(release=False,human_fold=False,structure=sha(d/'STRUCTURE.json'))
