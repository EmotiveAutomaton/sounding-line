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


def require(ok,why):
    if not ok:raise ValueError(why)


def stream(*keys):
    return np.random.default_rng(int.from_bytes(hashlib.sha256(str(keys).encode()).digest()[:16],'little'))


def code(v):
    return np.unique(v,return_inverse=True)[1].reshape(-1)


def ingredients(a,b,c,k,mode):
    require(mode in ('slope','midpoint') and not (k=='multipico' and mode=='midpoint'),'Measurement')
    n=int(a.max())+1
    side=stream('W20',k,'component').permutation(c.max()+1)[c]%2
    ind=a+n*side
    freq=np.bincount(ind,minlength=2*n)
    require(freq.min()>1 and np.bincount(b).min()>1,'Incomplete support')
    cells=code(a*(c.max()+1)+c)
    den=np.bincount(c)[c]
    counts=np.bincount(b)[b]
    noise=stream('W20',k,'matched signs').choice([-1.,1.],size=(499,n))
    def center(v):
        return v-np.bincount(c,v)[c]/den
    def half(v):
        return np.bincount(ind,v)/freq
    def classify(y):
        if mode=='midpoint':
            v=center((y==.5).astype(float))
        else:
            other=(np.bincount(b,y)[b]-y)/(counts-1)
            q=other-half(other)[ind]
            norm=half(q*q)
            if norm.min()<=1.e-12:return -1
            v=center(y)*q/norm[ind]
        h=half(v)
        # Averages give equal mass to each rater and each half.
        residual=v*h[a+n*(1-side)]/(2*n*freq[ind])
        target=residual.sum()
        z=h[:n]*h[n:]
        require(np.isclose(target,z.mean(),rtol=1e-9,atol=1e-11),'Score decomposition')
        residual-=residual.mean()
        def term(ix):
            sums=np.bincount(ix,residual)
            m=len(sums)
            return sums@sums*m/(m-1)
        variance=term(a)+term(c)-term(cells)
        if not np.isfinite(variance) or variance<=0:return -1
        p=(1+int((abs(noise@z)>=abs(z.sum())).sum()))/500
        return int(target>1.96*np.sqrt(variance) and p<=.05)
    return classify


def simulate(a,b,c,k,mode):
    test=ingredients(a,b,c,k,mode)
    def panel(i):
        r=stream('W20',k,i)
        error=r.normal(size=len(a))
        item=r.normal(size=b.max()+1)[b]
        base=error+.65*item
        other=base+.8*r.normal(size=c.max()+1)[c]
        effect=r.normal(size=a.max()+1)[a]
        def trial(y,span=.3):
            ans=(y>0).astype(float)
            if k=='dices':ans=np.where(abs(y)<span,.5,ans)
            return test(ans)
        out=[trial(base),trial(other)]
        for dose in (.15,.25,.40):
            if mode=='slope':out.append(trial(other+dose*item*effect))
            else:out.append(trial(other,.3*np.exp(dose*effect)))
        return out
    return panel


def summarize(rows):
    require(len(rows)==200 and all(len(r)==5 and all(type(x) is int and x in (-1,0,1)
            for x in r) for r in rows),'Incomplete panels')
    data=np.array(rows)
    a,b,c,d,e=counts=(data==1).sum(axis=0).tolist()
    invalid=(data<0).sum(axis=0).tolist()
    good=not any(invalid) and a<=10 and b<=10 and a+b<=18 and c<=d<=e and d>=170
    return dict(counts=counts,invalid=invalid,eligible=good)


def fixture():
    a=np.repeat(np.arange(32),40);b=np.tile(np.arange(40),32)
    need0=ingredients(a,b,b,'fixture','slope')
    require(need0(np.ones(len(a)))==-1,'Singular consensus')
    rows=[[int(i<x)for x in (10,8,80,170,195)]for i in range(200)]
    require(summarize(rows)['eligible'],'Boundary')
    rows[-1][0]=-1
    require(not summarize(rows)['eligible'],'Degenerate control')
    return True


def supplemental(a,b,c,k,modes,report):
    results={}
    for mode in modes:
        model=simulate(a,b,c,k,mode)
        rows=[]
        for i in range(200):
            rows.append(model(i))
            if (i+1)%10==0:report(dict(measure=mode,completed=i+1))
        results[mode]=dict(proof=rows,**summarize(rows))
    return dict(source=k,scope='secondary calibration',release=False,human_fold=False,
                panels=200,measures=results)
