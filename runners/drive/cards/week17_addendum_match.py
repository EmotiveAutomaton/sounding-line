"""Pairing and instruments for the LD and LE constructed calibration.
DESIGN CHECK (2026-12-23)
Lessons read: LESSONS sections 2 to 5 and CONTROLS sections 1 and 6.
Gates, null/alternative/direction: under both the null and the alternative,
require valid clocks, keys, sources and independent groups. Leakage biases gain in the positive
direction, while broken links can cause a false negative. Refuse both before interpretation.
Verdict bands per arm, exhaustive: refuse an invalid execution, hold an
unqualified or unsafe contrast, otherwise release only the declared scope.
"""
import numpy as np
from scipy.spatial import cKDTree
from .week15 import require


def differ(keys,side):
    """Pair without replacement by exact stratum, breaking ties by source order."""
    order=np.lexsort((np.arange(len(side)),side,keys))
    s=keys[order]
    first=np.r_[0,1+np.flatnonzero(np.diff(s))]
    n=np.diff(np.r_[first,len(s)])
    low=np.add.reduceat((side[order]==0).astype(int),first)
    pair=np.minimum(low,n-low)
    nodes=np.repeat(np.arange(len(first)),pair)
    step=np.arange(len(nodes))-np.repeat(pair.cumsum()-pair,pair)
    right=first[nodes]+step
    return order[right+low[nodes]],order[right]


def caliper(elig,origin,features,arm,width=.1):
    """Greedy nearest maximum distance, tie by source order. No match to self."""
    x=np.flatnonzero(elig & (arm==1))
    y=np.flatnonzero(elig & (arm==2))
    if not len(y) or not len(x):
        return np.empty((2,0),int)
    links=cKDTree(features[y]).query_ball_point(features[x],width,p=np.inf)
    used=set()
    pairs=[]
    for i,options in zip(x,links):
        candidates=[j for j in y[options] if j not in used and origin[j]!=origin[i]]
        if candidates:
            j=min(candidates,key=lambda j:(np.abs(features[i]-features[j]).max(),j))
            used.add(j)
            pairs.append((j,i))
    return np.asarray(pairs,int).reshape(-1,2).T


def arms(da,db):
    return np.select([(da>=.75)&(abs(db)<.25),(db>=.75)&(abs(da)<.25),
                      (abs(da)<.25)&(abs(db)<.25)],[1,2,3],default=0)


def basis(x):
    """Natural cubic spline with linear tails at the outer knots."""
    def d(k):
        return (np.maximum(x-k,0)**3-np.maximum(x-2,0)**3)/(2-k)
    return np.column_stack([x,d(-2)-d(1),d(-1)-d(1),d(0)-d(1)])


def estimate(r,y,group,one,two,cov,replicate):
    # IV-adjusted paired difference. Hold fitted slopes fixed across whole-person draws.
    ix=np.r_[one,two]
    x=np.column_stack([np.ones(len(one)),cov[one]-cov[two]])
    z=np.column_stack([np.ones(len(one)),replicate[one]-replicate[two]])
    delta=y[one]-y[two]
    score=z.T@x
    coef=np.linalg.pinv(score,rcond=1e-7)@(z.T@delta)
    part=delta-(x[:,1:]@coef[1:])
    _,g=np.unique(group[ix],return_inverse=True)
    n=g.max()+1
    require(n>=11,'Cluster support')
    weights=np.zeros((n,part.shape[1]))
    # Recompute the two arm means using cluster totals, retaining both arms of repeat people.
    fitted=y[ix]-cov[ix]@coef[1:]
    m=len(one)
    left=np.bincount(g[:m],minlength=n)
    right=np.bincount(g[m:],minlength=n)
    np.add.at(weights,g[:m],fitted[:m])
    other=np.zeros_like(weights)
    np.add.at(other,g[m:],fitted[m:])
    samples=[]
    for _ in range(20):
        draws=r.integers(n,size=(100,n))
        a=left[draws].sum(1)
        b=right[draws].sum(1)
        require(min(a.min(),b.min())>0,'Missing arm in bootstrap')
        samples.append(weights[draws].sum(1)/a[:,None]-other[draws].sum(1)/b[:,None])
    return part.mean(0),np.vstack(samples)


def combine(pairs):
    effects=np.stack([p[0] for p in pairs])
    sims=np.stack([p[1] for p in pairs])
    prec=1/np.maximum(sims.var(1),1e-12)
    return ((effects*prec).sum(0)/prec.sum(0),(sims*prec[:,None,:]).sum(0)/prec.sum(0))


def fixture():
    i,j=differ(np.array([3,4,4,3,3]),np.array([1,1,0,0,0]))
    require(list(i)==[0,1] and list(j)==[3,2],'Exact pairing')
    h=np.array([.75,.24,.25,0,.1])
    k=np.array([0,.75,0,.15,-.1])
    u=arms(h,k)
    require(list(u)==[1,2,0,3,3],'Arm boundaries')
    e=np.arange(5)
    i,j=caliper(e>=0,e,np.array([[0],[.099],[0],[0],[0]]),u)
    require(list(i)==[1] and list(j)==[0],'Caliper sign')
    require(not caliper(e>=0,e,e[:,None],u).size,'Dropped out of radius')
    return dict(strata=True,caliper=True,arm_edges=True)
