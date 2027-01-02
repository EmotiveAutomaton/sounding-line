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
from . import week22_bank as b
from .week22_bank import need, rng, sha, read, DESIGN

HUMAN=False
PEAK=3
FILES=b.BASE
NAMES='compassion politeness industriousness orderliness assertiveness enthusiasm intellect openness volatility withdrawal'.split()
TEST=(1,3,4)
SIZES={'sun':706,'c2b':259,'bri':778,'life':48350,'tzjgat':48350}
DOSES=(.15,.25,.35)

def path(k):
    if k in ('sun','c2b'):
        return b.prior(20,'model-h1','masks.npz')
    return b.prior(21,'bind-'+k if k!='tzjgat' else 'bind-model-repair1',k+'.npz')

def review(args):
    need(len(args)==1 and args[0] in SIZES,'Qualification route')
    k=args[0]
    return dict(frame=k,n=SIZES[k],mask=sha(path(k)),key=sha(DESIGN/'BRI_400_BLIND_KEY.json'),
                panels=200,doses=list(DOSES),permutations=99,stage=0,halo='signed after key')

def layout(k):
    """Read boolean masks and design constants. Do not access item responses."""
    with np.load(path(k),allow_pickle=False) as z:
        if k in ('sun','c2b'):
            ix=np.repeat(np.arange(10),10)
            name='sun' if k=='sun' else 'selfw1'
            sign=z[name+'_sign']
            mask=z[name]
            if k=='sun':
                obs=z['sun_y'][:,:7]
            else:
                need(set(z['selfw1_ix'])==set(range(259)), 'Target roster')
                mask=mask[np.argsort(z['selfw1_ix'])]
                obs=np.zeros((259,10),bool)
                for wave in range(1,5):
                    a=f'peerw{wave}'
                    # Repeated informants count once per target. Preserve missing domains.
                    np.logical_or.at(obs,z[a+'_ix'],z[a].reshape(-1,10,10).sum(2)>=5)
        else:
            sign=z['sign']
            ix=np.array([NAMES.index(t) for t in z['aspects']])
            mask=z['mask'][:,:len(sign)]
            obs=z['mask'][:,len(sign):]
            if k=='bri':
                key=read(DESIGN/'BRI_400_BLIND_KEY.json')
                cols=[]
                for scale in key['scales']:
                    ids=[int(field[3:])-1 for field,t,_ in key['items'] if t==scale]
                    cols.append(2*obs[:,ids].sum(1)>=len(ids))
                obs=np.column_stack(cols)
            if k=='tzjgat':
                withheld=np.zeros(len(ix),bool)
                for j in range(10):
                    for s in (-1,1):
                        withheld[np.flatnonzero((ix==j)&(sign==s))[1::2]]=True
                obs=np.column_stack([mask[:,withheld&(ix==j)].any(1) for j in range(10)])
                mask,sign,ix=mask[:,~withheld],sign[~withheld],ix[~withheld]
    need(mask.dtype==obs.dtype==bool and len(mask)==len(obs)==SIZES[k] and
         len(ix)==len(sign)==mask.shape[1] and set(sign)=={-1,1}, 'Layout')
    folds=rng('respondent', 'life' if k=='tzjgat' else k).permutation(len(mask))%5
    return mask,sign,ix,obs,folds

def candidates(ix,sg,k):
    """The social plane is identical in all 100 columns."""
    plus=np.broadcast_to((ix%2==0)[:,None],(len(ix),100)).copy()
    r=rng('OS','shuffle',k)
    for domain in TEST:
        for sign in (-1,1):
            idx=np.flatnonzero((ix//2==domain)&(sg==sign))
            need(plus[idx,0].any() and not plus[idx,0].all(),'No sister support')
            plus[idx,1:]=r.permuted(plus[idx,1:],axis=0)
    return plus

def contrast_plan(mask,ix,sg,k):
    groups=candidates(ix,sg,k)
    plans=[]
    for domain in TEST:
        cells=[]
        for sign in (-1,1):
            idx=np.flatnonzero((ix//2==domain)&(sg==sign))
            cells.append((idx,groups[idx].astype(float)))
        plans.append(cells)
    return plans

def contrast(x,mask,cells):
    """Post-key input. Compute per-person counts separately for each sham."""
    values=np.zeros((len(x),100))
    support=np.zeros_like(values,dtype=np.uint8)
    for idx,plus in cells:
        ok=mask[:,idx]
        raw=np.where(ok,x[:,idx],0.)
        a=raw@plus
        n=ok.astype(float)@plus
        m=ok.sum(1,keepdims=True)-n
        use=(n>0)&(m>0)
        values+=np.where(use,.5*(a/np.maximum(1,n)-(raw.sum(1,keepdims=True)-a)/np.maximum(1,m)),0.)
        support+=use
    return values/np.maximum(1,support),support>0

def moments(x,valid,ys,obs):
    # Use common pairwise rows for both standard deviations and covariance.
    # Vectorize across shams, endpoints and all five paired responses.
    y=np.where(obs[:,None,:],ys,0.).reshape(len(x),-1)
    m=valid.astype(float)
    a=obs.astype(float)
    return [m.T@a,x.T@a,(x*x).T@a,m.T@y,m.T@(y*y),x.T@y]

def student(t):
    n,sx,xx,sy,yy,xy=t
    sz=len(n),-1,n.shape[1]
    sy,yy,xy=(v.reshape(sz) for v in (sy,yy,xy))
    n,sx,xx=(v[:,None,:]for v in(n,sx,xx))
    # SD of each variable in the current fold, no broad regression or fitted covariate.
    den=np.maximum(n,1.)
    scale=(xx-sx*sx/den)*(yy-sy*sy/den)
    use=(n>=3)&(scale>1.e-12)
    z=(xy-sx*sy/den)*np.sqrt(np.maximum(0,n-1)/np.maximum(1.e-12,scale))
    return np.where(use,z,0.)

def statistic(x,ys,layout,plans,detail=False):
    mask,sg,ix,obs,folds=layout
    score=np.zeros((100,ys.shape[1]))
    peak=np.zeros(ys.shape[1])
    for cells in plans:
        partial=[]
        for f in range(5):
            i=folds==f
            v,use=contrast(x[i],mask[i],cells)
            partial.append(moments(v,use,ys[i],obs[i]))
        total=[sum(col) for col in zip(*partial)]
        for test in partial:
            train=[a-b for a,b in zip(total,test)]
            score+=(student(train)*student(test)).sum(2)/5
        peak=np.maximum(peak,np.abs(student(total)[0]).max(1))
    need(np.isfinite(score).all() and np.isfinite(peak).all(),'Invalid covariance')
    rank=1+np.sum(score[1:]>=score[0],axis=0)
    return (score,rank,peak) if detail else (rank<=2)&(peak>2.8)

def draw(k,index,ref,plans):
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
    return statistic(x,ys,ref,plans)

def fixture():
    ix=np.repeat(np.arange(10),6)
    sg=np.tile([-1,1],30)
    r=rng('OS','fixture')
    mask=r.random((130,len(ix)))>.22
    mask[0]=False
    obs=r.random((130,3))>.2
    folds=r.permutation(130)%5
    groups=candidates(ix,sg,'fixture')
    plans=contrast_plan(mask,ix,sg,'fixture')
    base=r.normal(size=(130,5))[:,ix//2]+sg*r.normal(size=(130,1))
    x=r.normal(size=base.shape)
    y=r.normal(size=(130,2,3))
    for domain in range(5):
        for sign in (-1,1):
            h=groups[(ix//2==domain)&(sg==sign)]
            need(np.all(h.sum(0)==h[:,0].sum()),'Sham balance')
            if domain not in TEST:need(np.all(h==h[:,0:1]),'Social scramble')
    for j,cells in enumerate(plans):
        v,use=contrast(x,mask,cells)
        a,_=contrast(base,mask,cells)
        need(np.max(abs(a))<1e-12 and not use[0].any(),'Cancellation')
        for i in range(10):
            for p in (0,1,32,99):
                vals=[]
                for s in (-1,1):
                    ok=(ix//2==TEST[j])&(sg==s)&mask[i]
                    plus=x[i,ok&groups[:,p]]
                    minus=x[i,ok&~groups[:,p]]
                    if len(plus) and len(minus):vals.append(.5*(plus.mean()-minus.mean()))
                need(use[i,p]==bool(vals) and abs(v[i,p]-(np.mean(vals) if vals else 0))<1e-12,'Missing-cell result')
        z=student(moments(v,use,y,obs))
        for p in (0,44,99):
            for t in range(3):
                ok=use[:,p]&obs[:,t]
                direct=np.corrcoef(v[ok,p],y[ok,1,t])[0,1]*np.sqrt(ok.sum()-1)
                need(abs(z[p,1,t]-direct)<1.e-12,'Direct z')
    refs=(mask,sg,ix,obs,folds)
    a=statistic(x,y,refs,plans,True)[0]
    c=statistic(x+base,y,refs,plans,True)[0]
    need(np.allclose(a,c,rtol=0,atol=1.e-12),'Style leakage')
    return b.fixture()

def execute(directory,rec):
    k=rec['args'][0]
    ref=layout(k)
    mask,sg,ix,obs,folds=ref
    plans=contrast_plan(mask,ix,sg,k)
    return b.bank(directory,k,['broad','rotated','d15','d25','d35'],
                  lambda i:draw(k,i,ref,plans),3,
                  dict(rows=len(obs),items=len(ix),outcomes=obs.shape[1],
                       observed_rows=int(obs.any(1).sum()),shams=99,folds=5,
                       scope='Step 1 detection only. No identification, admission or release.'))
