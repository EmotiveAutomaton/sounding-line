"""Stage 15 W20-DERIVE-1 measurement and synthetic controls
DESIGN CHECK (2026-12-29)
Lessons read: LESSONS §§2–5 and CONTROLS §6.
Gates, null/alternative/direction:
Both smooth elliptical noise and within-speaker independent shifts should
lack the paired gain and gap together. Too many calls mean optimistic bias.
Under the alternative, planted sparse and switching worlds should increase
joint recovery as dose rises through .15, .25 and .40. A weak
middle dose or reversal means sensitivity is inadequate. Unremoved nuisance
can inflate both. Actor or script leakage invalidates the fold in either world.
Verdict bands per arm, exhaustive:
Require 200 finite panels, each null <=10, joint <=18, held nuisance cosine
strictly below .10, both ordered recovery sequences and both middle counts
>=185. Only that intersection qualifies the next check. Any threshold miss
holds this instrument. Missing fits, empty groups and nonfinite inputs are
execution errors. Never replace a failed panel or discard a null.
"""
# Portable CPU kernel. No path, participant, feature or outcome from W enters B.
import hashlib
import json
import math
from pathlib import Path
import numpy as np

SIZES={'c3':(11,1,1050,4860),'c3b':(20,10,6983,47747),
       'ravdess':(24,2,1438,11148),'crema':(91,12,7322,54309),'a2':(357,1,31832,31832)}
RANKS=(3,5,6,8,10,12,15,20)
METHODS=('SISAL','AA-FW','SPA','XRAY','positive-L1','vMF-peak','vMF-clip','ACG',
         'Watson','PELT-simplex','FastICA','kurtosis','Varimax','Promax','sparse-DL',
         'spherical-kmeans','fuzzy-sphere','vMF-all','max-volume','NMF','projective-kmeans',
         'trimmed-centroids','soft-simplicial','cosine-medoids')
DOSES=(.15,.25,.4)
def need(x,why):
    if not x:raise ValueError(why)
def stream(*keys):
    h=hashlib.sha256(('W20-MY/'+json.dumps(keys,separators=(',',':'))).encode())
    return np.random.default_rng(int.from_bytes(h.digest()[:16],'big'))
def norm(x):
    return np.linalg.norm(x,axis=-1,keepdims=True)
def unit(x):
    a=norm(x)
    need(np.isfinite(a).all() and a.min()>1.e-12,'undefined direction')
    return x/a
def stay(x,old):
    return unit(np.where(norm(x)<1.e-9,old,x))
def T(x):
    return x.swapaxes(-2,-1)
def lse(z,axis=-1):
    m=np.max(z,axis=axis,keepdims=True)
    return (m+np.log(np.exp(z-m).sum(axis,keepdims=True))).squeeze(axis)
def soft(z):
    x=np.exp(z-z.max(-1,keepdims=True))
    return x/x.sum(-1,keepdims=True)
def vmnormal(k,d):
    # log E_uniform exp(k*x'v) = log 0F1(d/2,k^2/4). Bound k at 100.
    need(np.min(k)>=0 and np.max(k)<=100,'kappa')
    u=np.asarray(k,dtype=float)**2/4
    total=np.ones_like(u);term=total.copy()
    for j in range(1,161):
        term=term*u/(j*(d/2+j-1))
        total+=term
        if (term<total*1.e-15).all():break
    return np.log(total)
def erase(x,z,test,held):
    mu=x.mean(0);center=z.mean(0)
    f=z-center
    coeff=np.linalg.pinv(f.T@f,rcond=1.e-10)@(f.T@(x-mu))
    a=x-mu-f@coeff
    b=test-mu-(held-center)@coeff
    e,p=np.linalg.eigh(a.T@a/len(a))
    ids=e>max(1.e-10,e[-1]*1.e-9)
    need(ids.sum()>=3,'collapsed')
    w=(p[:,ids]/np.sqrt(e[ids]+.05*max(e.mean(),1.e-9)))@p[:,ids].T
    return a@w,b@w
def density0(x,y,rank):
    # ACG score relative to uniform, with probabilistic PCA residual noise.
    d=x.shape[1]
    vals,basis=np.linalg.eigh(x.T@x/len(x))
    vals[:-rank]=vals[:-rank].mean()
    vals=np.maximum(vals,1.e-6)
    return -.5*np.log(vals).sum()-.5*d*np.log((np.square(unit(y)@basis)/vals).sum(1))
def choose_mix(x,v):
    # Directed rays plus learned occupied edges, with a common measure.
    d=x.shape[-1]
    a=unit(x)@v.T
    top=np.argpartition(-a,1,axis=1)[:,:2]
    pairs=np.sort(top,axis=1)
    i,c=np.unique(pairs,axis=0,return_counts=True)
    u=v[i[:,0]]+v[i[:,1]]
    ok=(c>=3)&(norm(u).ravel()>1.e-7)
    centers=np.vstack([v,unit(u[ok])])if ok.any()else v
    sim=unit(x)@centers.T
    label=sim.argmax(1)
    n=np.bincount(label,minlength=len(centers))
    rr=np.bincount(label,sim.max(1),minlength=len(centers))/(n+2)
    kap=np.clip(rr*(d-rr**2)/(1-rr**2),.25,100)
    weights=(n+.5)/(n.sum()+.5*len(n))
    intercept=np.log(weights)-vmnormal(kap,d)
    return centers,kap,intercept
def score(model,y):
    centers,k,b=model
    return np.concatenate([lse((unit(block)@centers.T)*k+b) for block in np.array_split(y,1+len(y)//4096)])
def features(x,clips):
    token,idx,n=np.unique(clips,return_inverse=True,return_counts=True)
    idx=idx.ravel()
    means=np.stack([np.bincount(idx,col)/n for col in x.T],1)
    ids=np.lexsort((-norm(x).ravel(),idx))
    peak=x[ids[np.r_[0,np.cumsum(n[:-1])]]]
    return means,peak
def pieces(x,clips,penalty=.85):
    # Penalized exact segmentation of each clip. A superadditive segment
    # cost permits pruning at the preceding optimal cost (K=0).
    order=np.argsort(clips,kind='stable')
    seq=unit(x[order])
    edges=np.r_[0,np.flatnonzero(np.diff(clips[order]))+1,len(x)]
    out=[]
    for i,j in zip(edges[:-1],edges[1:]):
        v=seq[i:j];m=j-i
        if m==1:out.append(v[0]);continue
        cum=np.vstack([np.zeros(v.shape[1]),v.cumsum(0)])
        f=np.zeros(m+1);f[0]=-penalty
        prev=np.zeros(m+1,int);live=np.array([0])
        for end in range(1,m+1):
            count=end-live
            err=count-np.square(cum[end]-cum[live]).sum(1)/count
            costs=f[live]+err
            arg=costs.argmin()
            f[end]=costs[arg]+penalty;prev[end]=live[arg]
            live=np.r_[live[costs<=f[end]+1.e-10],end]
        while m:
            out.append(v[prev[m]:m].mean(0));m=prev[m]
    return np.asarray(out)
def poly(x):
    # For K=20 the 16 measurements cannot span an affine 19-simplex.
    # Add three fixed quadratic coordinates for fitting only. Invert the
    # affine map before evaluating the original sixteen coordinates.
    return np.column_stack([x,x[:,0]*x[:,1],x[:,2]**2,x[:,6]**2])
def sisal(data,k,starts,steps,r):
    x=poly(data);mu=x.mean(0)
    e,b=np.linalg.eigh(np.cov(x,rowvar=False))
    b=b[:,-k+1:]
    length=np.sqrt(np.maximum(e[-k+1:],1.e-7))
    y=np.column_stack([(x-mu)@b/length,np.ones(len(x))])
    # Parameter Q maps augmented data rows into barycentric weights.
    # Minimize -log |det Q| plus the sum of negative-part penalties,
    # with Q*1=e_last. Split the hinge variable from the log determinant.
    eye=np.eye(k);base=eye-eye.mean(0)
    eb=np.linalg.eigh(base)[1][:,1:]
    orient=np.linalg.qr(r.normal(size=(starts,k-1,k-1)))[0]
    verts=np.concatenate([np.sqrt(k)*eb@orient,np.ones((starts,k,1))],axis=2)
    q=np.linalg.inv(verts)
    z=y@q;dual=np.zeros_like(z);mult=1.
    h=y.T@y*mult+4.*eye
    g=np.linalg.inv(h)
    for it in range(steps):
        prop=g@(mult*y.T@(z-dual)+4.*q+T(np.linalg.pinv(q,rcond=1.e-9)))
        prop+=((eye[-1]-prop.sum(-1))/k)[:,:,None]
        p=y@prop+dual
        z=np.where(p>=0,p,np.minimum(0,p+.3/mult))
        dual=p-z
        q=prop
    rays=np.linalg.pinv(q,rcond=1.e-9)[:,:,:-1]*length
    return (rays@b.T+mu)[:,:,:16]
def ptr(x,mode,k,starts,r):
    # Greedy successive projection and positive residual hull selection.
    a=r.integers(len(x),size=starts)
    v=np.empty((starts,k,x.shape[1]))
    gap=np.broadcast_to(x,(starts,*x.shape)).copy()
    taken=np.zeros((starts,len(x)),bool)
    for j in range(k):
        v[:,j]=x[a];taken[np.arange(starts),a]=True
        b=gap[np.arange(starts),a][:,None,:]
        if mode=='XRAY':b=v[:,j:j+1]
        dot=gap@T(b)
        if mode=='XRAY':dot=np.maximum(0,dot)
        gap-=dot/np.maximum(1.e-12,(b*b).sum(-1,keepdims=True))*b
        gain=norm(gap).squeeze(-1)
        if mode=='XRAY':
            residual=gap[np.arange(starts),gain.argmax(1)]
            gain=residual@x.T
        # Once the linear space is exhausted, continue on the sphere.
        gain=np.where((gain.max(1)<1.e-9)[:,None],1-(x@T(v[:,:j+1])).max(2),gain)
        a=np.where(taken,-np.inf,gain).argmax(1)
    return v
def fit(data,method,k,r,starts=16,steps=150):
    need(k>=3 and len(data)>=k and method in METHODS,'Unsupported order')
    x=unit(data)
    chosen=np.stack([r.choice(len(x),k,replace=False) for _ in range(starts)])
    v=x[chosen]
    if method in ('SPA','XRAY'):
        return ptr(x,method,k,starts,r)
    if method=='SISAL':
        return stay(sisal(data,k,starts,steps,r),v)
    if method in ('Varimax','Promax'):
        e,a=np.linalg.eigh(data.T@data/len(data))
        base=a[:,-k:]*np.sqrt(e[-k:].clip(1.e-8))
        if k>len(e):base=np.column_stack([a*np.sqrt(e.clip(1.e-8)),np.zeros((len(e),k-len(e)))])
        u=np.linalg.qr(r.normal(size=(starts,k,k)))[0]
        for step in range(steps):
            z=base@u
            p,_,q=np.linalg.svd(base.T@(z**3-z*(z*z).mean(1,keepdims=True)))
            u=p@q
        z=base@u
        if method=='Promax':
            z=z@np.linalg.pinv(z)@(z*np.abs(z)**3)
        return stay(T(z),v)
    if method=='NMF':
        # Positive/negative lift keeps both signs.
        x=np.column_stack([np.maximum(x,0),np.maximum(-x,0)])+.0001
        v=x[chosen]
    alpha=np.zeros((starts,len(x),k))
    kappa=np.full((starts,k),12.)
    for step in range(steps):
        dot=x@T(v)
        if method in ('AA-FW','PELT-simplex'):
            if not step:alpha=soft(3*dot)
            err=alpha@v-x
            j=(err@T(v)).argmin(2)
            towards=v[np.arange(starts)[:,None],j]-alpha@v
            scale=(-(err*towards).sum(2,keepdims=True)/np.maximum(1.e-10,(towards**2).sum(2,keepdims=True))).clip(0.,1.)
            alpha*=(1-scale)
            np.put_along_axis(alpha,j[:,:,None],np.take_along_axis(alpha,j[:,:,None],2)+scale,2)
            grad=T(alpha)@(alpha@v-x)
            move=x[(grad@x.T).argmin(2)]-v
            delta=alpha@move
            amount=(-((alpha@v-x)*delta).sum((1,2))/np.maximum(1.e-10,(delta**2).sum((1,2)))).clip(0.,1.)
            v+=amount[:,None,None]*move
            continue
        if method in ('positive-L1','sparse-DL','soft-simplicial'):
            alpha+=(dot-alpha@(v@T(v)))/k
            if method=='soft-simplicial':
                a=np.sort(alpha,axis=-1)[:,:,::-1]
                th=(a.cumsum(2)-1)/np.arange(1,k+1)
                alpha=np.maximum(0.,alpha-th.max(2,keepdims=True))
            else:
                alpha=np.sign(alpha)*np.maximum(0,np.abs(alpha)-.08/k)
                if method=='positive-L1':alpha=alpha.clip(0)
            err=x-alpha@v
            update=v+T(alpha)@err/np.maximum(1.,(alpha**2).sum((1,2),keepdims=True))
        elif method=='NMF':
            if not step:alpha=soft(dot)
            alpha*=dot/(alpha@(v@T(v))+1.e-9)
            update=v*(T(alpha)@x)/(T(alpha)@alpha@v+1.e-9)
        elif method=='max-volume':
            m=np.linalg.pinv(v)
            c=x@m
            j=np.argmax(abs(c).reshape(starts,-1),1)
            swap=(j%k)
            i=j//k
            keep=(abs(c[np.arange(starts),i,swap])>1.+1.e-9)
            v[np.arange(starts)[keep],swap[keep]]=x[i[keep]]
            if not keep.any():break
            continue
        elif method in ('FastICA','kurtosis'):
            a=dot*np.sqrt(x.shape[1])
            f=np.tanh(a) if method=='FastICA' else a**3
            derivative=(1.-f*f if method=='FastICA' else 3*a*a).mean(1)
            update=T(f)@x*np.sqrt(x.shape[1])/len(x)-derivative[:,:,None]*v
            u,_,q=np.linalg.svd(update,full_matrices=False)
            update=u@q
            update*=np.where((update*v).sum(-1,keepdims=True)<0,-1.,1.)
        elif method.startswith('vMF'):
            weights=soft(kappa[:,None,:]*dot-vmnormal(kappa,x.shape[1])[:,None,:])
            update=T(weights)@x
            rr=norm(update).squeeze(-1)/(weights.sum(1)+1.e-5)
            kappa=np.clip(rr*(x.shape[1]-rr**2)/(1.-rr**2),.5,100.)
        elif method in ('Watson','ACG'):
            u=1.-.85*dot**2
            weights=soft((12.*dot**2 if method=='Watson'else -.5*x.shape[1]*np.log(u)))
            update=T(weights*dot/(u if method=='ACG'else 1.))@x
        elif method=='fuzzy-sphere':
            update=T(soft(-np.log(np.maximum(1.e-9,1-dot)))**2)@x
        else:
            a=abs(dot) if method=='projective-kmeans'else dot
            j=a.argmax(2)
            weights=np.zeros_like(a)
            np.put_along_axis(weights,j[:,:,None],1.,2)
            if method=='trimmed-centroids':
                weights*=(a.max(2)>=np.quantile(a.max(2),.10,axis=1)[:,None])[:,:,None]
            if method=='projective-kmeans':weights*=np.sign(dot)
            update=T(weights)@x
            if method=='cosine-medoids':
                update=x[(update@x.T).argmax(2)]
        new=stay(update,v)
        delta=np.max(abs(new-v))
        v=new
        if delta<1.e-7 and method not in ('positive-L1','sparse-DL','soft-simplicial','NMF'):break
    if method=='NMF':v=v[:,:,:16]-v[:,:,16:]
    return stay(v,unit(data[chosen]))
def match(a,b):
    # Maximum weight assignment, no reuse of a ray.
    cost=1.-a@b.T
    n=len(a);need(cost.shape==(n,n),'order')
    u=np.zeros(n+1);v=u.copy();p=np.zeros(n+1,int);last=p.copy()
    for j in range(1,n+1):
        p[0]=j;idx=0;dist=np.full(n+1,np.inf);fixed=np.zeros(n+1,bool)
        while p[idx]:
            fixed[idx]=True;i=p[idx]
            z=cost[i-1]-u[i]-v[1:]
            less=(z<dist[1:])&~fixed[1:]
            dist[1:][less]=z[less];last[1:][less]=idx
            col=np.argmin(np.where(fixed,np.inf,dist))
            step=dist[col]
            u[p[fixed]]+=step;v[fixed]-=step;dist[~fixed]-=step
            idx=col
        while idx:
            prev=last[idx];p[idx]=p[prev];idx=prev
    return np.argsort(p[1:])
def directions(x,clips,actor,script,m,n,r,steps=150,starts=16):
    # Each solver gets a training-only array. Use all eligible training
    # examples in the predictive refit, never any from the tuning split.
    need(len(np.unique(actor))>=2 and len(actor)==len(script),'Training support')
    # Fixed training dictionary of directional landmarks. Every row votes
    # in the start selection and refit. No filtering of held rows.
    ids=r.choice(len(x),min(128,len(x)),replace=False)
    runs=fit(x[ids],m,n,r,starts,steps)
    objective=np.zeros(starts)
    for block in np.array_split(x,1+len(x)//2048):
        objective+=(unit(block)@T(runs)).max(2).sum(1)
    return runs[int(objective.argmax())]
def tournament(x,clips,actor,script,train,valid,r,progress=None):
    need(not np.any(train&valid) and not set(actor[train])&set(actor[valid]),'Actor leak')
    if len(np.unique(script))>1:need(not set(script[train])&set(script[valid]),'Carrier leak')
    a=x[train];b=x[valid];ids=clips[train]
    means,peaks=features(a,ids)
    blocks=pieces(a,ids)
    best=None
    for idx,m in enumerate(METHODS):
        view={'PELT-simplex':blocks,'vMF-peak':peaks,'vMF-clip':means}.get(m,a)
        for n in RANKS:
            v=directions(view,ids,actor[train],script[train],m,n,r)
            model=choose_mix(view,v)
            s=score(model,b)
            _,i,count=np.unique(actor[valid],return_inverse=True,return_counts=True)
            criterion=float(np.mean(np.bincount(i.ravel(),s)/count))
            if best is None or criterion>best[0]:best=(criterion,m,n,v,model)
        if progress:progress(idx+1)
    smooth=max((density0(a,b,n).mean(),n)for n in (3,4))[1]
    return (*best,smooth)
def split(k,g,s):
    na,ns={'c3':(11,1),'c3b':(5,5),'crema':(5,2),'ravdess':(6,2),'a2':(2,1)}[k]
    # A2 is one fixed even-to-odd application, never reverse parity.
    for i in ([1] if k=='a2' else range(na)):
        for j in range(ns):
            test=(g%na==i)&(s%ns==j)
            train=(g%na!=i)&((s%ns!=j) if ns>1 else True)
            need(train.any() and test.any() and not (train&test).any(),'Crossed frame')
            yield train,test
def synthetic(k,index,world,dose):
    # Counts and dimensions only. No row mask or human arrays on this host.
    r=stream(k,index,world)
    n,ns,m,total=SIZES[k]
    item=np.arange(m)
    actor=item%n;carrier=(item//n)%ns
    if k=='a2':actor=actor+1
    length=np.full(m,total//m);length[r.permutation(m)[:total%m]]+=1
    clip=np.repeat(item,length)
    actor=actor[clip];carrier=carrier[clip]
    f=r.normal(size=(12,3))
    basis=np.linalg.qr(r.normal(size=(16,16)))[0]
    nuisance=f[(item%12 if ns==1 else (item//n)%ns)[clip]]+r.normal(size=(total,3))*.45
    z=np.c_[nuisance,nuisance[:,1]-nuisance[:,0],np.eye(ns)[carrier]]
    off=nuisance@r.normal(size=(3,16))*.65
    # A2's parity labels are one-based. Array indices are zero-based.
    block=actor-int(k=='a2')
    need(block.min()==0 and block.max()==n-1,'Actor support')
    shift=r.normal(size=(n,16))[block]
    if world==0:
        dim=3+index%2
        clean=(r.normal(size=(total,dim))@basis[:dim])*np.sqrt(6./r.chisquare(6,(total,1)))
        clean+=.08*r.normal(size=(total,16))
    elif world==1:
        clean=r.normal(size=(total,16))+.5*shift
        for i in range(n):
            sel=np.flatnonzero(block==i)
            clean[sel]=r.permuted(clean[sel],axis=0)
    else:
        # Six predefined incompatible pairs. Shared innovations at all doses.
        weights=r.dirichlet(np.full(12,.25),m)
        q=weights.reshape(m,6,2)
        q*=q==q.max(2,keepdims=True)
        weights/=weights.sum(1,keepdims=True)
        a=weights[clip]
        if world==3:
            a=np.eye(12)[r.integers(12,size=total)]
        clean=dose*a@basis[:12]+r.normal(size=(total,16))*.025
    return clean+off,z,actor,carrier,clip,off
def leakage(off,z,g,s,k):
    # Predict the planted carrier contribution on held-out speakers and
    # unseen sentences using training parameters. No signal from outcomes.
    value=0.
    for tr,te in split(k,g,s):
        u=z[tr]-z[tr].mean(0)
        beta=np.linalg.pinv(u.T@u,rcond=1.e-10)@(u.T@(off[tr]-off[tr].mean(0)))
        expected=off[te]-off[tr].mean(0)
        error=expected-(z[te]-z[tr].mean(0))@beta
        # An exactly removed signal has no residual direction.
        e=np.linalg.norm(error)
        if e>np.linalg.norm(expected)*1.e-9:
            value=max(value,float(abs((expected*error).sum())/np.linalg.norm(expected)/e))
    return value
def hull2(x):
    # Unique counterclockwise vertices, excluding collinear interiors.
    ids=np.lexsort((x[:,1],x[:,0]))
    def chain(seq):
        v=[]
        for j in seq:
            a,b=x[j]
            while len(v)>1:
                c,d=v[-1];e,f=v[-2]
                if (c-e)*(b-d)-(d-f)*(a-c)>0:break
                v.pop()
            v.append((a,b))
        return v[:-1]
    return np.asarray(chain(ids)+chain(ids[::-1]))
def area(x):
    return abs(x[:,0]@np.roll(x[:,1],1)-x[:,1]@np.roll(x[:,0],1))/2
def ratio(x):
    # Maximal inscribed triangle / hull in the leading two-plane.
    h=hull2(x)
    need(len(h)>2 and area(h)>1.e-12,'Planar support')
    i,j=np.triu_indices(len(h),1)
    a=h[i];b=h[j]-a
    det=b[:,0,None]*(h[None,:,1]-a[:,1,None])-b[:,1,None]*(h[None,:,0]-a[:,0,None])
    return np.max(abs(det))/(2*area(h))
def angular(x,mid):
    return lse((unit(x)@mid.T-1.)/.12**2,axis=0)-math.log(len(x))
def controls(x,held,mid,r,n=1000):
    # Uniform-on-the-sphere after a covariance-matched linear transformation.
    t=x-x.mean(0)
    e,b=np.linalg.eigh(t.T@t/len(t))
    p=b[:,-2:]
    mat=np.sqrt(np.maximum(1.e-9,e))[:,None]*b.T
    obs=ratio(held@p)
    ratios=[];density=[]
    for i in range(n):
        a=r.normal(size=held.shape)@mat
        if i%2:a*=np.sqrt(4./r.chisquare(6,(len(a),1)))
        ratios.append(ratio(a@p))
        density.append(angular(a,mid))
    prob=(1+np.sum(np.array(ratios)>=obs))/(1+n)
    expected=lse(np.asarray(density),axis=0)-np.log(n)
    return float(obs),float(prob),expected
def lambert(v,plane):
    # Project to the declared three-plane then use equal-area azimuthal.
    t=unit(v@plane)
    need((1+t[:,2]>1.e-12).all(),'Lambert pole')
    return t[:,:2]*np.sqrt(2./(1+t[:,2:3]))
def midpoints(v):
    i,j=np.triu_indices(len(v),1)
    ok=norm(v[i]+v[j]).ravel()>1.e-7
    return np.c_[i[ok],j[ok]],unit(v[i[ok]]+v[j[ok]])
def internal(g,s):
    # With a single training sentence tune by speaker alone. Outer testing
    # still requires disjoint scripts wherever a script exists.
    a=np.unique(g)[::4];b=np.unique(s)
    vv=np.isin(g,a);tt=~vv
    if len(b)>1:
        h=np.isin(s,b[::3]);tt&=~h;vv&=h
    need(tt.sum()>=20 and vv.any(),'Inner support')
    return tt,vv
def burden(test,control,groups):
    # Whole-speaker paired means. Each speaker counts once.
    _,idx,count=np.unique(groups,return_inverse=True,return_counts=True)
    return np.bincount(idx.ravel(),test-control)/count
def lower(x):
    x=np.asarray(x,dtype=float)
    need(len(x)>=11 and np.isfinite(x).all(),'No whole-speaker support')
    # t(.975) for 10,19,23,90 and 178 degrees of freedom, rounded up.
    factor={11:2.229,20:2.094,24:2.069,91:1.987,179:1.974}[len(x)]
    return float(x.mean()-factor*x.std(ddof=1)/np.sqrt(len(x)))
def runfold(k,x,z,g,s,clip,tr,te,r,report=None):
    # Inner nuisance parameters never see inner validation data.
    a,b=internal(g[tr],s[tr])
    inner,valid=erase(x[tr][a],z[tr][a],x[tr][b],z[tr][b])
    it=a|b
    train=np.empty((it.sum(),16))
    train[a[it]]=inner;train[b[it]]=valid
    _,method,order,_,_,rank=tournament(train,clip[tr][it],g[tr][it],s[tr][it],a[it],b[it],r,report)
    f,t=erase(x[tr],z[tr],x[te],z[te])
    def learn(data,c,w,sc):
        means,peak=features(data,c)
        view=means if method=='vMF-clip'else peak if method=='vMF-peak'else (
            pieces(data,c)if method=='PELT-simplex'else data)
        return directions(view,c,w,sc,method,order,r)
    v=learn(f,clip[tr],g[tr],s[tr])
    # Check stability on a disjoint actor and (where possible) script split.
    left=learn(f[a],clip[tr][a],g[tr][a],s[tr][a])
    right=learn(f[b],clip[tr][b],g[tr][b],s[tr][b])
    ix=match(left,right)
    cos=np.sum(left*right[ix],axis=1)
    stable=int((cos>=.40).sum())
    alt=choose_mix(f,v)
    gain=score(alt,t)-density0(f,t,rank)
    ij,mid=midpoints(v)
    # Without labels use only the training half to nominate sparse edges.
    # These are calibration targets, never a semantic alignment.
    mass=angular(f,mid)
    valid=np.flatnonzero((v[ij[:,0]]*v[ij[:,1]]).sum(1)>-.95)
    need(len(valid)>0,'No measurable pair')
    chosen=valid[np.argsort(mass[valid])[:min(6,len(valid))]]
    mid=mid[chosen]
    means,_=features(t,clip[te])
    ratio2,p,expected=controls(f,t,mid,r)
    _,_,cn=controls(features(f,clip[tr])[0],means,mid,r)
    void=(expected-angular(t,mid))/np.log(2.)
    whole=(cn-angular(means,mid))/np.log(2.)
    actors=np.unique(g[te])
    local=np.array([np.mean((expected-angular(t[g[te]==who],mid))/np.log(2.))for who in actors])
    return dict(actors=actors,actor_void=local,method=method,order=order,rank=rank,stable=stable,loggain=gain,corner=ratio2,
                corner_tail=p,void=void.mean(),change=(void-whole).mean())
def panel(k,i,world,dose,pulse):
    x,z,g,s,clip,off=synthetic(k,i,world,dose)
    leak=leakage(off,z,g,s,k) if world==0 else 0.
    rows=[];gain=np.full(len(g),np.nan);subjects={}
    for j,(tr,te) in enumerate(split(k,g,s)):
        r=stream('grid',k,i,world,j)
        row=runfold(k,x,z,g,s,clip,tr,te,r,lambda m:pulse(j,m))
        need(np.isnan(gain[te]).all(),'Reused test row')
        gain[te]=row.pop('loggain')
        for who,value in zip(row.pop('actors'),row.pop('actor_void')):
            subjects.setdefault(who,[]).append(value)
        rows.append(row)
    ix=g%2==1 if k=='a2' else np.ones(len(g),bool)
    need(np.isfinite(gain[ix]).all(),'Uncovered groups')
    a=burden(gain[ix],0.,g[ix])
    freq=lambda key:float(np.mean([v[key]for v in rows]))
    # Paired source-level instrument, before cross-cohort Holm.
    # A2 cannot attest a burst/clip difference.
    wedge=[np.mean(subjects[who]) for who in np.unique(g[ix])]
    signal=(lower(a)>0. and lower(wedge)>0. and freq('void')>.35 and freq('stable')>=8)
    return dict(call=int(signal),leakage=leak,stable=freq('stable'),void=freq('void'),
                corner=freq('corner'),tail=freq('corner_tail'),deblur=freq('change') if k!='a2' else None)
def persist(p,rec):
    t=p.with_suffix('.part')
    t.write_text(json.dumps(rec,allow_nan=False,sort_keys=True)+'\n')
    t.replace(p)
def run(k,report):
    need(k in SIZES,'Unexpected dimensions')
    root=Path(__file__).resolve().parent/'control'/k
    code=hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    allrows=[]
    plan=[(0,0.),(1,0.)]+[(j,d)for j in (2,3)for d in DOSES]
    for i in range(200):
        records=[]
        for arm,(j,d) in enumerate(plan):
            dest=root/f'panel{i:04d}.{arm}.json'
            def pulse(f,m):
                report(dict(completed=i,arm=arm,fold=f,method=m))
            if not dest.exists():
                data=panel(k,i,j,d,pulse)
                persist(dest,dict(code=code,index=i,arm=arm,source=k,stats=data))
            saved=json.loads(dest.read_text())
            need((saved['code'],saved['index'],saved['arm'],saved['source'])==(code,i,arm,k),'Checkpoint identity')
            records.append(saved['stats'])
        allrows.append(records)
        report(dict(completed=i+1))
    counts=np.array([[v['call']for v in row]for row in allrows]).sum(0)
    leak=max(row[0]['leakage']for row in allrows)
    valid=max(counts[:2])<=10 and sum(counts[:2])<=18 and leak<.10
    valid=bool(valid and all(a<=b<=c and b>=185 for a,b,c in counts[2:].reshape(2,3)))
    return dict(panels=len(allrows),counts=counts.tolist(),source=k,eligible=valid,leakage=leak,
                grid=list(DOSES),human_fold=False,release=False,methods=list(METHODS),ranks=list(RANKS))
def fixture():
    r=stream('known')
    x=r.normal(size=(108,16));z=r.normal(size=(108,4));z[:,3]=z[:,1]-z[:,0]
    y=x+z@r.normal(size=(4,16))
    a,b=erase(y[:82],z[:82],y[82:],z[82:])
    need(np.max(abs(a.T@z[:82]))<1.e-6,'leakage')
    need(np.allclose(a,erase(y[:82],z[:82],-y[82:],z[82:])[0]),'test-dependent')
    axes=np.eye(16)
    need(np.array_equal(match(axes,axes[::-1]),np.arange(16)[::-1]),'assignment')
    need(abs(ratio(np.array([[0.,0.],[1.,0.],[0.,1.],[1.,1.]]))-.5)<1.e-12,'square')
    need(abs(ratio(np.array([[0.,0.],[1.,0.],[0.,1.]]))-1.)<1.e-12,'triangle')
    m=unit(axes[0:1]+axes[1:2])
    need(angular(m,m)[0]>angular(axes[:2],m)[0],'void sign')
    need(np.isfinite(lambert(np.eye(3),np.eye(3))).all(),'atlas')
    need(len(METHODS)==len(set(METHODS))==24 and len(RANKS)==8,'grid')
    for method in METHODS:
        for k in (3,20):
            g=fit(a,method,k,r,starts=2,steps=3)
            need(g.shape==(2,k,16) and np.allclose(norm(g),1.),method)
            need(np.isfinite(score(choose_mix(a,g[0]),b)).all(),'density')
    need(abs(vmnormal(np.array([0.]),16)[0])<1.e-9,'constant')
    need(np.allclose(density0(axes,axes,4),0.),'isotropic')
    need(len(pieces(np.repeat(axes[:2],8,axis=0),np.zeros(16)))==2,'split')
    for key,(n,sc,m,num) in SIZES.items():
        actors=np.arange(m)%n+int(key=='a2')
        scripts=(np.arange(m)//n)%sc
        test=np.zeros(m,int)
        for tr,te in split(key,actors,scripts):
            test+=te
            need(not set(actors[tr])&set(actors[te]),'actor leak')
            if sc>1:need(not set(scripts[tr])&set(scripts[te]),'script leak')
        if key=='a2':need((len(set(actors[test==0])),len(set(actors[test==1])))==(178,179),'parity')
        else:need(np.all(test==1),'coverage')
    # Non-study seed, both endpoints of the one-based enumeration and the
    # within-actor shuffle. This deliberately performs no model selection.
    x,_,ids,scripts,_,_=synthetic('a2',-1,1,0.)
    tr,te=next(split('a2',ids,scripts))
    need(np.isfinite(x).all() and set(ids[tr])==set(range(2,358,2))
         and set(ids[te])==set(range(1,358,2)),'A2 simulation endpoints')
    return True
