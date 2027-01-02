"""Second numerical paths for the Week 21 estimators on constructed data.
DESIGN CHECK (2026-12-30)
Lessons read: LESSONS §§2–5 and CONTROLS §6.
Gates, null/alternative/direction:
Under the null a shared numerical defect may imitate evidence.
Under the alternative a change in holdout or weighting may hide evidence.
The failure direction is false support from an unchecked first path.
Verdict bands per arm, exhaustive:
Every finite statistic must agree strictly below 1e-8 or hold the affected
check. Ineligible human arms remain inaccessible. No outcome loader here.
"""
from collections import Counter
import numpy as np
from scipy.linalg import solve_triangular
from scipy.special import softmax
from scipy.stats import t as student

def check(ok):
    if not ok:
        raise ValueError('Independent specification failed')

def adjust(probabilities):
    """Closed testing by all intersections, independent of the step-down loop."""
    p=np.asarray(probabilities,dtype=float)
    check(p.shape==(5,) and np.all((0<=p)&(p<=1)))
    adjusted=np.zeros_like(p)
    for bits in range(1,32):
        included=[i for i in range(5) if bits & (1<<i)]
        value=min(1.,len(included)*min(p[included]))
        adjusted[included]=np.maximum(adjusted[included],value)
    return adjusted

def partitions(universe,previous,planned):
    check(len(universe)>0 and len(planned)>0 and
          all(v<=universe for v in previous+planned))
    sizes=Counter(tuple(x in group for group in previous+planned) for x in universe)
    return min(sizes.values()),len(sizes)

def fit(a,b,r):
    """Augmented least squares in place of the normal equations."""
    penalty=np.diag(np.sqrt(np.broadcast_to(r,(a.shape[1],))))
    return np.linalg.lstsq(np.vstack([a,penalty]),np.vstack([b,np.zeros((len(penalty),b.shape[1]))]),rcond=None)[0]

def cluster(g,rows,n):
    return np.stack([rows[g==j].mean(axis=0) for j in range(n) if np.any(g==j)])

def traits(x,targets,frame,sham):
    valid,key,aspect,obs,fold=frame
    check(aspect is not None)
    counts=obs.sum(axis=1)
    use=(counts>0)&valid.any(axis=1)
    y=np.stack([np.where(obs,t,0).sum(1) for t in targets],axis=1)/np.sqrt(counts.clip(min=1)[:,None])
    n=len(x);group=aspect//2;precision=np.where(aspect%2==0,.70,1.15)**-2
    broad=np.ones((n,7))
    inputs=x.copy()
    inputs[~valid]=0
    delta=np.empty((n,51,5))
    for k in range(5):
        loc=np.where(group==k)[0]
        a=precision[loc]/sum(precision[loc])
        divisor=np.maximum(valid[:,loc]@a,.01)
        broad[:,1+k]=(inputs[:,loc]@a)/divisor
        delta[:,:,k]=(inputs[:,loc]@sham[loc,k::5])/divisor[:,None]
    broad[:,6]=(inputs*key).sum(1)/valid.sum(1).clip(min=1)
    loss=np.empty((n,y.shape[1],53))
    for h in range(5):
        tr=use&(fold!=h);te=use&(fold==h)
        # Omitting the rotation is exact under the isotropic social penalty.
        for j,add in enumerate([None,delta[:,0][:,[0,2]],*delta.transpose(1,0,2)]):
            design=broad if add is None else np.hstack([broad,add])
            b=fit(design[tr],y[tr],tr.sum()*np.array([0.]+[.01]*6+[.05]*(design.shape[1]-7)))
            if j==0:
                scale=np.mean((y[tr]-design[tr]@b)**2,0)
            loss[te,:,j]=np.square(design[te]@b-y[te])/(2*scale)
    return loss[use]

def speech(text,voice,target,g,assignment):
    n=len(assignment)
    fold=assignment[g]
    def predict(x,y,mask,lam):
        a=x[mask].mean(0);b=y[mask].mean(0)
        return (x-a)@fit(x[mask]-a,y[mask]-b,lam)+b
    def choose(x,y,train,val,outer=None):
        grid=(.03,.1,.3,1.,3.,10.)
        losses=[np.square(predict(x,y,train&~val,l)[val]-y[val]).sum() for l in grid]
        return predict(x if outer is None else outer,y,train,grid[int(np.argmin(losses))])
    def pcs(mask):
        center=text[mask].mean(0)
        vt=np.linalg.svd(text[mask]-center,full_matrices=False)[2]
        return (text-center)@vt[:voice.shape[1]].T
    gain=np.empty((*target.shape,2))
    for j in range(5):
        hold=fold==j;train=~hold;val=fold==(j+1)%5;inner=train&~val
        x=(text-text[train].mean(0))/np.maximum(.05,text[train].std(0))
        first=choose(x,voice,inner,fold==(j+2)%5)
        full=choose(x,voice,train,val)
        proxy=choose(first,target,train,val,full)
        plain=choose(x[:,:8],target,train,val)
        topic=choose(pcs(inner),target,train,val,pcs(train))
        scale=np.square(plain[train]-target[train]).mean(0)
        for q,ref in enumerate([plain,topic]):
            gain[hold,:,q]=((ref-proxy)*(ref+proxy-2*target))[hold]/(2*scale)
    return cluster(g,gain,n)

def concentration(p,random):
    # Whiten all K-1 coordinates without selecting ticks or calling a peak finder.
    x=np.log(p)
    a=x[:,:-1]-x[:,[-1]]
    center=a.mean(0)
    scale=np.linalg.cholesky(np.cov(a.T,bias=True))
    n=len(x)
    stats=[]
    for _ in range(25):
        b=random.normal(size=a.shape)
        b-=b.mean(0)
        basis=solve_triangular(np.linalg.cholesky(np.cov(b.T,bias=True)),b.T,lower=True)
        simulated=softmax(np.column_stack([center+(scale@basis).T,np.zeros(n)]),axis=1)
        stats.append(np.square(simulated).sum())
    return np.square(p).sum()>max(stats)

def carrier(x,z):
    a=x-x.mean(0);b=z-z.mean(0)
    # Direct projection in the precision inner product on full-rank witness X.
    cross=a.T@b
    weighted=np.linalg.solve(a.T@a,cross)
    return np.eye(x.shape[1])-weighted@np.linalg.pinv(cross.T@weighted)@cross.T

def dynamics(trace,g,t,fold):
    observed=np.where(t>=3)[0]
    who=g[observed]
    table=np.empty((len(observed),4))
    for h in range(5):
        train=fold[who]!=h;test=~train
        origin=trace[observed[train]]
        scaled=(trace-origin.mean(0))/np.maximum(origin.std(0),1e-6)
        target=scaled[observed]
        lag=[scaled[observed-s] for s in (1,2,3)]
        m,n,o=[a[:,0]-a[:,1] for a in lag]
        joint=[np.all(a>1,axis=1).astype(float) for a in lag[:2]]
        core=np.column_stack([np.ones(len(m)),*lag[:2]])
        for j,extra in enumerate([[],[m+.65*n+.4225*o,(n-m-1).clip(min=0),m.clip(max=0)],
                                  [np.tanh(m*2),lag[0].prod(1),m*n<0],
                                  [lag[0].min(1),joint[0],joint[0]*joint[1]]]):
            z=np.column_stack([core,*extra])
            beta=fit(z[train],target[train],[0]+[1]*(z.shape[1]-1))
            residual=target-z@beta
            factor=np.linalg.cholesky(residual[train].T@residual[train]/train.sum()+1.e-6*np.eye(2))
            whitened=solve_triangular(factor,residual[test].T,lower=True)
            table[test,j]=-np.log(np.diag(factor)).sum()-.5*(whitened**2).sum(0)
    return cluster(who,table,len(fold))

def partner(g,fold,x,y,negotiation=False):
    a,b,c,r,p,q,h=x.T
    ones=np.ones(len(a))
    if negotiation:
        base=[ones,c,r,p,q]
        main=[*base,a,b,h];switch=(c+r)/2;floor=h
    else:
        base=[ones,p,q,h,c,r,c*r]
        floor=np.maximum(-b-.5,0);switch=c*r
        main=[*base,a,b,floor,c*b,r*b]
    designs=[np.column_stack(z) for z in ([*base,a],[*base,a+b],main,[*main,b*switch,-floor*switch])]
    out=np.empty((*y.shape,3));coefs=[]
    for j in range(5):
        te=fold[g]==j;tr=~te
        delta=[]
        for d in designs:
            reg=np.ones(d.shape[1]) if negotiation else tr.sum()*.02*np.maximum(.05,d[tr].std(0))**2
            reg[0]=0
            bfit=fit(d[tr],y[tr],reg)
            delta.append(np.square(y-d@bfit))
        coefs.append(bfit[-2:])
        for i in range(3):
            out[te,:,i]=(delta[i][te]-delta[3][te])/(2*delta[0][tr].mean(0))
    return cluster(g,out,len(fold)),np.mean(coefs,axis=0)
