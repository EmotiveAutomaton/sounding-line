"""Week 19, MB–MG. Design check dated 28 December 2026.
Lessons 2, 3 and 5 and Controls 6. Leakage inflates null calls and noise hides
plants. Test constructed rivals and recoveries independently. Fail closed on
source drift, a missing condition or disagreement. No partial release.
"""

"""A1 secondary measurement check. No evaluations scored. We use only the
validity bitmap for the annotation field. No outcome threshold or imputation."""
import numpy as np
import pyarrow.parquet as pq
import pyarrow.compute as pc
from .week19_run import read,sha,need,freeze,atomic,now,STAGE,LOCAL,R
from .week19_bind import one
from . import week19_chess_cal as base
from .week19_kernel import rng,summarize
FILES=base.FILES+['week19_chess_cal.py']
PEAK=3
HUMAN=False
def review(args):
    need(args==['a1'] and base.local('chess-cal-pace')['eligible'],'A1 only')
    return dict(source=base.review(args),bank=R['arms']['SPILL-1-a1'],parent=sha(STAGE/'SPILL_PACE.json'),
        design='Conditional variance of annotated minimum, not a move trajectory. Use the original match without replacement, same focal color in both lead and return within and across pairs. All four annotations required. Freeze center and scale on preceding games. Compare paired squared deviations in preceding-dispersion units. Hold if lag supports or calibration fail. No new protected slot.')
def mask(t,valid):
    r=t[:,:,[1,3]].reshape(-1,4)
    return valid[r//2].all(1)&np.all(r%2==r[:,0:1]%2,axis=1)
def fixture():
    t=np.zeros((3,2,4),int)
    t[0,1,3]=1
    t[1,1,3]=2
    t[2,:,:]=5
    return mask(t,np.array([1,0,1],bool)).tolist()==[False,False,True]
def panel(layout,i,spec):
    n,g,bins,signal,p,idx,order,secs=layout
    r=rng('minimum-variance',i)
    y=r.normal(size=len(p))
    base.serial(order,p,y)
    y+=r.normal(size=p.max()+1)[p]+.15*np.cos(2*np.pi*(secs%86400)/86400)
    v=(y-y[idx[:,:,0]].mean())**2
    v/=v[idx[:,:,0]].std()
    lead=v[idx[:,0,0]]-v[idx[:,1,0]]
    post=v[idx[:,0,1]]-v[idx[:,1,1]]
    z,placebo,_,_=base.estimator(n,g,bins,post,lead)
    tests=[abs(z),abs(placebo)]
    for dose in spec['doses']:
        u,_,desc,_=base.estimator(n,g,bins,post+dose*signal,lead)
        tests.append(u if desc else 0.)
    return list(map(float,tests))
def execute(d,rec):
    n,t,_,_=base.read_frame()
    total=read(LOCAL/'chess-layout/STRUCTURE.json')['games']
    valid=np.empty(total,bool);j=0
    with pq.ParquetFile(one('a1')) as source:
        for batch in source.iter_batches(columns=['game_idx','min_eval_cp'],batch_size=1048576,use_threads=False):
            index,val=batch.columns
            end=j+len(batch)
            need(np.array_equal(index.to_numpy(),np.arange(j,end)),'Chronology')
            valid[j:end]=pc.is_valid(val).to_numpy(zero_copy_only=False);j=end
            atomic(d/'STEP.json',dict(at=now(),source='a1',completed=j,stage='annotation availability'))
    need(j==total,'Coverage')
    inc=mask(t,valid)
    dest=d/'work'/'inclusion.npy'
    with dest.open('xb')as f:np.save(f,inc,allow_pickle=False)
    t=t[inc]
    bins=t[:,0,6]
    u,g=np.unique(t[:,0,0],return_inverse=True)
    support=all(np.unique(g[bins==a]).size>=11 for a in range(3))
    freeze(d/'STRUCTURE.json',dict(mask=sha(dest),support=support,universe=n))
    result=dict(release=False,human_fold=False,structure=sha(d/'STRUCTURE.json'),eligible=False)
    if not support:return result
    ix=t[:,:,[1,3]]
    rows,back=np.unique(ix.ravel(),return_inverse=True)
    p=np.empty(len(rows),int)
    p[back]=np.repeat(g,4)
    need(np.array_equal(p[back],np.repeat(g,4)),'Player key')
    stamp=base.GAME/'work'/'stamp.npy'
    need(sha(stamp)==read(base.GAME/'STRUCTURE.json')['cache']['stamp'],'Chronology pin')
    secs=np.load(stamp,mmap_mode='r')[rows]
    geo=n,g,bins,np.exp(-t[:,0,4]/480000),p,back.reshape(ix.shape),np.lexsort((secs,p)),secs
    spec=rec['parameters']['bank']
    tests={i:panel(geo,i,spec)for i in range(200)}
    decision=summarize(tests,spec)
    result.update(eligible=decision['pass_gate'],decision=decision,tests=list(tests.values()))
    return result
