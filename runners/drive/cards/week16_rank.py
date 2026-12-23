"""Rank and basin controls. Each score is evaluated on held sequences.
DESIGN CHECK (2026-12-22)
Lessons read: LESSONS sections 3 to 5 and CONTROLS section 1.
Gates, null/alternative/direction: covariance is informative under the null
as well as under the alternative. Mistaking rank for discreteness biases
the basin decision in the positive direction. Use a separate held density
comparison for the energy model. Hold out complete sequences throughout.
Verdict bands per arm, exhaustive: exclude overcalling methods, disclose
every rank error on planted data and leave indeterminate ranks unresolved.
"""
import numpy as np
from scipy.spatial.distance import cdist
from scipy.special import softmax,logsumexp
from scipy.linalg import eigh

GRID=(2,3,4,6,8,10,12,16,20,24)
METHODS=('nested regression','canonical views','energy minima','temporal factors','rater barycenters')


def step(x,k):
    # One step with causal zero padding, never carrying a previous sequence.
    out=np.roll(x,k,axis=0)
    out[::16]=0
    return out


def backward(x):
    out=np.roll(x,-1,axis=0)
    out[15::16]=0
    return out


def nmf(x,held,k,r):
    a,b=(r.uniform(.1,1,(k,x.shape[1])) for _ in range(2))
    for index,data in enumerate((x,held)):
        h=r.uniform(.1,1,(len(data),k))
        for it in range(28):
            y=h@a+step(h,1)@b
            h*=(data@a.T+backward(data)@b.T)/(y@a.T+backward(y)@b.T+.08)
            if not index:
                shifted=step(h,1)
                fit=h@a+shifted@b
                a*=(h.T@data)/(h.T@fit+1.e-8)
                b*=(shifted.T@data)/(shifted.T@fit+1.e-8)
                # Penalize redundant activations at adjacent lags.
                h/=1+.015*(shifted+backward(h))
        if not index:
            activation=h
    return activation,h


def linear(z,y,v,held):
    coeff=np.linalg.solve(z.T@z+np.eye(z.shape[1]),z.T@y)
    return np.mean((held-v@coeff)**2,axis=1)


def whitening(x):
    ev,q=eigh(x.T@x/len(x))
    return (q/np.sqrt(np.maximum(ev,.001)))@q.T


def basins(a,test,k,r):
    # K movable basins and a fixed rest center. Component-specific radial temperatures.
    centers=np.vstack([np.zeros(a.shape[1]),a[r.choice(len(a),k,replace=False)]])
    for _ in range(12):
        label=np.argmin(cdist(a,centers,'sqeuclidean'),axis=1)
        for j in range(1,k+1):
            if np.any(label==j):
                centers[j]=a[label==j].mean(axis=0)
    pop=np.bincount(label,minlength=k+1)
    err=np.sum((a-centers[label])**2,axis=1)
    temp=(np.bincount(label,weights=err,minlength=k+1)+2*a.shape[1])/(pop+2)/a.shape[1]
    prior=(pop+1)/(len(a)+k+1)
    energy=.5*cdist(test,centers,'sqeuclidean')/temp+.5*a.shape[1]*np.log(2*np.pi*temp)-np.log(prior)
    return -logsumexp(-energy,axis=1)


def rank(x,y,g,r):
    # Train 32 and hold 16 entire sequences of 16 steps.
    a,b=x[:512],x[512:]
    left,right=y[:512],y[512:]
    coarse,other=g[:512],g[512:]
    mean=a.mean(0)
    a=a-mean
    b=b-mean
    base=coarse@np.linalg.lstsq(coarse,left,rcond=None)[0]
    target=left-base
    mapping=np.linalg.lstsq(a,target,rcond=None)[0]
    _,_,axes=np.linalg.svd(a@mapping,full_matrices=False)
    wx=whitening(a)
    wy=whitening(left-left.mean(0))
    ux,_,_=np.linalg.svd(wx@a.T@(left-left.mean(0))@wy)
    cov=np.cov(a.T)+np.eye(a.shape[1])*.001
    gaussian=.5*(np.sum((b@np.linalg.inv(cov))*b,axis=1)+
                 np.linalg.slogdet(cov)[1]+a.shape[1]*np.log(2*np.pi))
    # Vote counts live on an ordered synthetic intensity scale.
    votes=r.multinomial(8,softmax(y,axis=1))
    votes=(votes+.5)/(8+.5*y.shape[1])
    val=[[] for _ in METHODS]
    for k in GRID:
        z=mapping@axes[:k].T
        val[0].append(linear(np.c_[coarse,a@z],left,np.c_[other,b@z],right))
        z=wx@ux[:,:k]
        val[1].append(linear(a@z,left,b@z,right))
        val[2].append(basins(a,b,k,r))
        h,hh=nmf(np.maximum(0,a),np.maximum(0,b),k,r)
        val[3].append(linear(h,left,hh,right))
        # A discrete W1 barycenter has the median CDF at each cut.
        _,_,p=np.linalg.svd(a,full_matrices=False)
        train=a@p[:k].T
        test=b@p[:k].T
        neighbors=np.argpartition(cdist(test,train),15,axis=1)[:,:16]
        med=np.median(np.cumsum(votes[:512][neighbors],axis=2),axis=1)
        val[4].append(np.mean(abs(med-np.cumsum(votes[512:],axis=1)),axis=1))
    res={}
    for name,loss in zip(METHODS,val):
        block=np.array(loss).reshape(len(GRID),16,16).mean(axis=2)
        avg=block.mean(axis=1)
        win=int(avg.argmin())
        bound=avg[win]+block[win].std(ddof=1)/4
        pick=int(np.flatnonzero(avg<=bound)[0])
        discrete=False
        if name=='energy minima':
            gain=(gaussian-loss[pick]).reshape(16,16).mean(axis=1)
            discrete=gain.mean()>=.005 and gain.mean()>1.96*gain.std(ddof=1)/4
        res[name]=(GRID[pick],bool(discrete))
    return res
