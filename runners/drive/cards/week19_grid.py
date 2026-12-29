"""Week 19, MB–MG. Design check dated 28 December 2026.
Lessons 2, 3 and 5 and Controls 6. Leakage inflates null calls and noise hides
plants. Test constructed rivals and recoveries independently. Fail closed on
source drift, a missing condition or disagreement. No partial release.
"""

"""Tier 2. No future values available to the grid selection or simulated controls."""
from .week19_run import LOCAL,STAGE,need,read,freeze,now,atomic,sha,R
from . import week19_chess_cal as ca
from .week19_kernel import summarize
import numpy as np
HUMAN=False
PEAK=3
FILES=ca.FILES+['week19_chess_cal.py','week19_deep_report.py','week19_deep_check.py','week19_grid_release.py','week19_release.py','../../../docs/design/stage-15/week19/CLOCK_GRIDS.md']
TYPES=['bullet','blitz','strict']
def review(args):
    need(args==['a1'],'Unit')
    p=STAGE/'DEEP.json'
    need(p.is_file(),'First reserve pending')
    record=LOCAL.parent/'r1-to-r3/FIRST.json'
    check=read(record)
    need(check['data']==sha(p) and check['report']==sha(STAGE.parents[2]/'docs/exchange/r48/W19-R1-DEEP-1000-CONTROLS.md'),
         'Reconciled inventory')
    need(sha(STAGE/'SPILL_PACE.json')=='07c59b2f47976049199844c7d3b4c9e913a693c94f5aa514fc6b07a92dad5226',
         'Unverified source')
    inv=read(p)
    need(inv['verified'] and inv['prior']==sha(STAGE/'HOLM.json') and inv['pace'] and
         inv['workstation']['a1']['cleared']==[True] and len(inv['workstation'])==7 and
         set(inv['spark'])=={'c1','urai'},'Unqualified parent')
    for k,v in inv['workstation'].items():
        need(sha(LOCAL/('deep-'+k)/'BLOCK_DONE.json')==v['terminal'],'Unreconciled terminal')
    return dict(base=ca.review(args),reviewed=sha(record),receipt=sha(p),source=sha(STAGE/'SPILL_PACE.json'),grid=TYPES)
def select(t,tc):
    duration=tc[t[:,:,2]]>>32
    need((duration[:,0]==duration[:,1]).all(),'Unmatched clocks')
    return dict(bullet=(duration[:,0]<=60),blitz=(duration[:,0]>=180)&(duration[:,0]<=300),
                strict=(t[:,:,5]==1).all(axis=1))
def fixture():
    t=np.zeros((6,2,8),int)
    t[:,:,2]=np.arange(6)[:,None]
    t[0,0,5]=1;t[-1,:,5]=1
    v=select(t,np.array([60,61,179,180,300,301],dtype='int64')<<32)
    return [np.flatnonzero(v[k]).tolist()for k in TYPES]==[[0],[3,4],[5]]
def cache(key):
    p=ca.GAME/'work'/(key+'.npy')
    need(sha(p)==read(ca.GAME/'STRUCTURE.json')['cache'][key],'Source digest')
    return np.load(p,mmap_mode='r',allow_pickle=False)
def prepare(t,n,stamp):
    _,g=np.unique(t[:,0,0],return_inverse=True)
    bins=t[:,0,6]
    if not all(len(set(g[bins==v]))>=11 for v in range(3)):return None
    ids=t[:,:,[1,2,3]]
    raw,back=np.unique(ids.ravel(),return_inverse=True)
    times=stamp[raw]
    p=np.zeros(len(raw),int)
    p[back]=np.repeat(g,6)
    need(np.array_equal(p[back],np.repeat(g,6)),'Cluster')
    return n,g,bins,np.exp(-t[:,0,4]/480000),p,back.reshape(ids.shape),np.lexsort((times,p)),None,times
def execute(d,rec):
    n,t,_,_=ca.read_frame()
    windows=select(t,cache('tc'))
    stamp=cache('stamp')
    spec=rec['parameters']['base']['bank']
    out={}
    for k,mask in windows.items():
        layout=prepare(t[mask],n,stamp)
        if layout is None:
            out[k]=dict(support=False,passed=False)
            continue
        a={}
        for i in range(200):
            a[i]=list(map(float,ca.panel(layout,'r2-'+k+'-'+str(i),spec)))
            if (i+1)%10==0:atomic(d/'STEP.json',dict(at=now(),grid=k,completed=i+1))
        decision=summarize(a,spec)
        p=d/'work'/(k+'.json')
        freeze(p,dict(statistics=list(a.values())))
        out[k]=dict(support=True,passed=decision['pass_gate'],decision=decision,ledger=sha(p))
    freeze(d/'STRUCTURE.json',dict(rows=out,universe=n))
    return dict(structure=sha(d/'STRUCTURE.json'),release=False,human_fold=False)
