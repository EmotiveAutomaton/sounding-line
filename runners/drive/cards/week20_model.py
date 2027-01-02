"""Stage 15 Week 20, amendments MX through NC.
DESIGN CHECK (2026-12-29)
Lessons read: LESSONS §§2, 3, 4 and 5, CONTROLS §6.
Under the null, leakage inflates calls. Under a planted alternative missing
support and reversed keys suppress recovery. Refuse mismatched provenance,
unsafe atoms and unverified clocks. Hold a failed arm, keep its siblings.
A qualified control only admits its own next step, never a release.
"""
from .week20_controls import *
from .week20_controls import fixture as check
from .week20_eiv import weights,FILES as EIV
from .week20_items import precision,pair
FILES=FILES+EIV+['week20_eiv.py','../../../docs/design/stage-15/week20/CONTROL_RULES.md']
PEAK=2
HUMAN=False
DOSES=(.12,.20,.32)
def review(args):
    k=args[0]
    need(k in ('c2b','sun','c2') and args in [[k],[k,'mx-'+k]],'Arm')
    if k=='c2':need(completed('factor01')['failed']==0,'Indicator')
    return dict(bind=admissible(k),mask=completed('model-h1')['checks']['mask'])
def layout(k,digest):
    p=LOCAL/'model-h1/work/masks.npz'
    need(sha(p)==digest,'Reference mask')
    with np.load(p,allow_pickle=False)as z:
        if k=='c2b':
            mask=z['selfw1'][np.argsort(z['selfw1_ix'])]
            sign=z['selfw1_sign']
            # One longitudinal row per target, never let later item answers
            # predict an earlier endpoint. Future criterion is presence-weighted.
            y=np.zeros((259,2),bool)
            for w in ('selfw2','selfw3','selfw4'):y[z[w+'_ix']]|=z[w+'_y']
            cohort=np.zeros(len(y),int)
        elif k=='sun':
            mask=z[k];sign=z[k+'_sign'];y=z[k+'_y'][:,:7]
            cohort=(np.arange(len(y))>=205).astype(int)
        else:
            mask=np.vstack([z[t][:,:15]for t in ['Prolific','REP']])
            sign=None
            y=np.vstack([z[t+'_y']for t in ['Prolific','REP']])
            cohort=(np.arange(len(y))>=377).astype(int)
    valid=y.any(1)&(mask.all(1) if k=='c2' else (mask.reshape(-1,5,20).sum(2)>0).all(1))
    ids=np.flatnonzero(valid)
    need(history(range(len(y)),[],[set(ids)]),'Actual joint coverage')
    folds=cohort.copy()
    for i in np.unique(cohort):
        ix=np.flatnonzero(cohort==i);folds[ix]=np.arange(len(ix))%5
    return (mask[valid],None if sign is None else sign.reshape(5,20),y[valid],cohort[valid],folds[valid],ids)
def features(x,mask,sign,tr):
    n=len(x)
    if sign is not None:
        base=np.zeros((n,10));s=np.zeros((n,5))
        for j in range(5):
            t=slice(20*j,20*(j+1));a=x[:,t];ok=mask[:,t]
            w=precision(a[tr],ok[tr],sign[j])
            base[:,j],base[:,j+5],s[:,j]=pair(np.where(ok,a,0.),ok,sign[j],w)
    else:
        base=np.zeros((n,5));s=np.zeros((n,5))
        for j in range(5):
            a=x[:,[2*j,2*j+1,10+j]]
            # Use training means and covariance. All three indicators
            # must be concordant. A nonpositive covariance fails closed.
            v=a-a[tr].mean(0);cov=np.cov(v[tr].T)
            w,_=weights(cov)
            base[:,j]=v@w
            s[:,j]=v[:,0]/np.sqrt(cov[0,0])-v[:,1]/np.sqrt(cov[1,1])
    def scale(a):
        return (a-a[tr].mean(0))/a[tr].std(0).clip(min=1.e-8)
    base=scale(base)
    s=scale(s)
    r=s-base@np.linalg.lstsq(base[tr],s[tr],rcond=1.e-10)[0]
    need(np.max(abs(base[tr].T@r[tr]))/len(base[tr])<1.e-8,'Confounding')
    return base,scale(r)
LAMBDA=np.array([.01,.1,1.])
def predictions(x,mask,sign,y,obs,tr,te,level=1.):
    a,b=features(x,mask,sign,tr)
    # Per-criterion missingness and training intercept. Scale coefficients
    # back to the original units before computing validation errors.
    out=np.empty((len(te),y.shape[1],12))
    for group in np.unique(obs.T,axis=0):
        js=np.flatnonzero((obs.T==group).all(1))
        t=tr[group[tr]]
        need(len(t)>20,'Insufficient endpoint support')
        z=y[:,js];mu=z[t].mean(0);q=z[t]-mu
        f=np.c_[a,b];f-=f[t].mean(0)
        n=a.shape[1]
        m=f[t].T@f[t]/len(t);v=f[t].T@q/len(t)
        p=np.repeat(LAMBDA[:,None],n,axis=1)
        h=np.column_stack([np.repeat(p,len(p),axis=0),np.tile(LAMBDA,3)[:,None]*np.ones((1,5))])
        for sl,ridge,dim in [(slice(0,3),p,n),(slice(3,None),h,n+5)]:
            mats=m[None,:dim,:dim]+level*np.eye(dim)[None]*ridge[:,:,None]
            coefs=np.linalg.solve(mats,np.broadcast_to(v[:dim],(len(ridge),dim,len(js))))
            out[:,js,sl]=np.transpose(f[te,:dim]@coefs,(1,2,0))+mu[None,:,None]
    return out
def oof(x,y,geometry,level=1.):
    mask,sign,obs,cohort,folds,_=geometry
    n=len(y);loss=np.zeros_like(y,dtype=float)
    # Four intact validation folds within every outer split, independent
    # train-only features, separate positive ridge penalties for the blocks.
    for hold in range(5):
        ix=np.flatnonzero(folds!=hold);it=np.flatnonzero(folds==hold)
        sq=np.zeros((y.shape[1],12))
        for inner in range(5):
            if inner==hold:continue
            t=ix[folds[ix]!=inner];v=ix[folds[ix]==inner]
            q=predictions(x,mask,sign,y,obs,t,v,level)
            sq+=np.where(obs[v,:,None],(q-y[v,:,None])**2,0.).sum(0)
        a=sq[:,:3].argmin(1);b=3+sq[:,3:].argmin(1)
        col=np.arange(y.shape[1])
        variance=sq[col,a]/obs[ix].sum(0)
        need((variance>1e-12).all(),'Variance')
        p=predictions(x,mask,sign,y,obs,ix,it,level)
        loss[it]=np.where(obs[it],((p[:,col,a]-y[it])**2-(p[:,col,b]-y[it])**2)/(2*variance),0.)
    return loss.sum(1)/obs.sum(1)
def world(r,g,halo=False):
    m,sign,obs,c,folds,ix=g
    n,w=obs.shape
    s=r.normal(size=(n,1))
    if halo:
        h=r.normal(size=(n,1))+.35*c[:,None]
        z=.75*h+.45*r.normal(size=(n,5))
        target=.65*h+.35*s
    else:
        z=r.normal(size=(n,5))
        target=.65*z[:,np.arange(w)%5]+.35*s
    y=target+r.normal(size=(n,w))
    u=r.normal(size=(n,5))
    if sign is None:
        x=np.column_stack((np.repeat(z,2,axis=1)+.25*s+np.tile([.7,1.15],5)*r.normal(size=(n,10)),
                          z+.8*r.normal(size=(n,5))))
        if halo:x[:,:10]+=.2*s*r.normal(size=(1,10))
        divergence=np.column_stack([np.repeat(u,2,axis=1)*np.tile([1.,-1.],5),np.zeros((n,5))])
    else:
        key=sign.reshape(-1)
        nu=np.tile(np.repeat([.7,1.15],10),5)
        x=np.repeat(z,20,axis=1)*key+.35*s+nu*r.normal(size=(n,100))
        if halo:x+=s*r.uniform(-.3,.3,size=(1,100))
        divergence=np.repeat(u,20,axis=1)*key*np.tile(np.repeat([1.,-1.],10),5)
    return x,y,divergence,u[:,np.arange(w)%5]
def fixture():
    r=rng('mx fixture');n=132
    g=(np.ones((n,100),bool),np.tile([1.,-1.],(5,10)),np.ones((n,2),bool),
        np.zeros(n),np.arange(n)%5,np.arange(n))
    x,y,dx,dy=world(r,g)
    obs=g[2];t=np.arange(100);v=np.arange(100,n)
    a=predictions(x,*g[:2],y,obs,t,v)
    y[v]+=1.e4
    b=predictions(x,*g[:2],y,obs,t,v)
    return bool(check() and a.shape==(32,2,12) and np.array_equal(a,b) and np.isfinite(a).all())
def execute(d,rec):
    k=rec['args'][0];g=layout(k,rec['parameters']['mask'])
    def panel(i):
        def call(x,y):return compare(oof(x,y,g),.01)
        x,y,_,_=world(rng(k,i,'asymmetric'),g)
        v,h,_,_=world(rng(k,i,'halo'),g,True)
        a,b,s,t=world(rng(k,i,'dose'),g)
        return [call(x,y),call(v,h),*[call(a+dose*s,b+dose*t)for dose in DOSES]]
    return bank(d,k,panel,170 if k=='c2b'else 180,DOSES,start=rec['args'][1]if len(rec['args'])==2 else None)
