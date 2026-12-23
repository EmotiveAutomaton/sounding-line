"""Daily satisfaction and frustration
DESIGN CHECK (2026-12-23)
Lessons read: LESSONS sections 2 through 5 and CONTROLS section 1.
Gates, null/alternative/direction: a broken join under the null can cause a false positive.
Reversed key order under the alternative risks a false negative.
The failure direction for a lower bound that is too high is false retention.
Check source pins, timing, labels and invented positive cases.
Verdict bands per arm, exhaustive: reject bad keys, withhold thin or
undocumented contrasts, otherwise report descriptions with no decision.
"""
import numpy as np
import pandas as pd

from . import week16_r46 as core
from .week15 import require

UNIT='PERSON-0075'
LIMIT='Consecutive self-reports among frequent respondents cannot distinguish a causal effect from correlated measurement error, omitted experiences or short-panel bias.'


def inputs(u):
    require(u=='W16-'+UNIT,'Wrong operator')
    return core.inputs(u)


DOMAINS=('autonomy','competence','relatedness')
METRICS=('same-day correlation','satisfied to next frustrated','frustrated to next satisfied',
         'satisfied persistence','frustrated persistence','satisfied to frustrated · error rival',
         'frustrated to satisfied · error rival','absolute co-fluctuation excess over matched Gaussian')
LABELS=tuple('needs_'+k+' · '+s for k in DOMAINS for s in METRICS)
COLS=['needs_'+k+'_'+suffix for k in DOMAINS for suffix in ['satisfied','frustrated']]


def adjacent(days,ok):
    return np.flatnonzero((np.diff(days)==1)&ok[:-1]&ok[1:])


def slopes(m):
    a=m[...,0,0]
    b=m[...,1,1]
    c=m[...,0,1]
    den=a*b-c*c
    require(np.all(a>0) and np.all(b>0) and np.all(den>1e-9),'Singular predictor covariance')
    sat=(b[...,None]*m[...,0,2:]-c[...,None]*m[...,1,2:])/den[...,None]
    fru=(a[...,None]*m[...,1,2:]-c[...,None]*m[...,0,2:])/den[...,None]
    return np.stack([c/np.sqrt(a*b),sat[...,1],fru[...,0],sat[...,0],fru[...,1]],axis=-1)


def calc(x):
    cov=x[...,:16].reshape(*x.shape[:-1],4,4)
    v=cov.copy()
    sd=np.sqrt(.1*np.diagonal(cov,axis1=-2,axis2=-1))
    # Errors for a given item at overlapping dates share one variance.
    sig=(sd[...,:2]+sd[...,2:])/2
    error=sig[...,None,:]*sig[...,:,None]*np.array([[1.,-.10],[-.10,1.]])
    for a in [0,2]:
        v[...,a:a+2,a:a+2]-=error
    v[...,:2,2:]+=error*x[...,16,None,None]
    v[...,2:,:2]=v[...,:2,2:].swapaxes(-1,-2)
    return np.concatenate([slopes(cov),slopes(v)[...,1:3],x[...,17:18]],axis=-1)


def smooth(z,g):
    # Gaussian residuals conditional on their sample mean and covariance.
    n=len(z)
    q=g.normal(size=(200,n,4))
    q-=q.mean(axis=1,keepdims=True)
    r=np.linalg.qr(z,mode='r')
    s=np.linalg.qr(q)[0]@r
    require(np.allclose(s.swapaxes(1,2)@s,z.T@z,atol=1e-8) and
            np.max(np.abs(s.mean(axis=1)))<1.e-8,'Moment control')
    return np.mean(np.abs(z[:,0]*z[:,1]))-np.mean(np.abs(s[:,:,0]*s[:,:,1]))


def fixture(u):
    require(adjacent(np.array([1,2,4,5,6]),np.array([1,1,1,0,1],bool)).tolist()==[0],'Bridged gap')
    g=core.rng(UNIT)
    x=g.normal(size=(14,2))
    z=np.column_stack((x,x@np.array([[.5,-.3],[-.1,.7]])))
    require(np.allclose(slopes(np.cov(z.T))[1:],[-.3,-.1,.5,.7]),'Direction')
    smooth(z-z.mean(0),g)
    return dict(matched=200,gaps=True,opposite=True)


def diary(data,k):
    p,=[p for p in data['openesm-0075'] if p.suffix=='.tsv']
    a=pd.read_csv(p,sep='\t',usecols=['id','day','bpnsfs_failed_att_check',*COLS])
    require(len(a)==16346 and a.id.nunique()==1284 and not a.duplicated(['id','day']).any()
            and a.groupby('id').day.diff().dropna().gt(0).all()
            and set(a.bpnsfs_failed_att_check)=={False}
            and (a[COLS].isna()|a[COLS].isin(range(1,8))).all().all(),'Diary structure')
    g=core.rng(k)
    rows=[]
    count=0
    for _,part in a.groupby('id'):
        v=part[COLS].to_numpy(float)
        t=adjacent(part.day.to_numpy(),np.isfinite(v).all(1))
        n=len(t)
        if n<6:
            continue
        j=2*DOMAINS.index(k)
        z=np.column_stack((v[t,j:j+2],v[t+1,j:j+2]))
        z-=z.mean(0)
        overlap=np.sum(np.diff(t)==1)/(n*(n-1))
        rows.append(np.r_[(z.T@z/(n-1)).ravel(),overlap,smooth(z,g)])
        count+=n
    x=np.array(rows)
    n=len(x)
    require(n>=11,'Diary support')
    m=x.mean(0)
    estim=calc(m)
    cov=m[:16].reshape(4,4)
    b=np.linalg.solve(cov[:2,:2],cov[:2,2:])
    require(np.allclose(estim[1:5],[b[0,1],b[1,0],b[0,0],b[1,1]]),'Cross-lag parity')
    samples=core.rng(UNIT).multinomial(n,np.full(n,1/n),size=2000)
    draws=calc(samples@x/n)
    return [core.entry('needs_'+k+' · '+l,v,d,n,count) for l,v,d in zip(METRICS,estim,draws.T,strict=True)]


def assemble(u,d,token,replay=False):
    return core.run(u,d,token,replay,{k:lambda x,k=k:diary(x,k) for k in DOMAINS},LABELS,LIMIT)
