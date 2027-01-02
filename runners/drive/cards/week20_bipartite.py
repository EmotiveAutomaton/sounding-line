"""Stage 15 Week 20, amendments MX through NC.
DESIGN CHECK (2026-12-29)
Lessons read: LESSONS §§2, 3, 4 and 5, CONTROLS §6.
Under the null, leakage inflates calls. Under a planted alternative missing
support and reversed keys suppress recovery. Refuse mismatched provenance,
unsafe atoms and unverified clocks. Hold a failed arm, keep its siblings.
A qualified control only admits its own next step, never a release.
"""
import hashlib
from pathlib import Path
import numpy as np
import pandas as pd

def require(v,label):
    if not v:raise ValueError(label)
def group(x):
    return np.unique(x,return_inverse=True)[1].reshape(-1)
def stream(*keys):
    return np.random.default_rng(int.from_bytes(hashlib.sha256(str(keys).encode()).digest()[:16],'little'))
def connect(a,b):
    off=int(a.max()+1)
    roots=np.arange(off+int(b.max()+1))
    def root(i):
        while i!=roots[i]:
            roots[i]=roots[roots[i]]
            i=roots[i]
        return i
    for i,j in np.unique(np.c_[a,b+off],axis=0):roots[root(j)]=root(i)
    return group(np.asarray([root(i)for i in range(off)])[a])
def frame(p,k):
    names=('rater_token item_token stem_token' if k=='dices'else 'annotator_token pair_token conversation_token').split()
    t=pd.read_csv(p,usecols=names,dtype=str,keep_default_na=False)
    require(not t.duplicated(names[:2]).any()and(t!='').all().all(),'Invalid keys')
    a,b,c=[group(t[x].to_numpy(dtype=str))for x in names]
    c=connect(b,c)
    require((a.max()+1,b.max()+1,c.max()+1,len(t))==
            ((172,990,986,72103)if k=='dices'else (506,18778,16447,94342)),'Graph mismatch')
    return a,b,c
def components(a,b,c,k):
    n=int(a.max()+1)
    side=stream('W20',k,'component').permutation(c.max()+1)[c]%2
    require(np.bincount(b).min()>1 and np.bincount(a*2+side,minlength=n*2).min()>0,'Half support')
    ind=a+n*side
    pairs=group(a*(1+c.max())+c)
    count=np.bincount(b)[b]
    freq=np.bincount(c)[c]
    rsize=np.bincount(ind)
    def center(v):
        return v-np.bincount(c,v)[c]/freq
    def criteria(y):
        other=(np.bincount(b,y)[b]-y)/(count-1)
        y0=center(y)
        unsure=center((y==.5).astype(float))
        # Slope uses out-of-rater item consensus. Center both nuisance
        # and outcome within the connected cluster before projection.
        other-=other.mean()
        return np.column_stack([y0,unsure,center(y0*other)])
    def variance(v):
        resid=v-v.mean()
        def term(g):
            m=int(g.max())+1
            q=np.bincount(g,resid)
            return q@q*m/(m-1)
        return (term(a)+term(c)-term(pairs))/len(v)**2
    def test(y,mode=0,draws=499):
        x=criteria(y)[:,mode]
        h=(np.bincount(ind,x)/rsize).reshape(2,n)
        # Train each direction on the other half. Weight all raters
        # equally and use the same component assignment both ways.
        vals=x*h[1-side,a]*len(x)/(2*n*rsize[ind])
        var=variance(vals)
        if not var>0:return False
        stat=vals.mean()
        # A random sign swap of the two aligned rater-half contrasts
        # under exchangeability, with the component split held intact.
        sign=stream('W20',k,'matched signs').choice([-1.,1.],size=(draws,n))
        z=h[0]*h[1]
        p=(1+np.count_nonzero(abs(sign@z)>=abs(z.sum())))/(draws+1)
        return bool(stat>1.96*np.sqrt(var) and p<=.05)
    return test,variance
def fixture():
    a=np.repeat(np.arange(32),20);b=np.tile(np.arange(20),32);c=b.copy()
    check,variance=components(a,b,c,'fixture')
    return bool(connect(np.array([0,0,1,2]),np.array([0,1,1,2])).tolist()==[0,0,0,1] and
        not check(np.zeros(len(a))) and not check((a%2).astype(float)) and check((a%2).astype(float)+.05*np.sin(a)) and variance(np.ones(len(a)))==0.)
def simulator(p,k):
    a,b,c=frame(p,k)
    call,_=components(a,b,c,k)
    def panel(i):
        r=stream('W20',k,i)
        noise=r.normal(size=len(a))
        item=r.normal(size=b.max()+1)[b]
        raw=noise+.65*item
        other=raw+.8*r.normal(size=c.max()+1)[c]
        effect=r.normal(size=a.max()+1)[a]
        def answer(v):
            return (v>0.).astype(float) if k=='multipico' else np.where(abs(v)<.3,.5,(v>0.).astype(float))
        return [call(answer(raw)),call(answer(other)),*[call(answer(other+x*effect))for x in (.15,.25,.4)]]
    return panel
