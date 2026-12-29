"""Week 19, MB–MG. Design check dated 28 December 2026.
Lessons 2, 3 and 5 and Controls 6. Leakage inflates null calls and noise hides
plants. Test constructed rivals and recoveries independently. Fail closed on
source drift, a missing condition or disagreement. No partial release.
"""
import numpy as np
import pandas as pd
from scipy.special import ive,logsumexp,gammaln
from .week19_run import read,need,freeze,now,sha,LOCAL,atomic,R
from . import week19_bind as b
from .week19_kernel import rng,test,summarize,folds
from .week19_cal import dependency
PEAK=3
HUMAN=False
FILES=b.FILES+['week19_kernel.py','week19_cal.py']
GRID=(3,6,10,12,15,20)

def review(args):
    src,=args
    need(src in ('c3','a2','bw','el','crema'),'Source')
    tag='model-rebind' if src=='bw' else 'voice-rebind'
    return dict(arm='DERIVE-1-'+src,bank=R['arms']['DERIVE-1-'+src],bind=dependency(tag,src))

def geometry(src):
    if src=='a2':
        p=b.one(src)
        headers=b.header(p)
        need(len(headers)==19,'Cue count')
        df=pd.read_csv(p,dtype={'speaker_token':str})
        group,persons=pd.factorize(df.speaker_token,sort=True)
        sel=df[headers[3:]].notna().all(axis=1).to_numpy()
        parity=np.frombuffer(b.path(b.manifests(src)[2]).read_bytes(),np.uint8)
        need(sel.sum()==31832 and len(group)==32090 and len(persons)==357,'A2 inventory')
        group=group[sel]
        side=parity[sel]
        dimension=16
    elif src=='c3':
        p=b.one(src,'wav_manifest')
        df=pd.read_csv(p,usecols=['speaker_token','intensity','sha256'])
        group,persons=pd.factorize(df.speaker_token,sort=True)
        need(len(persons)==11 and len(group)==df.sha256.nunique()==1085,'VIVAE')
        side=group
        dimension=16
    elif src=='bw':
        base=pd.read_csv(b.one('bw','baseline'),usecols=['ID'],dtype=str)
        ids=pd.Index(base.ID)
        need(len(ids)==337 and ids.is_unique,'Roster')
        wave=[]
        for t in range(7):
            columns=['emotions.daily_'+str(i+1) for i in range(18)]+['str.satis_'+str(i+1) for i in range(6)]
            d=pd.read_csv(b.one(src,'followup'+str(t+1)+' '),usecols=['ID']+columns,dtype={'ID':str})
            need(d.ID.is_unique and d.ID.isin(ids).all(),'Waves')
            wave.append(ids.get_indexer(d.ID[d[columns].notna().all(axis=1)]))
        group=np.concatenate(wave)
        persons=ids
        side=folds(len(ids),src)[group]
        dimension=18
    elif src=='el':
        p=b.one(src)
        columns=b.header(p)[3:]
        need(columns[0]=='Pride' and columns[-1]=='Anger' and 'Ofense' in columns,'Diary header')
        df=pd.read_csv(p,usecols=['id']+columns)
        group,persons=pd.factorize(df.id,sort=True)
        group=group[df[columns].notna().all(axis=1)]
        side=folds(len(persons),src)[group]
        dimension=len(columns)
    else:
        df=pd.read_csv(b.one(src,'finishedResponses'),usecols=['clipName','queryType'])
        need(set(df.queryType)=={1,2,3},'Query modes')
        clips=df.clipName.str.split('.').str[0]
        need(clips.nunique()==7404,'Clip census')
        who=clips.drop_duplicates().str.split('_').str[0]
        group,persons=pd.factorize(who,sort=True)
        need(len(persons)==91,'Actors')
        side=folds(len(persons),src)[group]
        # Six probabilities reside in a five-dimensional centered simplex.
        dimension=5
    need(group.min()==0 and len(np.unique(side))>=2,'Groups')
    return group,side,len(persons),dimension

def normalize(x):
    radius=np.linalg.norm(x,axis=1)
    return x/np.maximum(1.e-12,radius)[:,None],radius

def logc(d,k):
    v=d/2-1
    k=np.clip(k,1.e-4,250.)
    return v*np.log(k)-d/2*np.log(2*np.pi)-np.log(ive(v,k))-k

def sphere(d):
    return gammaln(d/2)-np.log(2)-d/2*np.log(np.pi)

def gaussian(train,x,rank):
    d=x.shape[1]
    val,Q=np.linalg.eigh(train.T@train/len(train))
    if rank<d:val[:-rank]=val[:-rank].mean()
    val=np.maximum(val,1.e-7)
    quad=((x@Q)**2)@(1/val)
    return sphere(d)-.5*np.log(val).sum()-.5*d*np.log(np.maximum(quad,1.e-14))

def fit(z,K,r):
    # Single normalized vMF mixture on the same sphere as the angular Gaussian.
    d=z.shape[1]
    centers=z[r.choice(len(z),K,replace=False)]
    kappa=float(d)
    for _ in range(9):
        score=(z@centers.T)*kappa
        m=np.exp(score-score.max(1,keepdims=True))
        m/=m.sum(1,keepdims=True)
        centers,norm=normalize(m.T@z)
        require_len=norm.min()
        need(require_len>1.e-12,'Empty ray')
        resultant=min(.998,norm.sum()/len(z))
        kappa=float(np.clip(resultant*(d-resultant**2)/(1-resultant**2),.1,250.))
    return centers,kappa

def density(x,model):
    c,k=model
    return logsumexp(k*x@c.T,axis=1)-np.log(len(c))+logc(x.shape[1],k)

def principal(a,b0):
    dim=a.shape[1]
    r=min(11,len(a),len(b0),dim-1)
    def basis(x):
        s,v=np.linalg.svd(x,full_matrices=False)[1:]
        need(s[r-1]>s[0]*1.e-9,'Rank')
        return v[:r].T
    p=basis(a); q=basis(b0)
    sine=np.linalg.svd(q-p@(p.T@q),compute_uv=False)
    return np.sqrt(max(0.,1.-float(np.mean(sine**2))))

def fixture():
    r=rng('sphere')
    x=normalize(r.normal(size=(90,16)))[0]
    need(abs(principal(x[:12],x[:12])-1.)<1.e-10,'Principal angle')
    need(np.max(np.abs(gaussian(np.eye(16),x,3)-sphere(16)))<1.e-9,'Reference measure')
    need(abs(logc(16,.0001)-sphere(16))<1.e-6,'vMF normalization')
    model=fit(x,6,r)
    z=normalize(x*r.uniform(.05,3,size=(len(x),1)))[0]
    return bool(np.max(abs(density(x,model)-density(z,model)))<1.e-10)

def average(y,g,n):
    return np.bincount(g,weights=y,minlength=n)/np.maximum(np.bincount(g,minlength=n),1)

def condition(g,n,x):
    return np.column_stack([average(col,g,n) for col in x.T])

def generate(geom,r,mode,dose):
    g,side,n,d=geom
    N=len(g)
    tissue=r.normal(size=(n,d))
    intensity=r.integers(0,4,N)
    axes=np.linalg.qr(r.normal(size=(d,d)))[0]
    scores=r.normal(size=(N,3))
    mix=r.dirichlet(np.repeat(.35,12),N)
    # Require positive weight on every ray, including the overlapping interior.
    mix=.06/12+.94*mix
    rays=normalize(r.normal(size=(12,d)))[0]
    rays=normalize(rays-rays.mean(0))[0]
    switch=mix.argmax(1)%6
    gain=.7+.20*intensity
    gaussian_noise=r.normal(size=(N,d))
    if mode=='isotropic':
        z=scores@axes[:3]+.45*gaussian_noise
    else:
        intensity_mix=.75+.16*intensity
        signal=normalize(mix@rays)[0]*np.sqrt(d)
        z=.4*scores@axes[:3]+.45*gaussian_noise+dose*intensity_mix[:,None]*signal
    raw=tissue[g]+gain[:,None]*z
    x,rad=normalize(raw-condition(g,n,raw)[g])
    if mode=='shuffle':
        src=np.lexsort((r.random(N),g))
        dest=np.argsort(g,kind='stable')
        intensity[dest]=intensity[src]
        switch[dest]=switch[src]
    return x,rad,intensity,switch

def evaluate(src,geom,r,mode,dose):
    g,side,n,d=geom
    x,rad,levels,cues=generate(geom,r,mode,dose)
    groups=np.unique(side)
    held=(1,) if src=='a2' else groups
    loss=np.zeros((len(x),len(GRID)))
    direction=np.zeros(len(g))
    sharp=np.zeros(len(g))
    live=np.zeros(len(g),bool)
    support=rad>1.e-10
    stability=[]
    # The 12-ray operator is fixed for control decisions. All other
    # settings remain paired sensitivity checks, with no test-set tuning.
    for fold in held:
        i=(side!=fold)&support
        j=(side==fold)&support
        a=x[i]; z=x[j]
        need(len(a)>40 and len(z)>0,'Fold support')
        live[j]=True
        base=gaussian(a,z,3)
        for column,K in enumerate(GRID):
            fitted=fit(a,K,r)
            pred=density(z,fitted)
            loss[j,column]=pred-np.maximum(base,gaussian(a,z,K))
            if K==12:
                c,kappa=fitted
                sharp[j]=np.max(z@c.T,axis=1)
                # Predict cue-conditioned test directions without using a test label.
                labels=cues[i]
                probs=np.exp(kappa*(a@c.T)-logsumexp(kappa*(a@c.T),axis=1)[:,None])
                membership=np.ones((6,K))
                np.add.at(membership,labels,probs)
                priors=membership/membership.sum(1,keepdims=True)
                direction[j]=logsumexp(kappa*z@c.T+np.log(priors[cues[j]]),axis=1)+logc(d,kappa)-pred
        if fold==held[0]:
            ids=r.permutation(np.unique(g[i]))
            t=np.isin(g[i],ids[::2])
            left=fit(a[t],12,r)[0]
            right=fit(a[~t],12,r)[0]
            stability.append(float(principal(left,right)))
    ids=np.arange(n)
    if src=='a2':ids=np.unique(g[side==1])
    gt=average(loss[:,GRID.index(12)],g,n)[ids]
    threshold=.015 if src in ('a2','c3','crema') else .020
    angular=test(gt) if gt.mean()>=threshold else 0.
    high=live&(levels==3)
    low=live&(levels==0)
    present=(np.bincount(g[high],minlength=n)>0)&(np.bincount(g[low],minlength=n)>0)
    def change(v):
        return test(((average(v[high],g[high],n)-average(v[low],g[low],n))*present)[ids])
    heat=min(change(sharp),change(rad))
    upstream=average(direction*live,g,n)[ids]
    switch_score=test(upstream) if upstream.mean()>=.01 else 0.
    if mode=='isotropic':score=max(angular,heat)
    elif mode=='shuffle':score=max(heat,switch_score)
    else:score=angular if stability[0]>=.8 else 0.
    return dict(stat=score,alignment=stability[0],grid=np.mean(loss[live],0).tolist(),
                heat=heat,switch=switch_score,conic=angular)

def execute(d,rec):
    a=rec['parameters'];src=rec['args'][0];arm=a['arm']
    geom=geometry(src)
    g,side,n,dim=geom
    freeze(d/'STRUCTURE.json',dict(n=n,records=len(g),dimensions=dim,folds=len(set(side)),grid=GRID))
    all_panels={}
    for panel in range(200):
        metrics=[]
        for name,dose in [('isotropic',0.),('shuffle',.4)]+[('plant',t)for t in a['bank']['doses']]:
            metrics.append(evaluate(src,geom,rng(arm,panel,name),name,dose))
        stats=[float(value['stat'])for value in metrics]
        need(np.all(np.isfinite(stats)),'Invalid control')
        freeze(d/'work'/f'{panel:04d}.json',dict(panel=panel,statistics=stats,diagnostics=metrics))
        all_panels[panel]=stats
        atomic(d/'STEP.json',dict(at=now(),source=arm,completed=panel+1))
    return dict(arm=arm,human_fold=False,release=False,structure=sha(d/'STRUCTURE.json'),
                panels={str(i):sha(d/'work'/f'{i:04d}.json') for i in range(200)},
                decision=summarize(all_panels,a['bank']))
