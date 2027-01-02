"""Stage 15 Week 22, OS–OX. Blinded controls only.
DESIGN CHECK (2027-01-01)
Lessons read: LESSONS §§2–5, CONTROLS §6.
Gates, null/alternative/direction:
Under the null leakage inflates apparent detection in either direction.
Under the alternative missing support attenuates true effects towards zero.
Demand low false calls and high recovery separately before using a test.
Verdict bands per arm, exhaustive:
Withhold incomplete coverage, more than 10 calls per null or 18 combined,
or fewer than 185 mid-dose detections. Controls never grant release.
"""
import numpy as np
from scipy.special import expit, log_ndtr
from .week22_bank import need, rng

def folds(g,key):
    n=len(np.unique(g))
    need(n>=11 and np.array_equal(np.unique(g),np.arange(n)), 'Clusters')
    return rng('folds',key).permutation(n)[g]%5

def mean(g,x):
    n=np.bincount(g)
    a=np.zeros((len(n),)+x.shape[1:])
    np.add.at(a,g,x)
    return a/n.clip(min=1).reshape((-1,)+(1,)*(x.ndim-1))

def ztest(x):
    n=len(x)
    sd=x.std(0,ddof=1)
    return (x.mean(0)*np.sqrt(n)>1.96*sd)&(sd>1.e-12)&(n>=11)

def summary(x,key):
    need(len(x)>=11 and np.isfinite(x).all(),'Cluster summary')
    r=rng('bootstrap',key)
    boot=np.concatenate([x[r.integers(len(x),size=(25,len(x)))].mean(1) for _ in range(80)])
    return np.stack([x.mean(0),*np.quantile(boot,[.025,.975],axis=0)],axis=-1)

def logistics(x,y):
    # Simultaneous independent IRLS updates, one column per synthetic world.
    b=np.zeros((x.shape[1],y.shape[1]))
    ridge=np.eye(len(b))*.01
    ridge[0,0]=0.
    for _ in range(45):
        p=expit(x@b)
        mat=(x.T[None,:,:]*(p*(1-p)).T[:,None,:])@x+ridge
        grad=x.T@(y-p)-ridge@b
        delta=np.linalg.solve(mat,grad.T[:,:,None])[:,:,0].T
        b+=delta
        if np.max(abs(delta))<1.e-8:
            return b
    raise ValueError('Logit convergence')

def cv_logit(models,y,f):
    result=np.empty((len(y),y.shape[1],len(models)))
    for j,x in enumerate(models):
        for fold in range(5):
            te=f==fold
            b=logistics(x[~te],y[~te])
            a=x[te]@b
            result[te,:,j]=a*y[te]-np.logaddexp(0.,a)
    need(np.isfinite(result).all(),'Logit density')
    return result

def ols(x,y):
    # QR and rank check; reject a nuisance alias, never guess a coefficient.
    q,r=np.linalg.qr(x,mode='reduced')
    need(np.min(abs(np.diag(r)))>1.e-9, 'Aliased design')
    return np.linalg.solve(r,q.T@y)

def cv_gaussian(models,y,f):
    out=np.empty((len(y),y.shape[1],len(models)))
    for fold in range(5):
        te=f==fold
        for j,x in enumerate(models):
            b=ols(x[~te],y[~te])
            if j==0:
                var=((y[~te]-x[~te]@b)**2).mean(0)
                need(np.min(var)>1.e-12,'Common training variance')
            out[te,:,j]=-.5*((y[te]-x[te]@b)**2/var+np.log(2*np.pi*var))
    return out

def tobit(y,mu,ls,lower=0.,upper=1.):
    """Log likelihood, location and log-SD scores for the two point masses and the interior."""
    need(np.isfinite(y).all() and np.min(y)>=lower and np.max(y)<=upper,'Scale')
    z=(y-mu)*np.exp(-ls)
    lo=y==lower
    edge=lo|(y==upper)
    orient=np.where(lo,1.,-1.)
    lpdf=-.5*(z*z+np.log(2*np.pi))
    logtail=log_ndtr(orient*z)
    mills=np.exp(lpdf-logtail)
    smu=np.where(edge,-orient*mills,z)*np.exp(-ls)
    sls=np.where(edge,-orient*mills*z,z*z-1.)
    return np.where(edge,logtail,lpdf-ls),smu,sls

def fixture():
    g=np.repeat(np.arange(21),4)
    y=np.array([0.,.02,.45,.91,1.])
    u=np.array([.2,.1,.5,.6,.4])
    s=np.full(len(y),-1.)
    _,d,e=tobit(y,u,s)
    h=1.e-6
    need(np.max(abs((tobit(y,u+h,s)[0]-tobit(y,u-h,s)[0])/(2*h)-d))<1.e-7,'Location score')
    need(np.max(abs((tobit(y,u,s+h)[0]-tobit(y,u,s-h)[0])/(2*h)-e))<1.e-7,'Scale score')
    return bool(np.all(np.ptp(folds(g,'demo').reshape(-1,4),axis=1)==0))
