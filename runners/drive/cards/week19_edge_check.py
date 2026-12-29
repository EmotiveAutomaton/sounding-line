"""Week 19, MB–MG. Design check dated 28 December 2026.
Lessons 2, 3 and 5 and Controls 6. Leakage inflates null calls and noise hides
plants. Test constructed rivals and recoveries independently. Fail closed on
source drift, a missing condition or disagreement. No partial release.
"""

"""Independent reader of the inspected opening clocks and exposure masks."""
from .week19_edge_primary import review as admissible,FILES as base
from .week19_run import read,need,sha,LOCAL,atomic,now
from .week19_history import release_check
import pandas as pd
import numpy as np
import hashlib
HUMAN=True
FILES=base+['week19_edge_primary.py']
PEAK=5
def review(args):return dict(input=admissible(args),mode='independent')
def averages(player,a,count):
    v=pd.Series(a,index=player).groupby(level=0).mean()
    return v.reindex(range(count),fill_value=0.).to_numpy()
def fixture():return averages([1,1,2],[4,6,2],3).tolist()==[0.,5.,2.]
def measure(n,x,clock,tc,tick):
    def rate(r):
        moves=clock[r[:,None]//2,2*np.arange(5)+r[:,None]%2]
        val=-np.diff(moves.astype(float),axis=1).mean(axis=1)/1000.+tc[r]%4294967296
        need((val>=0).all(),'Clock sign')
        return -np.log(1.+val)
    who,g=np.unique(x[:,0,0],return_inverse=True)
    k=len(who)
    left,right,after,other=[rate(x[:,i,j])for j in (1,3)for i in (0,1)]
    sd=np.r_[left,right].std()
    a=(left-right)/sd;c=(after-other)/sd
    first=averages(g,a,k)
    se=np.sqrt(max(0.,(np.sum(first**2)*n-first.sum()**2)/(n-1)))
    adj=bool(se>0 and abs(first.sum()/se)>1.959963984540054 and abs(first.sum())>.25*abs(averages(g,c,k).sum()))
    if adj:c-=a
    fast=x[:,0,6]==0
    second=fast&(x[:,:,5].sum(axis=1)==2)
    full=averages(g[fast],c[fast],k)
    tight=averages(g[second],c[second],k)
    r=np.random.default_rng(int.from_bytes(hashlib.sha256(b'W19-v1/edge/players').digest()[:16],'big'))
    weights=[1/n]*k+[(n-k)/n]
    draws=[]
    for i in range(2000):
        v=r.multinomial(n,weights)[:-1]
        draws.append((v@tight-v@full)/n)
        if i%100==99:tick(i+1)
    return dict(summary=[float((sum(tight)-sum(full))/n),*np.percentile(draws,[2.5,97.5]).tolist()],n=n,adjusted=adj)
def execute(d,rec):
    src=LOCAL/'chess-match';f=src/'work/layout.npz'
    h=read(src/'STRUCTURE.json')
    need(sha(f)==h['geometry'] and release_check(range(h['universe']),[range(h['universe'])]),'Geometry')
    with np.load(f,allow_pickle=False) as z:
        x=z['events'][z['pairs']]
    p=LOCAL/'chess-clocks/work/first-ten-ms.i4'
    q=LOCAL/'chess-layout/work/tc.npy'
    need(sha(p)==read(LOCAL/'chess-clocks/RESULT.json')['clock_hash'] and
         sha(q)==read(LOCAL/'chess-layout/STRUCTURE.json')['cache']['tc'],'Clock receipt')
    raw=np.memmap(p,dtype='<i4',mode='r').reshape(-1,10)
    data=measure(h['universe'],x,raw,np.load(q,mmap_mode='r'),lambda i:atomic(d/'STEP.json',dict(at=now(),completed=i)))
    return dict(**data,human_fold=True,release=False,target='universe')
