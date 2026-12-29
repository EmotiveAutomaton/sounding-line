"""Week 19, MB–MG. Design check dated 28 December 2026.
Lessons 2, 3 and 5 and Controls 6. Leakage inflates null calls and noise hides
plants. Test constructed rivals and recoveries independently. Fail closed on
source drift, a missing condition or disagreement. No partial release.
"""
import hashlib
import numpy as np
import pandas as pd
from .week19_kernel import require,rng,folds,test
from . import week19_bind as b

SUPPORTED=('sd','sun','c2','c2b')
ASPECT=['bfas_'+v for v in b.T]
SUN=['compass','polite','indust','order','assert','enthus','intel','open','volatil','withdraw']
Y_SUN=['MAS_POMP','PUR_POMP','M_POMP','REL_POMP','R_POMP','SWL_POMP']
Y_C2=['curiosity_i','curiosity_d','benefit','pragmatic','barriers']
SISTER=np.repeat([1.,-1.],10)
SOCIAL=[4,5,0,1]

def geometry(src):
    """Carry only mask and clustering forward. No numerical response used."""
    key=None
    def load(path,columns):
        return pd.read_csv(path,usecols=columns,na_values=['NA','-999','-9999'])
    if src=='sd':
        q,key=b.sd_key(b.one(src,'superKey'))
        f=load(b.one(src,'sapaTemp'),['RID']+q+b.LIFE)
        require(len(f)==f.RID.nunique()==23679,'SD keys')
        mask=f[q].notna().values.reshape(-1,5,20)
        y=f[b.LIFE].notna().values
    elif src=='sun':
        f=load(b.one(src,'AspectsWB_5'),SUN+Y_SUN)
        require(len(f)==706,'Sun')
        mask=f[SUN].notna().values
        y=f[Y_SUN].notna().values
    elif src=='c2':
        frames=[load(b.one(src,'Selection_Study_'+label),ASPECT+Y_C2) for label in ('Prolific','REP')]
        require([len(g) for g in frames]==[377,667],'C2')
        f=pd.concat(frames,ignore_index=True)
        mask=f[ASPECT].notna().values
        y=f[Y_C2].notna().values
    else:
        require(src=='c2b','Stored field mapping')
        names=[s.replace('bfas_openness','bfas_opennessaspect') for s in ASPECT]
        ys=['epsi_coherence','epsi_confusion']
        sheets=[]
        for j in range(1,5):
            f=load(b.one(src,f'selfw{j}'),['ID']+names+ys)
            peer=load(b.one(src,f'peerw{j}'),['ID','PeerID']+names)
            require(f.ID.nunique()==len(f) and peer.ID.notna().all() and peer.PeerID.notna().all()
                    and not peer.duplicated(['ID','PeerID']).any(),'Within-wave keys')
            v=peer.set_index('ID')[names].notna().groupby(level=0).any().add_prefix('peer_')
            own=f.set_index('ID')[names+ys].notna()
            sheets.append(own.join(v,how='outer').eq(True).assign(wave=j))
        f=pd.concat(sheets)
        mask=f[names].to_numpy(bool)
        y=f[ys+['peer_'+c for c in names]].to_numpy(bool)
    g=pd.factorize(f.index)[0] if src=='c2b' else np.arange(len(f))
    n=int(g.max()+1)
    require(g.min()==0 and np.all(y.sum(0)>10),'Criterion mask')
    digest=hashlib.sha256(mask.tobytes()+y.tobytes()+g.tobytes()).hexdigest()
    return dict(mask=mask,criteria=y,sign=key,group=g,fold=folds(n,src)[g],
                report=dict(source=src,n=n,records=len(g),mask=digest,targets=y.shape[1]))

def precision(raw,seen,sign):
    # Estimate the sum of variances on pairwise overlap in TRAINING only.
    a=seen.astype(float)
    x=np.where(seen,raw,0.)
    n=a.T@a
    s=x.T@a
    t=(x*x).T@a
    ss=t+t.T-2*x.T@x
    i,j=np.where(np.triu((sign[:,None]==sign) & (n>1),1))
    m=n[i,j]
    v=(ss[i,j]-(s[i,j]-s[j,i])**2/m)/(m-1.)
    e=np.eye(20)
    design=e[i]+e[j]
    normal=design.T*m
    variance=np.linalg.solve(normal@design+30*e,normal@v+30.)
    return 1/np.clip(variance,.25,4.)

def pair(x,mask,sign,prec):
    m=[]
    score=0.
    info=0.
    keyed=x*sign
    for polarity in (1,-1):
        w=mask*(prec*(sign==polarity))
        d=w.sum(axis=1)
        m.append(np.einsum('ij,ij->i',keyed,w)/(1+d))
        zbar=np.divide(w@SISTER,d,where=d>0,out=np.zeros_like(d))
        centered=SISTER-zbar[:,None]
        residual=w*centered
        score+=np.einsum('ij,ij->i',residual,keyed)
        info+=np.einsum('ij,ij->i',residual,centered)
    return m[0]+m[1],m[0]-m[1],score/(1+info)

def scale(x,train):
    mu=x[train].mean(0)
    return (x-mu)/np.maximum(x[train].std(0),1.e-9)

def regress(x,y,train):
    return x@np.linalg.lstsq(x[train],y[train],rcond=1.e-10)[0]

def features(x,geometry,train):
    mask,sign=geometry['mask'],geometry['sign']
    if sign is None:
        observed=mask.reshape(-1,5,2).all(axis=2)
        u=np.where(observed,x[:,0::2],0)
        v=np.where(observed,x[:,1::2],0)
        common=u+v
        sister=u-v
    else:
        n=len(x)
        common=np.zeros((n,10))
        sister=np.zeros((n,5))
        for j in range(5):
            sub=x[:,j]; seen=mask[:,j]
            w=precision(sub[train],seen[train],sign[j])
            common[:,j],common[:,j+5],sister[:,j]=pair(sub,seen,sign[j],w)
    broad=np.column_stack([np.ones(len(x)),scale(common,train)])
    a=sister-regress(broad,sister,train)
    require(np.max(abs(broad[train].T@a[train]))/train.sum()<1.e-8,'Orthogonality')
    a=scale(a,train)
    # Two positive/negative combinations per social domain.
    social=np.column_stack([broad[:,3]+a[:,2],broad[:,3]-a[:,2],broad[:,1]+a[:,0],broad[:,1]-a[:,0]])
    return broad,np.column_stack([broad,a]),social

def out_sample(broad,full,social,y,obs,train):
    """Nested held-out losses and the one-direction social check."""
    hold=~train
    loss=np.zeros((hold.sum(),2))
    width=y.shape[1]
    for j in range(width):
        valid=train & obs[:,j]
        if valid.sum()<=full.shape[1]+3:continue
        a,b=y[valid,j].mean(),y[valid,j].std()
        if b<1.e-10: continue
        z=(y[:,j]-a)/b
        p=regress(broad,z,valid)
        t=regress(full,z,valid)
        # Shared variance from null training predictions.
        v=max(np.mean((p[valid]-z[valid])**2),1.e-8)
        loss[:,0]+=np.where(obs[hold,j],((z[hold]-p[hold])**2-(z[hold]-t[hold])**2)/(2*v),0.)
        X=scale(social,valid)
        # Coordinate-constrained base chooses exactly one existing axis.
        beta=X[valid].T@z[valid]/valid.sum()
        a0=np.argmax(abs(beta))
        axis=X[:,a0]*beta[a0]
        # Training direction and orthogonal complement. Only the first
        # rotated coordinate may read out this endpoint.
        coeff=np.linalg.lstsq(X[valid],z[valid],rcond=1.e-10)[0]
        rotation=np.linalg.qr(coeff[:,None],mode='complete')[0]
        rotated=(X@rotation[:,0])*(rotation[:,0]@coeff)
        loss[:,1]+=np.where(obs[hold,j],(z[hold]-axis[hold])**2-(z[hold]-rotated[hold])**2,0.)
    return loss/width

def cluster(loss,group):
    counts=np.bincount(group)
    return np.column_stack([np.bincount(group,weights=v)/counts for v in loss.T])

def adversary(r,geometry,sd):
    g=geometry['group']
    n=geometry['report']['n']
    d=r.normal(size=(n,5))
    style=r.normal(size=n)
    if sd:
        s=geometry['sign']
        noise=np.r_[np.linspace(.70,1.10,10),np.linspace(1.15,1.55,10)]
        x=d[g,:,None]*s+style[g,None,None]+noise*r.normal(size=(len(g),5,20))
    else:
        x=np.repeat(d[g],2,axis=1)+.15*style[g,None]+np.tile([.7,1.15],5)*r.normal(size=(len(g),10))
    yshape=geometry['criteria'].shape
    targets=np.arange(yshape[1])%5
    y=.65*d[g][:,targets]+.35*style[g,None]+.70*r.normal(size=(n,yshape[1]))[g]+.5*r.normal(size=yshape)
    return x,y

def panel(src,geometry,i,doses):
    g=geometry['group']
    n=geometry['report']['n']
    ymask=geometry['criteria']
    x,y=adversary(rng(src,i,'domain'),geometry,src=='sd')
    r=rng(src,i,'axis')
    axis,_=adversary(r,geometry,src=='sd')
    error=r.normal(size=(n,ymask.shape[1]))[g]
    r=rng(src,i,'sisters')
    vx,vy=adversary(r,geometry,src=='sd')
    delta=r.normal(size=(n,5))[g]
    if src=='sd':
        vx+=geometry['sign']*SISTER*delta[:,:,None]
    else:
        vx+=np.repeat(delta,2,axis=1)*np.tile([1.,-1.],5)
    # Fixed mappings to responses, including intellectual and work contrasts.
    target={'sd':[3,3,3,1,0,0,2,4],'sun':[1,1,1,0,2,4],
            'c2':[3,3,3,1,4],'c2b':[1,1,0,0,1,1,2,2,3,3,4,4]}[src]
    add=delta[:,target]*np.where(np.arange(len(target))%2==0,1.,-1.)
    outputs=np.zeros((len(g),2+len(doses)))
    for fold in range(5):
        train=geometry['fold']!=fold
        t=~train
        outputs[t,0]=out_sample(*features(x,geometry,train),y,ymask,train)[:,0]
        sub=features(axis,geometry,train)
        yy=.55*sub[-1][:,np.arange(ymask.shape[1])%4]+error
        outputs[t,1]=out_sample(*sub,yy,ymask,train)[:,1]
        planted=features(vx,geometry,train)
        for m,dose in enumerate(doses):
            outputs[t,m+2]=out_sample(*planted,vy+dose*add,ymask,train)[:,0]
    stats=[test(v) for v in cluster(outputs,g).T]
    if src in ('sd','sun'):
        # Homogeneous slope on an independent synthetic endpoint.
        indicator=r.integers(0,2,size=n)*2-1
        comp=r.normal(size=n)
        meaning=.35*comp+r.normal(size=n)
        u=np.column_stack([np.ones(n),indicator,comp])
        term=comp*indicator
        w=term-regress(u,term,np.ones(n,bool))
        numerator=w*(meaning-regress(u,meaning,np.ones(n,bool)))
        slope=abs(test(numerator))
        # Bonferroni screen across the two pre-specified Null 2 rivals.
        stats[1]=max(stats[1],slope)*(1.959963984540054/2.241402727604947)
    return stats

def fixture():
    r=rng('model-known')
    x=r.normal(size=(300,20))
    mask=r.uniform(size=x.shape)>.4
    sign=np.tile([1.,-1.],10)
    prec=precision(x,mask,sign)
    u,v,a=pair(x,mask,sign,prec)
    for j in range(12):
        vals=[]
        for pol in (1,-1):
            keep=(sign==pol)&mask[j]
            vals.append((prec[keep]@(x[j,keep]*sign[keep]))/(1+prec[keep].sum()))
        require(abs(sum(vals)-u[j])+abs(vals[0]-vals[1]-v[j])<1.e-9,'Matched precision')
    require(np.max(abs(pair(x+sign*2.1+4.,mask,sign,prec)[2]-a))<1.e-9,'Common loading')
    require(np.isfinite(pair(x,mask&False,sign,prec)).all(),'Empty polarity')
    require(np.allclose(cluster(np.arange(12).reshape(6,2),np.array([0,0,1,2,2,2])),[[1,2],[4,5],[8,9]]),'Repeated target')
    return True
