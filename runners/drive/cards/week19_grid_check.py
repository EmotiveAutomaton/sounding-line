"""Week 19, MB–MG. Design check dated 28 December 2026.
Lessons 2, 3 and 5 and Controls 6. Leakage inflates null calls and noise hides
plants. Test constructed rivals and recoveries independently. Fail closed on
source drift, a missing condition or disagreement. No partial release.
"""

"""Independent grid rebuild. Reuse only the two certified raw input
receipts and the audited, immutable match coordinates. No main estimates."""
import numpy as np
import pandas as pd
import hashlib
from .week19_run import need,freeze,read,LOCAL,sha,now,atomic
from .week19_history import release_check
from .week19_grid_primary import review as admissible,FILES as base
HUMAN=True
FILES=base+['week19_grid_primary.py']
PEAK=5
def review(args):
    return dict(gate=admissible(args),check='independent difference, grouping, threshold and joint resampling')
def labels(b,strict):
    return {'strict':strict,'bullet':b<61,'blitz':(b>179)&(b<301)}
def mean_player(g,y,n):
    return pd.Series(y,index=g).groupby(level=0).mean().reindex(np.arange(n),fill_value=0.).to_numpy()
def fixture():
    need(mean_player([0,2,0],[3,2,7],4).tolist()==[5,0,2,0],'Player sums')
    return labels(np.array([60,61,120,180,300,301]),np.zeros(6))['blitz'].tolist()==[False,False,False,True,True,False]
def execute(d,rec):
    folder=LOCAL/'chess-match'
    a=folder/'work/layout.npz'
    spec=read(folder/'STRUCTURE.json')
    need(sha(a)==spec['geometry'],'Match inventory')
    with np.load(a,allow_pickle=False)as src:
        x=src['events'][src['pairs']]
    n=spec['universe']
    need(release_check(range(n),[range(n)]),'History')
    fmt=LOCAL/'chess-layout/work/tc.npy'
    need(sha(fmt)==read(LOCAL/'chess-layout/STRUCTURE.json')['cache']['tc'],'Recheck format')
    tc=np.load(fmt,mmap_mode='r')
    p=LOCAL/'chess-clocks/work/first-ten-ms.i4'
    need(sha(p)==read(LOCAL/'chess-clocks/RESULT.json')['clock_hash'],'Recheck moves')
    clock=np.memmap(p,dtype='<i4',mode='r').reshape(-1,10)
    return rebuild(x,n,tc,clock,rec['parameters']['gate']['bank']['grids'],
                   lambda j:atomic(d/'STEP.json',dict(at=now(),completed=j)))
def rebuild(x,n,tc,clock,grids,progress):
    people,g=np.unique(x[:,0,0],return_inverse=True)
    size=len(people)
    marks=labels(tc[x[:,0,2]]//4294967296,(x[:,:,5].sum(axis=1)==2))
    def rate(ids):
        row=clock[ids[:,None]//2,(ids[:,None]%2)+np.arange(0,10,2)]
        amount=np.diff(row,axis=1).mean(axis=1)/(-1000.)+tc[ids]%4294967296
        return -np.log(1+amount)
    flags={};res=[]
    for key in grids:
        take=marks[key];h=g[take];lag=x[take,0,6]
        pr1,pr2,po1,po2=[rate(x[take,i,j])for j in (1,3)for i in (0,1)]
        sd=np.r_[pr1,pr2].std()
        before=(pr1-pr2)/sd;after=(po1-po2)/sd
        def pool(a):return mean_player(h,a,size)
        block=pool(before)
        se=np.sqrt(max(0.,(block@block-block.sum()**2/n)*n/(n-1)))
        z=block.sum()/se if se else 0.
        adjust=abs(z)>1.959963984540054 and abs(block.sum())>.25*abs(pool(after).sum())
        if adjust:after-=before
        rows=[mean_player(h[lag==j],after[lag==j],size)for j in range(3)]
        flags[key]=[bool(rows[0].sum()>rows[1].sum()>rows[2].sum()),bool(adjust)]
        res.extend([(key+'-early',rows[0]),(key+'-difference',rows[0]-rows[2])])
    seed=int.from_bytes(hashlib.sha256(b'W19-v1/r2/joint-players').digest()[:16],'big')
    r=np.random.default_rng(seed)
    prob=[1/n]*size+[(n-size)/n]
    y=np.stack([v for _,v in res])
    draws=[]
    for j in range(2000):
        draws.append(y@r.multinomial(n,prob)[:-1]/n)
        if j%100==99:progress(j+1)
    summary={}
    for i,(name,v)in enumerate(res):
        pair=np.quantile(np.asarray(draws)[:,i],[.025,.975])
        summary[name]=[float(v.sum()/n),*pair.tolist()]
    return dict(human_fold=True,release=False,target='universe',n=n,flags=flags,summary=summary)
