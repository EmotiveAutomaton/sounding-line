"""Train-only two-block nested regression and common held-training scale.
DESIGN CHECK (2026-12-23)
Lessons read: LESSONS sections 2 to 5 and CONTROLS sections 1 and 6.
Gates, null/alternative/direction: under both the null and the alternative,
require valid clocks, keys, sources and independent groups. Leakage biases gain in the positive
direction, while broken links can cause a false negative. Refuse both before interpretation.
Verdict bands per arm, exhaustive: refuse an invalid execution, hold an
unqualified or unsafe contrast, otherwise release only the declared scope.

"""
import numpy as np
from .week15 import require

# Prefer omission if the held losses tie.
PENALTIES=np.array([np.inf,1000.,250.,50.,10.,1.])


def pomp(x):
    x=np.asarray(x,float)
    require(np.all(np.isfinite(x)) and x.min()>=0 and x.max()<=100,'POMP outside 0 to 100')
    p=np.clip(x/100,.02,.98)
    return np.log(p)-np.log1p(-p)


def scale(x,t):
    m=x[t].mean(0)
    s=x[t].std(0)
    return (x-m)/np.where(s>1e-10,s,1.)


def ridgepath(x,y,t,h):
    """Rows held in h. First slice is the exact zero map."""
    g=x[t].T@x[t]
    r=x[t].T@y[t]
    coef=np.zeros((len(PENALTIES),x.shape[1],y.shape[1]))
    coef[1:]=np.linalg.solve(g+np.eye(len(g))*PENALTIES[1:,None,None],r[None])
    return x[h]@coef


def grid(x,v,y,t,h):
    """Joint grid, including exact nested and intercept-only candidates."""
    a,b=scale(x,t),scale(v,t)
    mean=y[t].mean(0)
    residual=y-mean
    g=np.column_stack((a,b))
    gram=g[t].T@g[t]
    rhs=g[t].T@residual[t]
    pred=np.empty((6,6,h.sum(),y.shape[1]))
    pred[:,0]=ridgepath(a,residual,t,h)
    pred[0,:]=ridgepath(b,residual,t,h)
    for i,p in enumerate(PENALTIES[1:],1):
        for j,q in enumerate(PENALTIES[1:],1):
            cost=np.r_[[p]*x.shape[1],[q]*v.shape[1]]
            pred[i,j]=g[h]@np.linalg.solve(gram+np.diag(cost),rhs)
    return mean+pred


def nested(y,fold,predict,student=None):
    y=np.asarray(y,float).reshape(len(y),-1)
    ids=np.unique(fold)
    require(len(ids)>=3 and np.isfinite(y).all(),'Invalid prediction population')
    base,full,shared=(np.zeros_like(y) for _ in range(3))
    chosen=[]
    for i in ids:
        hold=fold==i
        train=~hold
        errors=np.zeros((6,6,y.shape[1]))
        for j in ids:
            if i==j:
                continue
            valid=fold==j
            predictions=predict(y,train&~valid,valid)
            errors+=np.square(predictions-y[valid]).sum(axis=2)
        require(np.isfinite(errors).all(),'Invalid inner CV')
        a=np.argmin(errors[:,0].sum(-1))
        # Search added penalty first, so infinity wins on an exact tie.
        j,b=np.unravel_index(np.argmin(errors.sum(-1).T),(6,6))
        sigma2=errors[a,0]/train.sum()
        require(np.all(sigma2>1e-14),'Degenerate training variance')
        shared[hold]=sigma2
        pred=predict(y,train,hold)
        base[hold]=pred[a,0]
        full[hold]=pred[b,j]
        chosen.append((int(a),int(b),int(j)))
    def loss(p):
        z=(y-p)**2/shared
        if student is None:
            return z/2
        require(student>2,'Bad Student degrees of freedom')
        return (student+1)*np.log1p(z/(student-2))/2
    gains=(loss(base)-loss(full)).mean(axis=1)
    return gains,base,full,shared,chosen


def center(x,groups):
    keys,idx=np.unique(groups,return_inverse=True)
    sums=np.zeros((len(keys),x.shape[1]))
    np.add.at(sums,idx,x)
    return x-(sums/np.bincount(idx)[:,None])[idx]


def speech_features(text,voice,y,t):
    # Last five columns are word count, duration, valence, hedging and disfluency.
    lexical=text[:,-5:]
    dense=text[:,:-5]
    if dense.shape[1]>16:
        d=dense-dense[t].mean(0)
        axes=np.linalg.eigh(d[t].T@d[t])[1][:,-16:]
        dense=d@axes
    x=scale(np.c_[lexical,dense],t)
    v=scale(voice,t)
    require(v.shape[1]==8,'Eight cues required')
    projection=np.linalg.lstsq(x[t],v[t],rcond=1e-9)[0]
    z=scale(v-x@projection,t)
    # Training-only ridge-stabilized canonical directions for the two interactions.
    def invsqrt(g):
        val,vec=np.linalg.eigh(g)
        return (vec/np.sqrt(np.maximum(0,val)+1.))@vec.T
    wt=invsqrt(z[t].T@z[t])
    target=y[t]-y[t].mean(0)
    canonical=wt@z[t].T@target@invsqrt(target.T@target)
    axes=wt@np.linalg.svd(canonical,full_matrices=True)[0][:,:2]
    extra=np.c_[z,x[:,2,None]*(z@axes)]
    extra-=extra[t].mean(0)
    extra-=x@np.linalg.lstsq(x[t],extra[t],rcond=1e-9)[0]
    return x,scale(extra,t)


def speech(text,voice,y,speaker,cluster,fold):
    require(all(len(np.unique(fold[cluster==c]))==1 for c in np.unique(cluster)),'Split component')
    require(all(len(np.unique(fold[speaker==c]))==1 for c in np.unique(speaker)),'Split speaker')
    v=center(voice,speaker)
    def predict(y,t,h):
        x,z=speech_features(text,v,y,t)
        # Orthogonal training columns make this exactly the joint block ridge path.
        mean=y[t].mean(0)
        return mean+ridgepath(x,y-mean,t,h)[:,None]+ridgepath(z,y-mean,t,h)[None,:]
    return nested(y,fold,predict)
