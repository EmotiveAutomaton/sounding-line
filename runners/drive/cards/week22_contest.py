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
from . import week22_bank as b,week22_model as m,week22_transfer as common
from .week22_bank import need,rng
HUMAN=False
PEAK=3
FILES=[*common.FILES,'week22_transfer.py']

def review(args):
    need(args in (['life'],['bri']),'Direct comparison')
    return dict(source=args[0],mask=m.review(args),doses=.35,stage=0,
                primary='mean paired log density across observed criteria per person',
                hypotheses=['M0','M1','M2','M3'],families=['A','C','E','O','N'],
                gate='both M0 nulls, identify each of M1, M2 and M3 above all rivals')

def matrices(a,style,floor=None):
    # Each domain contributes a pair of columns to each model above M0.
    # All candidates share the same two-dimensional social span.
    high,low=a[:,::2],a[:,1::2]
    broad=(high+low)/2
    split=(high-low)/2
    social=split[:,[0,2]]@np.array([[.8,.6],[-.6,.8]])
    base=np.column_stack([np.ones(len(a)),broad,style,social])
    if floor is not None:
        base=np.column_stack([base,floor])
    m1=[];m2=[];m3=[]
    for j in range(5):
        arrow=np.column_stack([high[:,j]*low[:,j],low[:,j]*broad[:,(j+1)%5]])
        if floor is None:
            lower=np.maximum(0,-low[:,j])
            upper=np.maximum(0,high[:,j])
        else:
            # Floor indicator comes from employment, never from the predicted outcome.
            lower=low[:,j]*floor[:,0]
            upper=high[:,j]*floor[:,1]
        hinge=np.column_stack([lower,upper])
        m1.append(arrow)
        m2.append(hinge)
        m3.append(hinge if j in (0,1,4) else arrow)
    return base,[np.column_stack(cols) for cols in (m1,m2,m3)]

def fit(a,y,nbase):
    sd=a.std(0)
    # Constant artificial columns receive a finite penalty, with free intercept.
    penalty=len(a)*np.maximum(sd,.01)**2*np.where(np.arange(a.shape[1])<nbase,.001,.01)
    penalty[0]=0.
    return np.linalg.solve(a.T@a+np.diag(penalty),a.T@y)

def cv(base,blocks,y,mask,folds):
    # Scores of different mechanisms share residual variance from training M0.
    out=np.zeros((len(mask),y.shape[1],4))
    models=[base,*[np.column_stack([base,z]) for z in blocks]]
    for t in range(mask.shape[1]):
        ok=mask[:,t]
        for fold in range(5):
            te=ok&(folds==fold)
            tr=ok&(folds!=fold)
            need(tr.sum()>2*models[1].shape[1] and te.any(),'Endpoint support')
            for j,X in enumerate(models):
                a=X[tr]
                coef=fit(a,y[tr,:,t],base.shape[1])
                if j==0:
                    var=((a@coef-y[tr,:,t])**2).mean(0)
                    need(var.min()>1.e-12,'Endpoint variance')
                out[te,:,j]-=.5*((X[te]@coef-y[te,:,t])**2/var+np.log(2*np.pi*var))
    use=mask.any(1)
    return out[use]/mask[use].sum(1)[:,None,None]

def aspects(x,mask,ix,sg):
    a=np.zeros((len(x),10))
    ok=np.zeros_like(a,dtype=bool)
    for j in range(10):
        q=(ix==j)
        n=mask[:,q].sum(1)
        a[:,j]=np.where(mask[:,q],x[:,q],0).sum(1)/n.clip(min=1)
        ok[:,j]=n>0
    style=np.where(mask,x*sg,0).sum(1)/np.maximum(1,mask.sum(1))
    return a,style,ok.all(1)

def panel(k,ref,i):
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
    scores=cv(base,blocks,np.stack([y,rotated,*ys],1),obs,folds)
    return decide(scores)

def decide(scores):
    diff=scores[:,:,:,None]-scores[:,:,None,:]
    n=len(scores)
    t=diff.mean(0)*np.sqrt(n)/np.maximum(diff.std(0,ddof=1),1.e-12)
    return [*(t[:2,1:,0]>2.80).any(1),*[bool((np.delete(t[j+1,j],j)>1.96).all()) for j in (1,2,3)]]

def fixture():
    r=rng('identification')
    a=r.normal(size=(400,10))
    x,blocks=matrices(a,r.normal(size=400))
    need(np.array_equal(blocks[1][:,:4],blocks[2][:,:4]) and
         np.array_equal(blocks[0][:,4:8],blocks[2][:,4:8]),'Domain map')
    scores=np.zeros((100,5,4))
    for j in range(1,4):scores[:,j+1,j]=1.
    need(decide(scores)==[False,False,True,True,True],'Known winner')
    need(not any(decide(np.zeros_like(scores))),'Equal scores')
    return b.fixture()

def execute(d,rec):
    k=rec['args'][0]
    ref=m.layout(k)
    obs=ref[3]
    usable=np.column_stack([ref[0][:,ref[2]==j].any(1) for j in range(10)]).all(1)
    if k=='life':
        usable&=obs[:,3]
        obs=obs[:,[0,1,2,6,7]]
    n=(usable[:,None]&obs).sum(0)
    if n.min()<60:
        return dict(qualified=False,hold='Insufficient joint design support',rows=n.tolist(),human_fold=False,release=False)
    out=b.bank(d,'contest-'+k,['broad','rotation','M1','M2','M3'],lambda i:panel(k,ref,i),2,
               dict(**rec['parameters'],rows=n.tolist()))
    out['qualified']=bool(out['qualified'] and min(out['counts'][2:])>=185)
    return out
