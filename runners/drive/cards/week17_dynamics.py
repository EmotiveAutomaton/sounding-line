"""Training-only channel estimators for unwhitened temporal features.
DESIGN CHECK (2026-12-23)
Lessons read: LESSONS sections 2 to 5 and CONTROLS sections 1 and 6.
Gates, null/alternative/direction: under both the null and the alternative,
require valid clocks, keys, sources and independent groups. Leakage biases gain in the positive
direction, while broken links can cause a false negative. Refuse both before interpretation.
Verdict bands per arm, exhaustive: refuse an invalid execution, hold an
unqualified or unsafe contrast, otherwise release only the declared scope.

"""
import numpy as np
from scipy.special import softmax,ndtr
from .week15 import require
from .week17_ridge import scale


def axes(a,n):
    return np.linalg.eigh(a.T@a)[1][:,-n:]


def coordinates(x,t,k):
    return x@axes(x[t],k)


def simplex(x):
    ordered=np.sort(x,axis=-1)[:,::-1]
    offset=(ordered.cumsum(1)-1)/np.arange(1,x.shape[1]+1)
    rho=(ordered>offset).sum(1)-1
    return np.maximum(x-offset[np.arange(len(x)),rho,None],0)


def archetypes(x,t,k):
    # Greedy extreme points in the training hull, then projected mixtures.
    cloud=x[t]
    distances=np.square(cloud-cloud.mean(0)).sum(1)
    idx=[]
    for _ in range(k):
        j=np.argmax(distances)
        idx.append(j)
        distances=np.minimum(distances,np.square(cloud-cloud[j]).sum(1))
    D=cloud[idx]
    rate=1/max(np.linalg.norm(D,ord=2)**2,1e-7)
    w=np.full((len(x),k),1/k)
    for _ in range(12):
        w=simplex(w+rate*(x-w@D)@D.T)
    return w,D


def sparse(x,t,k,lam=.06):
    # Nonnegative alternating updates with L1 activity cost.
    D=np.maximum(axes(x[t],k).T,0)+.02
    for _ in range(10):
        D/=np.maximum(np.linalg.norm(D,axis=1,keepdims=True),1e-8)
        W=x[t]@D.T
        W/=np.maximum((W@(D@D.T))+lam,1e-8)
        D*=W.T@x[t]/np.maximum((W.T@W)@D,1e-8)
    z=x@D.T
    for _ in range(12):
        z*=((x@D.T)/np.maximum(z@(D@D.T)+lam,1.e-8))
    return z


def energy(x,t,D):
    # Denoising score matching of a Gaussian log-sum-exp landscape.
    D=np.vstack([np.zeros((1,x.shape[1])),D])
    temp=np.maximum(.35,np.linalg.norm(D,axis=1)/np.sqrt(x.shape[1]))
    def probability(a,depth):
        dist=np.sum(a*a,1)[:,None]-2*a@D.T+np.sum(D*D,1)
        return softmax(-.5*dist/temp+depth,axis=1)
    r=np.random.default_rng(238)
    noise=r.normal(0,.20,x[t].shape)
    z=x[t]+noise
    depth=np.zeros(len(D))
    for _ in range(12):
        q=probability(z,depth)
        grad=(q/temp)@D-(q/temp).sum(1,keepdims=True)*z
        err=grad+noise/.04
        proj=(err@D.T-(err*z).sum(1)[:,None])/temp
        depth-=.4*(q*(proj-(proj*q).sum(1,keepdims=True))).mean(0)
    return probability(x,depth)


def switching(series):
    # Three state interacting filters. Predict first, then update state weights
    # by the Student innovation likelihood before the next observation.
    n,steps,k=series.shape
    state=np.zeros((n,3,k))
    odds=np.full((n,3),1/3)
    decay=np.array([.15,.70,.97])[None,:,None]
    spread=np.array([1.,.5,.15])[None,:,None]
    var=spread.copy()
    for tick in range(steps):
        prediction=state*decay
        var=var*decay**2+spread
        err=series[:,tick,None,:]-prediction
        distance=err**2/(var+.5)
        logits=np.log(.85*odds+.05)-(.5*np.log(var+.5)+2.5*np.log1p(distance/4)).sum(2)
        odds=softmax(logits,axis=1)
        gain=var/(var+.5*np.maximum(1,(4+distance)/5))
        state=prediction+gain*err
        var=var*(1-gain)
    return np.einsum('ij,ijk->ik',odds,state*decay)


def motifs(x,t,k):
    # Causal convolutional NMF, four positions for each three-frame motif.
    A=np.stack([x[:,j:j+3].reshape(len(x),-1) for j in range(x.shape[1]-3,-1,-1)],1)
    D=np.maximum(axes(A[t].reshape(-1,A.shape[2]),k).T,0)+.01
    train=A[t].reshape(-1,A.shape[2])
    for _ in range(7):
        W=train@D.T
        W/=np.maximum(W@(D@D.T)+.02,1e-9)
        D*=W.T@train/np.maximum((W.T@W)@D,1e-9)
        D/=np.maximum(np.linalg.norm(D,axis=1,keepdims=True),1.e-9)
    H=A@D.T
    for _ in range(5):
        H*= (A@D.T)/np.maximum(H@(D@D.T)+.02,1.e-9)
    return H.max(1)


def features(data,t):
    """Training and test rows, but only training rows fit the maps."""
    raw=data['history']
    now=raw[:,-1]
    x=scale(now,t)
    dim=x.shape[1]
    k=min(10,dim)
    def compress(a):
        return coordinates(scale(a,t),t,k)
    # M1. Causal Haar detail at four octave scales.
    details=[]
    for h in (1,2,4,8):
        details.append(raw[:,-h:].mean(1)-raw[:,-2*h:-h].mean(1))
    yield 1,compress(np.column_stack(details))
    # M2. Asymmetric attack and leaky release with a fast and slow state.
    attack=raw[:,0].copy()
    slow=attack.copy()
    for tick in range(1,raw.shape[1]):
        v=raw[:,tick]
        attack+=np.where(v>attack,.85,.15)*(v-attack)
        slow+=.10*(v-slow)
    yield 2,compress(np.c_[attack,slow,attack-slow])
    # M3. Two-part spike probability and truncated-normal slab mean.
    hit=raw>0
    p=(1+hit.sum(1))/(raw.shape[1]+2)
    mu=raw.mean(1)
    sd=raw.std(1)+.15
    tail=mu+sd*np.exp(-.5*(mu/sd)**2)/(np.sqrt(2*np.pi)*ndtr(mu/sd))
    yield 3,compress(np.c_[p,p*tail])
    yield 4,compress(switching(raw))
    mix,D=archetypes(x,t,k)
    yield 5,mix
    yield 6,sparse(now,t,k)
    yield 7,energy(x,t,D)
    # M8. First reduce to the outer five-dimensional view and then fit
    # the remaining predictive directions. Rank can never increase on test.
    y=data['future'][t]
    cross=x[t].T@(y-y.mean(0))
    U=np.linalg.svd(cross,full_matrices=False)[0]
    yield 8,np.c_[x@U[:,:5],(x@U[:,5:k])**2]
    # Appraisal -> action -> feeling, excluding the actual future from the maps.
    app=scale(data['appraisal'],t)
    action=scale(data['action'],t)
    action_hat=app@np.linalg.solve(app[t].T@app[t]+np.eye(app.shape[1]),app[t].T@action[t])
    yield 9,np.c_[action_hat,action_hat*app]
    yield 10,motifs(raw[:,-6:],t,k)
    # Dirichlet posterior of votes available at the prediction origin.
    votes=data['ratings']
    prior=votes[t].sum(0)+1
    alpha=votes+prior/prior.sum()
    p=alpha/alpha.sum(1,keepdims=True)
    yield 11,np.c_[p,-(p*np.log(p)).sum(1),(p*(1-p)/(alpha.sum(1,keepdims=True)+1)).sum(1)]
    # M12. Coupled damped oscillator in level and velocity, no prewhitening.
    other=data['other']
    delta=raw[:,-1]-raw[:,-2]
    cross=other[:,-1]-now
    yield 12,compress(np.c_[delta,other[:,-1]-other[:,-2],cross,other.mean(1)])
    # M13. Role-routed bilinear actor by partner terms.
    yield 13,compress(np.c_[now*other[:,-1],np.roll(now,1,axis=1)*other[:,-1],other[:,-1]*data['role'][:,None]])
    yield 14,coordinates(scale(data['room'],t),t,3)
    # M15. Regularized CCA plus the private residual.
    a=scale(data['modality'],t)
    def inv(A):
        val,vec=np.linalg.eigh(A[t].T@A[t]+np.eye(dim))
        return (vec/np.sqrt(val))@vec.T
    L,R=inv(x),inv(a)
    U,_,V=np.linalg.svd(L@x[t].T@a[t]@R)
    yield 15,np.c_[a@R@V.T[:,:5],x@L@U[:,5:k]]
