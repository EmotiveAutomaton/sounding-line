"""NS. Fixed predictors, independent targets, signed controls and sham splits.
DESIGN CHECK (2026-12-30)
Lessons read: LESSONS §§2–5 and CONTROLS §6.
Under the null leakage or polarity errors inflate calls. Under a planted
alternative a weak, missigned or over-shrunk instrument loses recovery.
Require both nulls <=10/200 and sum <=18, nondecreasing recovery and the
registered middle minimum. Incomplete, nonfinite or other failures hold
this arm. No human admission from an engineering test.
"""
import numpy as np
from scipy.stats import t as student
from . import week21_bank as bank
from .week21_run import need,LOCAL,sha
from .week20_eiv import weights

FILES=bank.FILES+['week20_eiv.py','week20_items.py','week20_matrix.py']
PEAK=4
HUMAN=False
NAMES='compassion politeness industriousness orderliness assertiveness enthusiasm intellect openness volatility withdrawal'.split()
DOSES=(.15,.25,.35)

def parent(k):
    return 'bind-'+k if k in ('life','bri') else 'bind-model-repair1'

def review(args):
    k=args[0]
    need(k in ('tzjgat','bri','life','sun','c2b','c2'),'NS source')
    q=bank.receipt(parent(k))['checks'][k]
    p=bank.verify_product(parent(k),k+'.npz')
    return dict(**bank.review_slice(args),mask=sha(p),bind=sha(LOCAL/parent(k)/'BLOCK_DONE.json'),
                history_screen=q['frame']['floor'],eligibility='control only')

def layout(k):
    with np.load(bank.verify_product(parent(k),k+'.npz'),allow_pickle=False) as src:
        mask=src['mask'];sg=src['sign'].ravel()
        if 'aspects' in src:
            ix=np.array([NAMES.index(v) for v in src['aspects']])
            obs=mask[:,len(ix):];mask=mask[:,:len(ix)]
            if k=='tzjgat':
                # Hold alternate items inside each sign-by-aspect stratum.
                target=np.zeros(len(ix),bool)
                for a in range(10):
                    for sign in [-1,1]:
                        jj=np.flatnonzero((ix==a)&(sg==sign))
                        target[jj[1::2]]=True
                held=np.column_stack([mask[:,target&(ix==a)].any(1) for a in range(10)])
                obs=held[:,0::2]&held[:,1::2]
                mask,ix,sg=mask[:,~target],ix[~target],sg[~target]
            folds=bank.rng('NS','split',k).permutation(len(mask))%5
        else:
            obs=src['y'];folds=src['folds']
            ix=np.repeat(np.arange(10),10) if len(sg) else None
    return mask,sg,ix,obs,folds

def basis(ix,sg):
    n=len(ix)
    labels=ix//2
    side=1.-2.*(ix%2)
    err=np.where(side>0,.70,1.15)
    dom=np.eye(5)[labels]
    # Match precision in the split and unsplit arms. The reference error
    # variances are fixed by design, never estimated from held responses.
    broad=dom/(err**2)[:,None]
    broad/=broad.sum(0)
    return labels,side,err,broad

def shams(ix,sg):
    labels,side,err,broad=basis(ix,sg)
    r=bank.rng('NS','sham-v1',len(sg))
    cols=[]
    for rep in range(51):
        sign=side.copy()
        if rep:
            for j in range(5):
                for key in (-1,1):
                    sub=(labels==j)&(sg==key)
                    sign[sub]=r.permutation(side[sub])
        h=broad*sign[:,None]
        # Remove the broad common mode within the same item roster.
        h-=broad*h.sum(0)
        h/=np.abs(h).sum(0)
        cols.append(h)
    return np.column_stack(cols)

def draw(ref,r,rotated):
    mask,sg,ix,obs,folds=ref;n=len(mask)
    d=r.normal(size=(n,5));u=r.normal(size=(n,5))
    common=r.normal(size=(n,1));halo=r.normal(size=(n,1))
    if ix is None:
        a=np.repeat(d,2,axis=1)+.55*np.repeat(u,2,axis=1)*np.tile([1,-1],5)
        a+=.35*common+r.normal(size=a.shape)*np.tile([.7,1.15],5)
        a+=halo*r.uniform(-.30,.30,size=(1,10))
        x=np.column_stack((a,d+.80*r.normal(size=d.shape)+.2*halo))
    else:
        labels,side,err,_=basis(ix,sg)
        raw=(d[:,labels]+.55*u[:,labels]*side)*sg+.35*common+r.normal(size=mask.shape)*err
        # Halo is added AFTER key application and can load in either direction.
        x=raw*sg+halo*r.uniform(-.30,.30,size=(1,len(sg)))
    indexes=np.arange(obs.shape[1])%5
    y=.65*d[:,indexes]+.35*common+halo*r.uniform(-.35,.35,size=(1,len(indexes)))+r.normal(size=obs.shape)
    if rotated:
        theta=.63
        social=u[:,[0,2]]@np.array([[np.cos(theta),np.sin(theta)],[-np.sin(theta),np.cos(theta)]])
        y+=.32*social[:,np.arange(obs.shape[1])%2]
    # The same criterion noise, predictors and orthogonal factors serve
    # all three doses. Plant only on the three non-social contrasts.
    plant=u[:,np.array([1,3,4])[np.arange(obs.shape[1])%3]]
    return x,y,plant

def gramfit(a,b,penalty):
    return np.linalg.solve(a+np.diag(penalty),b)

def parts(x,ref,sham):
    mask,sg,ix,obs,folds=ref
    if ix is None:
        return None
    _,_,_,broad=basis(ix,sg)
    x=np.where(mask,x,0.)
    coverage=mask@broad
    base=x@broad/np.maximum(coverage,.01)
    key_mean=(x@sg)/np.maximum(mask.sum(1),1)
    delta=(x@sham).reshape(len(x),51,5)
    delta/=np.maximum(coverage[:,None,:],.01)
    return np.column_stack((np.ones(len(x)),base,key_mean)),delta

def panels(x,ys,ref,sham):
    mask,sg,ix,obs,folds=ref
    # One pooled criterion direction with equal weight per observed
    # endpoint. Missing cells do not acquire a synthetic zero response.
    count=obs.sum(1);ok=(count>0)&mask.any(1)
    Y=np.column_stack([(np.where(obs,y,0.)).sum(1)/np.maximum(count,1) for y in ys])
    Y=Y*np.sqrt(np.maximum(count[:,None],1))
    n=len(Y);loss=np.zeros((n,Y.shape[1],53))
    fixed=parts(x,ref,sham)
    for h in range(5):
        tr=np.flatnonzero(ok&(folds!=h));te=np.flatnonzero(ok&(folds==h))
        need(len(te)>0 and len(tr)>20,'Fold size')
        if ix is None:
            broad=[];diff=[]
            for j in range(5):
                z=x[:,[2*j,2*j+1,j+10]]
                cov=np.cov(z[tr].T);w,_=weights(cov)
                broad.append(z@w)
                diff.append((z[:,0]/np.sqrt(cov[0,0])-z[:,1]/np.sqrt(cov[1,1]))*.5)
            base=np.column_stack([np.ones(n),*broad])
            delta=np.column_stack(diff)
            # This cohort has no original signed item roster. Fit the
            # available aspect comparison and never claim an item sham.
            all_delta=delta[:,None,:]
        else:base,all_delta=fixed
        t=base[tr];y=Y[tr];n0=t.shape[1]
        penalty=np.r_[0.,np.full(n0-1,.01*len(t))]
        cross=t.T@t;xy=t.T@y
        beta=gramfit(cross,xy,penalty)
        var=((t@beta-y)**2).mean(0)
        need(np.min(var)>1e-12,'Residual variance')
        loss[te,:,0]=(Y[te]-base[te]@beta)**2
        # B spans only the two social differences. A training-only
        # orthogonal rotation preserves its prediction space.
        social=all_delta[:,0,[0,2]]
        _,rot=np.linalg.eigh(np.cov(social[tr].T))
        B=np.column_stack((base,social@rot))
        coef=gramfit(B[tr].T@B[tr],B[tr].T@y,np.r_[penalty,.05*len(t),.05*len(t)])
        loss[te,:,1]=(Y[te]-B[te]@coef)**2
        # Batched F'F and F'Y. Each sham has the same ridge penalties,
        # masks and held people. No refit per dose or response column.
        A=all_delta[tr].transpose(1,0,2).copy()
        D=A.transpose(0,2,1);xy2=D@y;xx2=D@A;xt=D@t
        left=np.empty((len(D),n0+5,n0+5))
        left[:,:n0,:n0]=cross+np.diag(penalty)
        left[:,n0:,n0:]=xx2+np.eye(5)*(.05*len(t))
        left[:,n0:,:n0]=xt;left[:,:n0,n0:]=xt.transpose(0,2,1)
        coef=np.linalg.solve(left,np.concatenate((np.broadcast_to(xy,(len(D),*xy.shape)),xy2),axis=1))
        pred=base[te]@coef[:,:n0]+all_delta[te].transpose(1,0,2)@coef[:,n0:]
        loss[te,:,2:2+len(D)]=(Y[te,:,None]-pred.transpose(1,2,0))**2
        loss[te]/=2.*var[:,None]
    v=loss[ok]
    need(np.isfinite(v).all(),'Numeric error')
    return v

def null_alarm(v,rival):
    # Count significant movements in either direction on the prespecified
    # comparator, even if a sham or the second comparator vetoes the claim.
    gain=v[:,0,rival]-v[:,0,2]
    need(np.isfinite(gain).all() and gain.std(ddof=1)>1e-12,'Flat halo')
    return abs(gain.mean())*np.sqrt(len(gain))/gain.std(ddof=1)>student.ppf(.975,len(gain)-1)

def calls(v,sham_required=True):
    delta=v[:,:,:2]-v[:,:,2:3]
    avg=delta.mean(0);std=delta.std(0,ddof=1)
    need((std>0).all(),'Degenerate delta')
    significant=avg*np.sqrt(len(v))/std>student.ppf(.975,len(v)-1)
    # Direction of divergence is unrestricted (two-sided X to Y).
    # The nested models must improve on held people for a split call.
    # Negative log gains favor the comparator, never a split.
    rank=1+np.sum(v[:,:,3:].mean(0)<=v[:,:,2,None].mean(0),axis=1)
    return significant.all(1)&(rank==1 if sham_required else True)

def fixture():
    n=85;ix=np.repeat(np.arange(10),6);sign=np.tile([1,-1],30)
    ref=(np.ones((n,60),bool),sign,ix,np.ones((n,2),bool),np.arange(n)%5)
    x,y,t=draw(ref,bank.rng('ns-fixture'),False)
    m=shams(ix,sign)
    need(m.shape==(60,255) and abs(m.sum(0)).max()<1e-10,'Balanced splits')
    a=panels(x,[y,y+.25*t,y+.35*t],ref,m)
    b=panels(x,[-y],ref,m)
    f=np.column_stack((np.ones(n),x[:,:8]))
    ridge=np.r_[0.,np.ones(8)]
    refbeta=np.linalg.lstsq(np.vstack((f,np.diag(ridge))),np.vstack((y,np.zeros((9,2)))),rcond=None)[0]
    signed=np.zeros((80,1,3));signed[:,0,0]=np.arange(80)
    return bool(null_alarm(signed,0) and null_alarm(-signed,0) and abs(gramfit(f.T@f,f.T@y,ridge)-refbeta).max()<1.e-9
                and abs(a[:,0]-b[:,0]).max()<1.e-9
                and np.array_equal(calls(a[:,:1]),calls(b))
                and np.allclose(((y+.35*t)-(y+.15*t))/.20,t))

def execute(d,rec):
    k=rec['args'][0];ref=layout(k)
    sham=shams(ref[2],ref[1]) if k!='c2' else None
    def panel(i):
        x,y,_=draw(ref,bank.rng('NS',k,i,'broad'),False)
        a=null_alarm(panels(x,[y],ref,sham),0)
        x,y,t=draw(ref,bank.rng('NS',k,i,'rotation'),True)
        loss=panels(x,[y]+[y+q*t for q in DOSES],ref,sham)
        b=null_alarm(loss,1)
        alt=calls(loss[:,1:],k!='c2')
        return [a,b,*alt]
    res=bank.run(d,rec,panel,170 if k=='c2b' else 180,DOSES)
    res['item_shams']=k!='c2'
    res['human_ready']=False
    return res
