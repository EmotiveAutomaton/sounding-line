"""PERSON-1. Train-only feature blocks, nested ridge and marginal Tobit.
DESIGN CHECK (2026-12-23)
Lessons read: LESSONS sections 2 to 5 and CONTROLS sections 1 and 6.
Gates, null/alternative/direction: under the null, training leakage can create a false
positive. Under the alternative, a broken join or an omitted cluster can hide a gain
in either direction. Verify support, fold separation, control decisions and replay.
Verdict bands per arm, exhaustive: hold an invalid control, mark inadequate support,
otherwise require independent agreement and the six-place Holm check before a reading.
"""
from pathlib import Path
import numpy as np
import pandas as pd
from . import week17_trait_spec as s, week17_cal_person_1 as cal, week17_ridge as m
from . import week17_tobit as mixed
from .week15 import require,digest
from runners.stage14.common import filehash


def inputs(u):
    return s.inputs()+[Path(a.__file__) for a in (cal,m,mixed,cal.b,cal.c)]


def features(x,c,g,tr,halo):
    # Each respondent has one vote in the halo basis, even for long diaries.
    _,p=np.unique(g[tr],return_index=True)
    zidx=np.flatnonzero(tr)[p]
    a=m.scale(x,zidx)
    cue=m.scale(c,tr)
    u=np.c_[np.ones(len(cue)),cue]
    if halo:
        h=np.linalg.eigh(a[zidx].T@a[zidx])[1][:,-1]
        h*=1 if h[np.argmax(abs(h))]>0 else -1
        u=np.c_[u,a@h]
        a=a-np.outer(a@h,h)
    domain=a.reshape(len(a),-1,5).mean(1)
    weight=a[:,:5].copy()
    arrow=a[:,5:10].copy()
    if a.shape[1]==15:
        weight[:,3]=(weight[:,3]+a[:,13])/2
        arrow[:,[0,1,2,4]]=(arrow[:,[0,1,2,4]]+a[:,[10,11,12,14]])/2
    angles=np.deg2rad(np.arange(-90,90,5))
    e,b=domain[:,3:].T
    def rotated(theta):
        return np.c_[e*np.cos(theta)-b*np.sin(theta), e*np.sin(theta)+b*np.cos(theta)]
    def objective(theta):
        v=rotated(theta)[tr]
        y=cue[tr,3:5]
        return np.sum(np.sum(v*y,0)**2/np.maximum(1e-12,np.sum(v*v,0)))
    ab=np.c_[domain[:,:3],rotated(max(angles,key=objective))]
    c0=cal.rotate(weight)
    c1=cal.rotate(arrow)*cue[:,:5]
    ipc=np.c_[weight[:,3:],arrow[:,3:]]
    # D lets all four social coordinates load on each social cue.
    d1=np.c_[c1[:,:3],ipc*cue[:,3,None],ipc*cue[:,4,None]]
    z=lambda v:m.scale(v,tr)
    empty=domain[:,:0]
    return u,dict(A=(z(domain),empty),AB=(z(ab),empty),B=(empty,z(c1)),
                  C=(z(c0),z(c1)),D=(z(np.c_[c0[:,:3],ipc]),z(d1)))


def fold(x,c,y,g,f,hold,halo,diary=False,models=s.MODELS):
    te=f==hold
    tr=~te
    require(set(g[tr]).isdisjoint(g[te]) and set(g[tr]%3)=={0,1,2},'Person split')
    losses={k:0. for k in models}
    paths={k:[] for k in models}
    for i in range(3):
        a=tr&(g%3!=i)
        h=tr&(g%3==i)
        u,pairs=features(x,c,g,a,halo)
        for k in models:
            left,right=pairs[k]
            # Arrow-only uses a single penalty path.
            if not left.shape[1]:
                left,right=right,left
            mu,v,coef=cal.candidate(u,left,right,a,y)
            err=y[h]-mu[h]
            z=v[h]
            loss=np.sum(err*err)-2*np.einsum('pi,kpi->k',z.T@err,coef)
            loss+=np.einsum('kpi,kpi->k',coef,(z.T@z)@coef)
            losses[k]=losses[k]+loss
            paths[k].append((h,mu[h],z,coef))
    selected={k:int(np.flatnonzero(np.isclose(v,v.min(),rtol=1e-11,atol=1e-10))[0]) for k,v in losses.items()}
    base=np.zeros_like(y)
    for h,mu,z,coef in paths['A']:
        base[h]=mu+z@coef[selected['A']]
    if diary:
        sigma=mixed.fit(y[tr,0],np.c_[np.ones(tr.sum()),base[tr,0]],g[tr],np.zeros(2))[2]
    else:
        sigma=np.mean((y[tr]-base[tr])**2,axis=0)
        require(sigma.min()>1.e-12,'Shared residual variance')
    u,pairs=features(x,c,g,tr,halo)
    people,ix=np.unique(g[te],return_inverse=True)
    ans={}
    for k in models:
        l,r=pairs[k]
        if not l.shape[1]:
            l,r=r,l
        choice=selected[k]
        if diary:
            i,j=divmod(choice,6) if r.shape[1] else (choice,0)
            penalty=np.r_[np.zeros(u.shape[1]),np.full(l.shape[1],s.PEN[i]),np.full(r.shape[1],s.PEN[j])]
            keep=np.isfinite(penalty)
            z=np.c_[u,l,r][:,keep]
            beta,tau,_=mixed.fit(y[tr,0],z[tr],g[tr],penalty[keep],fixed=sigma)
            ans[k]=mixed.likelihood(y[te,0],z[te]@beta,ix,sigma,tau)/np.bincount(ix)
        else:
            mu,z,coef=cal.candidate(u,l,r,tr,y)
            ans[k]=(-.5*(y[te]-mu[te]-z[te]@coef[choice])**2/sigma).mean(1)
    return people,np.column_stack([ans[k]-ans['A'] for k in models[1:]])


def cv(data,halo=True,diary=False):
    out=np.full((len(np.unique(data[3])),4),np.nan)
    for h in np.unique(data[4]):
        people,gain=fold(*data,h,halo,diary)
        out[people]=gain
    require(np.isfinite(out).all(),'Incomplete prediction')
    return out


def bfas(files):
    frames=[pd.read_csv(p,usecols=s.FIELDS,encoding_errors='replace')[s.FIELDS].to_numpy(float) for p in files[:3]]
    require([len(a) for a in frames]==[205,501,706] and
            np.allclose(np.vstack(frames[:2]),frames[2],rtol=0,atol=1e-5),'Sample membership')
    x=frames[2][:,:10]
    grow,master,agency,positive,accept,ach,purpose,meaning,rel,r,stress=m.pomp(frames[2][:,10:]).T
    person=np.arange(len(x))
    split=(person>=205).astype(int)
    rng=np.random.default_rng(s.SEED)
    f=np.r_[rng.permutation(205)%10,rng.permutation(501)%10]
    batches=[]
    for target,discipline in [(np.c_[master,ach],agency),(np.c_[purpose,meaning],master),
                              (np.c_[rel,r],master),(stress[:,None],master)]:
        cues=np.c_[grow,discipline,-positive,agency,accept]
        batches.append((x,cues,target,person))
    return batches,f,split


def diary(files):
    a=pd.read_csv(files[3],sep='\t',usecols=['id',*s.ITEMCOL],dtype={'id':str})
    t=pd.read_csv(files[4],sep='\t',usecols=s.OBS+s.SOC+s.TASK,dtype={'id':str})
    require(len(a)==2272 and a.id.is_unique and set(a.id)==set(t.id) and len(t)==64810,'Roster')
    a=a.dropna().set_index('id').sort_index()
    require(len(a)==1645 and a.isin(range(1,6)).all().all(),'Traits')
    q=a[s.ITEMCOL].to_numpy()
    vals=np.stack([np.mean([q[:,j-1] if j>0 else 6-q[:,-j-1] for j in pair],axis=0) for pair in s.ITEMS],axis=1)
    t=t.loc[t.id.isin(a.index)].sort_values(['id','created_esm'])
    require(t.created_esm.notna().all() and not t.duplicated(['id','created_esm']).any()
            and t.interaction.value_counts().to_dict()=={1:30586,2:19629},'Joined opportunities')
    g=a.index.get_indexer(t.id)
    require((g>=0).all() and len(set(g))==len(a),'Lost participant')
    social=t.interaction.to_numpy()==1
    z=np.where(social[:,None],t[s.SOC].to_numpy(float),t[s.TASK].to_numpy(float))
    require(np.isin(z,np.arange(1,7)).all(),'Route or item range')
    cue=z[:,:5].copy()
    cue[social,0]=(z[social,0]+z[social,1])/2
    cue[social,2]=(z[social,2]+z[social,3])/2
    cue[social,3]=z[social,0]
    cue=np.c_[cue,social.astype(float)]
    f=np.random.default_rng(s.SEED+1).permutation(len(a))%5
    return vals[g],cue,z[:,5:]-1,g,f[g],digest(a.index.tolist())


def bootstrap(z,seed):
    rng=np.random.default_rng(seed)
    return np.vstack([z[rng.integers(len(z),size=(20,len(z)))].mean(axis=1) for _ in range(100)])


def trial():
    files=s.sources()
    samples,f,split=bfas(files)
    x,c,y,g,folds,ids=diary(files)
    rows=[]
    for halo in (True,False):
        # Each named BFAS score contributes once.
        parts=[]
        for k in (f,split):
            parts.append(np.average([cv((*z,k),halo) for z in samples],axis=0,weights=[2,2,2,1]))
        diary_scores=(cv((x,c,y[:,0:1],g,folds),halo,True)+cv((x,c,y[:,1:2],g,folds),halo,True))/2
        scores=[*parts,diary_scores]
        draws=[bootstrap(v,s.SEED+2+int(i==2)) for i,v in enumerate(scores)]
        means=[v.mean(0) for v in scores]
        for collection in (means,draws):
            collection.append((collection[0]+collection[1]+2*collection[2])/4)
        for name,a,b in zip(('BFAS 10-fold','BFAS transfer','0057','joint'),means,draws):
            for j,model in enumerate(['AB-A','B-A','C-A','D-A','D-C']):
                val=a[j] if j<4 else a[3]-a[2]
                series=b[:,j] if j<4 else b[:,3]-b[:,2]
                lo,hi=np.quantile(series,[.025,.975])
                rows.append(dict(component=name,halo=halo,model=model,estimate=float(val),lower=float(lo),upper=float(hi)))
        if halo:
            joint=means[-1][2]
            values=draws[-1][:,2]
    lo,hi=np.quantile(values,[.025,.975])
    primary=dict(lead=s.KEY,solver='primary',kind='iterative',status='estimated',people=2351,groups=2351,
                 membership=digest([ids,205,501,len(g)]),fold_hash=digest([f.tolist(),split.tolist(),folds.tolist()]),
                 requirements=True,estimate=float(joint),draws=values.tolist(),tail=int((values<=0).sum()),
                 lower=float(lo),upper=float(hi))
    return primary,rows+sapa(files)


def fixture(u):
    b,d=s.artificial()
    a,x=fold(*b,0,True)
    p,z=fold(*d,0,True,True)
    require(x[:,2].mean()>0 and np.isfinite(z).all(),'Trait plant')
    altered=list(b)
    altered[2]=b[2].copy()
    altered[2][0]+=77
    np.testing.assert_allclose(fold(*altered,0,True)[1][1:],x[1:])
    return dict(people=len(a),mixed=len(p),known=True,signature=np.round(np.r_[x[:,2],z[:,2]],7).tolist())


def assemble(u,d,token,replay=False):
    return s.assemble(u,d,token,replay,'primary',trial)


def split_gain(x,y,fold):
    # Planned missing items are centered in training. Give both arms the ten availability flags.
    def train(train,test):
        med=np.nanmean(x[train],axis=0)
        require(np.isfinite(med).all(),'Absent facet')
        scores=np.where(np.isnan(x),0.,x-med)
        nuisance=np.column_stack([np.ones(len(y)),np.isnan(x).astype(float)])
        out=[]
        for arm in (scores[:,:5]+scores[:,5:],scores):
            left=m.scale(arm,train)
            mu,z,coef=cal.candidate(nuisance,left,left[:,:0],train,y[:,None])
            out.append(mu[test]+z[test]@coef[:,:,0].T)
        return out
    values=np.empty(len(y))
    for k in range(10):
        h=fold==k
        t=~h
        loss=np.zeros((2,6))
        for inner in range(3):
            v=t&(fold%3==inner)
            for i,pred in enumerate(train(t&~v,v)):
                loss[i]+=np.square(pred-y[v,None]).sum(axis=0)
        a,c=train(t,h)
        ia,ic=[np.flatnonzero(np.isclose(l,l.min(),rtol=1e-11,atol=1e-10))[0] for l in loss]
        var=loss[0,ia]/t.sum()
        require(var>1e-12,'Constant endpoint')
        values[h]=.5*((a[:,ia]-y[h])**2-(c[:,ic]-y[h])**2)/var
    return values


def sapa(files):
    require(filehash(files[8])==filehash(files[9]),'SAPA item dictionary')
    key=pd.read_csv(files[5],index_col=0,encoding='latin1')[['BFAS'+k for k in s.SAPA]]
    require(len(key)==696 and key.index.is_unique and key.abs().sum().eq(10).all()
            and key.isin([-1,0,1]).all().all() and key.abs().sum(1).le(1).all(),'SAPA key')
    items=key.loc[key.abs().sum(1)>0]
    out=[]
    for i,p in enumerate(files[6:8]):
        frame=pd.read_csv(p,encoding='latin1',usecols=['RID',*items.index,*s.ENDS],low_memory=False)
        require(len(frame)==frame.RID.nunique()==[23679,54855][i],'SAPA count')
        t=frame[items.index].to_numpy(float)
        require((np.isnan(t)|np.isin(t,np.arange(1,7))).all(),'SAPA value')
        denom=np.isfinite(t).astype(float)@items.abs().to_numpy(float)
        num=np.nan_to_num(t-3.5)@items.to_numpy(float)
        x=np.divide(num,denom,out=np.full_like(num,np.nan),where=denom>0)
        for j,name in enumerate(s.ENDS):
            target=frame[name].map(s.response(j))
            require(target.isna().equals(frame[name].isna()),'Unmapped SAPA factor')
            keep=(target.notna().to_numpy()&np.isfinite(x).any(1))
            n=int(keep.sum())
            require(n>=110,'SAPA coverage')
            seed=s.SEED+100+i*10+j
            fold=np.random.default_rng(seed).permutation(n)%10
            a=split_gain(x[keep],target.to_numpy(float)[keep],fold)
            lo,hi=np.quantile(bootstrap(a[:,None],seed+200),[.025,.975])
            out.append(dict(component=s.SOURCES[i]+' '+name,model='10-5',people=n,
                            estimate=float(a.mean()),lower=float(lo),upper=float(hi)))
    return out
