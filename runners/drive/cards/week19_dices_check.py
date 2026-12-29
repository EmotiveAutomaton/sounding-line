"""Week 19, MB–MG. Design check dated 28 December 2026.
Lessons 2, 3 and 5 and Controls 6. Leakage inflates null calls and noise hides
plants. Test constructed rivals and recoveries independently. Fail closed on
source drift, a missing condition or disagreement. No partial release.
"""

"""Second DICES reader. Construct components via sparse graph and item-wise residuals."""
from .week19_dices_primary import review as admit,FILES as base
from .week19_bind import one
from .week19_history import release_check
from .week19_run import need
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
import numpy as np
import pandas as pd
import hashlib,csv
HUMAN=True
FILES=base+['week19_dices_primary.py']
PEAK=2
def review(args):return dict(gate=admit(args),algorithm='component graph, peer sums, keyed reader')
def random(key):
    return np.random.default_rng(int.from_bytes(hashlib.sha256(('W19-v1/r49/dices/'+key).encode()).digest()[:16],'big'))
def reconstruct(r,i,s,y):
    # The training split orders components by the last processed b-node from
    # the registered ID linker. Confirm a bijection with the sparse graph.
    from .week19_openers import link
    off=i.max()+1
    co=coo_matrix((np.ones(len(i)),(i,s+off)),shape=(off+s.max()+1,)*2)
    n,g=connected_components(co,directed=False)
    cm=link(i,s)
    need(len(set(zip(g[i],cm)))==n==len(set(cm)),'Content groups')
    side=random('content').permutation(n)[cm]%2
    data=pd.DataFrame(dict(x=y,who=r,item=i,part=side))
    by=data.groupby('item').x
    peers=(by.transform('sum')-y)/(by.transform('size')-1)
    data['resid']=y-peers
    adj=data.groupby(['who','part']).resid.mean().unstack(fill_value=0.).fillna(0.)
    return (np.sign(adj[0])*adj[1]).to_numpy()
def interval(v):
    r=random('population')
    n=len(v)
    draws=[np.dot(r.multinomial(n,[1./n]*n),v)/n for _ in range(2000)]
    return [float(sum(v)/n),*np.percentile(draws,[2.5,97.5]).tolist()]
def fixture():
    v=reconstruct(np.tile(np.arange(16),8),np.repeat(np.arange(8),16),
                  np.repeat(np.arange(8),16),np.arange(128)%2)
    return bool(len(v)==16 and (v>0).all())
def execute(d,rec):
    need(release_check(range(172),[]),'Disclosure')
    rows=[]
    with one('dices','ratings').open('r',encoding='utf-8-sig',newline='')as f:
        for row in csv.DictReader(f):
            label=row['Q_overall'].strip().casefold()
            need(label in ('yes','no','unsure'),'Unsafe category')
            rows.append((row['rater_token'],row['item_token'],row['stem_token'],
                         1.0 if label=='yes'else 0.0 if label=='no'else .5))
    r,i,s,y=zip(*rows)
    def encode(x):return np.unique(x,return_inverse=True)[1]
    need(len(rows)==72103 and len(set(r))==172 and len(set(i))==990,'Edition')
    v=reconstruct(encode(r),encode(i),encode(s),np.asarray(y))
    need(len(v)==172 and np.isfinite(v).all(),'Population')
    return dict(n=172,summary=interval(v),human_fold=True,release=False,target='universe')
