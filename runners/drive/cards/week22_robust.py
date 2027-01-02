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
from . import week22_model as m,week22_stats as st
from .week22_model import TEST,DOSES,statistic
from .week22_contest import aspects,matrices,cv,decide
from .week22_voice import SPEECH,BURST,POSITIVE,features,volume,boundary,compare
from .week22_boredom import evaluate
from .week22_leak import matrices as leak_matrices,detect,continuous_influence
from .week22_bank import rng,need

def perturb(z,r):
    # Heavy-tailed additional measurement noise and an asymmetric recording scale.
    return np.digitize(z+r.standard_t(4,z.shape)*.18,[-1.65,-.8,-.12,.74]).astype(float)-2

def ordinal(k,index,ref,plans):
    mask,sign,ix,obs,folds=ref
    r=rng('OS',k,'panel',index)
    n=len(mask)
    d=r.normal(size=(n,5))
    u=r.normal(size=(n,5))
    style=r.normal(size=(n,1))
    halo=r.normal(size=(n,1))
    side=1.-2*(ix%2)
    # Generate after keying. Acquiescence is pre-key. Halo is post-key.
    x=d[:,ix//2]+.55*u[:,ix//2]*side+.35*style*sign
    x+=r.normal(size=mask.shape)*np.where(side>0,.7,1.15)+halo*r.uniform(-.30,.30,(1,len(ix)))
    j=np.arange(obs.shape[1])
    y=.65*d[:,j%5]+.35*style+halo*r.uniform(-.35,.35,(1,len(j)))+r.normal(size=obs.shape)
    c,s=np.cos(.63),np.sin(.63)
    rot=u[:,[0,2]]@np.array([[c,s],[-s,c]])
    social=y+.32*rot[:,j%2]
    plant=u[:,np.array(TEST)[j%3]]
    ys=np.stack([y,social,*[social+t*plant for t in DOSES]],axis=1)
    t=rng('ordinal',k,index)
    x=perturb(x,t)
    ys=perturb(ys,t)
    if index>=1400:
        mask=mask&(t.random(mask.shape)>.06)
        obs=obs&(t.random(obs.shape)>.05)
        ref=mask,sign,ix,obs,folds
    return statistic(x,ys,ref,plans)
def identification(k,ref,i):
    mask,sg,ix,observed,folds=ref
    r=rng('OS','head-to-head',k,i)
    n=len(mask)
    domains=r.normal(size=(n,5))
    sisters=r.normal(size=(n,5))
    contrast=np.tile([1.,-1.],5)
    latent=np.repeat(domains,2,axis=1)+.55*np.repeat(sisters,2,axis=1)*contrast
    style=r.normal(size=n)
    halo=r.normal(size=(n,1))
    x=latent[:,ix]+.35*style[:,None]*sg+r.normal(size=mask.shape)*np.where(contrast[ix]>0,.70,1.15)
    x+=halo*r.uniform(-.30,.30,(1,len(ix)))
    t=rng('hinge-skew',i)
    x=perturb(x,t)
    if i>=1400:
        mask=mask&(t.random(mask.shape)>.06)
        observed=observed&(t.random(observed.shape)>.05)
    a,acq,ok=aspects(x,mask,ix,sg)
    floor=None
    if k=='life':
        # Conditioning field is never its own target. Three synthetic categories,
        # two predeclared indicators and an unclassified reference.
        jobs=r.choice(3,n,p=[.25,.55,.20])
        floor=np.column_stack([jobs==0,jobs==1]).astype(float)
        ok&=observed[:,3]
        obs=observed[:,[0,1,2,6,7]]
    else:obs=observed.copy()
    obs=obs&ok[:,None]
    base,blocks=matrices(a,acq,floor)
    j=np.arange(obs.shape[1])
    y=.65*domains[:,j%5]+.35*style[:,None]+halo*r.uniform(-.35,.35,(1,len(j)))+r.normal(size=obs.shape)
    rotated=y+.32*sisters[:,[0,2]][:,j%2]
    # Construct each mechanism on the latent aspects, not its noisy proxy.
    _,effects=matrices(latent,style,floor)
    weights=r.choice([-1.,1.],(10,len(j)))/np.sqrt(10)
    ys=[]
    for cols in effects:
        u=cols@weights
        ys.append(rotated+.35*(u-u.mean(0))/np.maximum(u.std(0),1.e-8))
    scores=cv(base,blocks,perturb(np.stack([y,rotated,*ys],1),t),obs,folds)
    return decide(scores)
def continuous(key,index,g,folds,dt,treat):
    r=rng('OT',key,index)
    n=len(g)
    low=treat if treat is not None else r.uniform(-1.,1.,n)
    prior=r.uniform(-1.,1.,n)
    x,d=leak_matrices(prior,low,dt)
    u=.07*r.normal(size=g.max()+1)[g]
    base=u+.17*low+.14*(x[:,1]+x[:,2])+.09*np.exp(-dt/180)
    if np.ptp(dt)>0:base+=.06*np.exp(-dt/180)*low
    noise=r.standard_t(5,n)*np.sqrt(.6)
    v=noise*np.exp(.5*(.16*abs(prior)+.24*low))
    yy=np.stack([base+v+.30*x[:,-1],base+v,base+v+.30*(x[:,-1]+x[:,-2])],axis=1)
    if index>=1400:
        take=r.random(n)>.05
        x,d,g,folds,yy=x[take],d[take],g[take],folds[take],yy[take]
    return detect(continuous_influence(g,folds,x,d,yy))
def artificial_voice(i,arm):
    r=rng('OW',arm,i)
    out=[{} for _ in range(3)]
    sources={**SPEECH,**BURST} if arm=='volume' else POSITIVE
    for k,(N,n) in sources.items():
        g,j,x=features(N,n,r)
        x+=.16*r.standard_t(4,x.shape)
        if i>=1400:
            use=r.random(len(g))>.04
            x,j,g=x[use],j[use],g[use]
        f=st.folds(g,k)
        # A recording-wide gain or colour shift is constant within speaker.
        shift=np.where(g[:,None]%2,1.,-1.)*np.array([3.,0.,.7,0.,0.,0.])
        for world in range(3):
            raw=x.copy()
            if world:raw+=shift
            if arm=='volume':
                raw[j>=2,0]+=1.2
                if world==2:
                    raw[j==1]+=np.array([1.6,.5,-1.,.6,.5,.3] if k in BURST else [-.25,.1,.1,.1,.1,.2])
                elif world==1:
                    raw[j==1,0]+=.25
                out[world][k]=volume(g,f,raw,j)
            else:
                raw[j==1,1]+=.95
                raw[j>=2,1]+=.95
                if world==2:
                    raw[j==3,2]+=1.7
                out[world][k]=boundary(g,f,raw,j)
    if arm=='volume':
        return [compare([v[k] for k in BURST],[v[k] for k in SPEECH]) for v in out]
    return [bool(np.all(st.ztest(v['ravdess']))) for v in out] + [
        bool(np.all(st.ztest(v[k]))) for k in BURST for v in out]
def floor(i):
    r=rng('OU',i)
    g=np.arange(6392)%52
    side=(np.arange(len(g))//52)%2
    f=st.folds(g,'OU')
    calm=r.uniform(size=len(g))
    q=np.array([np.quantile(calm[g==k],.75) for k in range(52)])
    negatives=np.maximum(0,r.uniform(-.8,.2,(len(g),4)))
    quiet=(calm>=q[g])&(negatives.max(1)==0)
    stress=np.where(quiet,0.,r.uniform(size=len(g)))
    play=r.uniform(size=len(g))
    floor=r.uniform(.28,.40,52)[g]
    seek=np.where(quiet,floor,r.uniform(-.2,.60,len(g)))
    seek=np.clip(seek+r.normal(0,.016,len(g)),0,1)
    drought=np.maximum(0,floor-seek)
    y=.06+.29*stress+1.45*drought
    noise=.035*r.standard_t(5,(2,len(g),3))*np.sqrt(.6)
    channel=r.uniform(-.31,.31,len(g))
    z=np.column_stack([.05+.33*stress+.30*(1-play),y+channel,y])
    a,c=np.clip(z+noise,0,1)
    a,c=np.round(a*20)/20,np.round(c*20)/20
    if i>=1400:
        use=r.random(len(g))>.04
        g,f,side,seek,play,stress,quiet,a,c=[v[use] for v in (g,f,side,seek,play,stress,quiet,a,c)]
    flag=evaluate(g,f,side,seek,play,stress,quiet,a,c)
    # Pure scale-use null with no tonic rest level. Stress response style
    # changes the measured zero, independently of boredom.
    bias=r.uniform(0,.16,52)[g]
    low=np.where(quiet,bias,seek)
    flag[0]=evaluate(g,f,side,low,play,stress,quiet,a[:,:1],c[:,:1])[0]
    return flag
