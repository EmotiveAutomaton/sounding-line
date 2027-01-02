"""NT. Calibrate held unselected ticks and the paired text-only test.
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
from . import week21_bank as bank, week21_scrub as scrub
from .week21_run import LOCAL, sha, need, freeze
HUMAN=False
PEAK=2
FILES=scrub.FILES+['../../../docs/design/stage-15/week21/NT_CONTROLS.md','week21_scrub.py']
DOSES=(.15,.25,.40)
GRID=(.03,.1,.3,1.,3.,10.)
SIZES={'crema':91,'c3b':20,'ravdess':24,'tess':200}
def review(args):
    k=args[0]
    need(k in SIZES,'Control population')
    q=bank.receipt('bind-voice')['checks'][k]
    if k=='tess':
        need(q['nominal']['whole']==2,'External evaluation only')
    else:
        need(q['frame']['whole']==SIZES[k] and q['frame']['floor'],'Studio inventory')
    return dict(**bank.review_slice(args),groups=SIZES[k],words=200,clouds=25,
                inventory=sha(LOCAL/'bind-voice/BLOCK_DONE.json'),controls_only=True)

def simplex(ratios):
    x=np.column_stack((ratios,np.zeros(len(ratios))))
    v=np.exp(x-x.max(axis=1,keepdims=True))
    return v/v.sum(1,keepdims=True)

def cloud(r,mu,cov,n):
    # Draw in all K-1 additive log-ratios. Match sample first and second moments.
    q=r.normal(size=(n,len(mu)));q-=q.mean(0)
    c=np.linalg.cholesky(q.T@q/n)
    return np.linalg.solve(c,q.T).T@np.linalg.cholesky(cov).T+mu

def concentration(p):
    # No amplitude or peak conditioning. One value per original held tick.
    need(np.isfinite(p).all() and (p>0).all() and np.max(abs(p.sum(1)-1.))<1.e-8,'Simplex')
    return np.mean(np.sum(p*p,axis=1))

def support(p,r):
    z=np.log(p[:,:-1])-np.log(p[:,[-1]])
    mu=z.mean(0);n=len(p);cov=(z-mu).T@(z-mu)/n
    need(np.linalg.eigvalsh(cov)[0]>1.e-9,'Insufficient log-ratio rank')
    refs=[concentration(simplex(cloud(r,mu,cov,n)))for _ in range(25)]
    return concentration(p)>max(refs)

def nuisance(n,r):
    # Crossed speaker and word holdouts for acoustic controls. The
    # training-only map is identical to the unlabeled studio extractor.
    m=max(10,(1000+n-1)//n)
    who=np.repeat(np.arange(n),m)
    word=5*((who//5*m+np.tile(np.arange(m),n))%40)+who%5
    need(len(set(word))==200,'Every word represented')
    forms=r.normal(size=(200,4))
    z=forms[word]+.3*r.normal(size=(len(who),4))
    mat=r.normal(size=(4,16))*.35
    off=forms[word]@mat
    x=r.normal(size=(len(z),16))+z@mat
    # Independent random script effects distinct from continuous formants.
    script=word%5
    s=np.eye(5)[script]
    x+=.2*(s@r.normal(size=(5,16)))
    accum=np.zeros((4,2));held=np.zeros(len(who),int)
    for i in range(5):
        te=who%5==i
        tr=(~te)&~np.isin(word,word[te])
        need(tr.sum()>32 and te.sum()>0,'Disjoint words')
        _,mats=scrub.ladder(x[tr],z[tr],s[tr])
        for j,v in enumerate(mats):
            # Out-of-word fraction of residual feature energy attributable
            # to the known carrier, from a paired counterfactual draw.
            diff=off[te]@v
            accum[j]+=[(diff**2).sum(),((x[te]@v)**2).sum()]
        held[te]+=1
    need((held==1).all(),'Cross-coverage')
    return accum[:,0]/np.maximum(1.e-24,accum[:,1])

def ridge(x,y,rows,lam):
    a=x[rows];b=y[rows]
    u=a.mean(0);v=b.mean(0)
    z=a-u
    coef=np.linalg.solve(z.T@z+np.eye(a.shape[1])*lam,z.T@(b-v))
    return (x-u)@coef+v

def nested(x,y,tr,inner):
    a=tr&~inner
    b=tr&inner
    need(a.sum()>=12 and b.any(),'Inner split')
    score=[np.mean((ridge(x,y,a,l)[b]-y[b])**2)for l in GRID]
    return ridge(x,y,tr,GRID[int(np.argmin(score))])

def transfer(text,voice,target,g,folds):
    # One column per dose. A test voice never enters any fit.
    k=voice.shape[1];err=np.zeros((len(g),target.shape[1],2))
    for j in range(5):
        hold=folds[g]==j
        train=~hold
        inside=folds[g]==(j+1)%5
        need(hold.any() and set(g[train]).isdisjoint(g[hold]),'Cluster overlap')
        loc=text[train].mean(0);sd=text[train].std(0).clip(.05)
        z=(text-loc)/sd
        scores=nested(z,voice,train,inside)
        # PCA is learned within each inner/outer training set.
        def topics(rows):
            x=text[rows]-text[rows].mean(0)
            e,u=np.linalg.eigh(x.T@x)
            return (text-text[rows].mean(0))@u[:,-k:]
        def distill(rows):
            # Learn the intermediate representation only on permitted voices.
            return nested(z,voice,rows,folds[g]==(j+2)%5)
        a=train&~inside
        inner_pred=distill(a)
        def nested_rival(innerx,x):
            loss=[np.mean((ridge(innerx,target,a,l)[inside]-target[inside])**2)for l in GRID]
            return ridge(x,target,train,GRID[int(np.argmin(loss))])
        p=nested_rival(inner_pred,scores)
        plain=nested(z[:,:8],target,train,inside)
        topic=nested_rival(topics(a),topics(train))
        variance=((plain[train]-target[train])**2).mean(0)
        need(np.isfinite(variance).all() and variance.min()>1e-10,'Outcome scale')
        for col,q in enumerate((plain,topic)):
            err[hold,:,col]=((q[hold]-target[hold])**2-(p[hold]-target[hold])**2)/(2*variance)
    group=np.zeros((len(folds),*err.shape[1:]))
    np.add.at(group,g,err)
    group/=np.bincount(g)[:,None,None]
    # Exact variance of the ordinary whole-group resampled mean.
    v=group.var(0)/len(group)
    need(np.isfinite(group).all() and np.min(v)>1.e-15,'Degenerate partner score')
    return group

def call(group):
    t=group.mean(0)*np.sqrt(len(group))/group.std(0,ddof=1)
    return (t>student.ppf(.975,len(group)-1)).all(1)

def panel(k,i):
    n=SIZES[k]; r=bank.rng('NT',k,i)
    # Vary full-dimensional K-1 cloud size, without looking up a fitted W20 model.
    K=(3,5,6,8,10,12,15,20)[i%8]
    N=max(1000,n*10)
    word=np.arange(N)%200
    b=r.normal(size=(K-1,K-1))/np.sqrt(K-1)
    base=r.normal(size=(N,K-1))@b+.4*r.normal(size=(N,K-1))
    carrier=r.normal(size=(200,4))@r.normal(size=(4,K-1))*.25
    p=simplex(base+carrier[word])
    fp=support(p,r)
    leak=nuisance(n,r)
    # Matched timing and meter strata. Distinct synthetic speakers share
    # the design of turns but differ in lexical content.
    m=max(12,800//n)
    g=np.repeat(np.arange(n),m);L=len(g)
    folds=r.permutation(n)%5
    text=r.normal(size=(L,32))
    text[:,0]=np.tile(np.linspace(-1.,1.,m),n)
    text[:,:8]*=1.8
    v=text[:,8:]@r.normal(size=(24,K))/np.sqrt(24)
    voice=np.exp(v+.15*r.normal(size=v.shape))
    voice/=voice.sum(1,keepdims=True)
    p0=voice@r.normal(size=K);p0=(p0-p0.mean())/p0.std()
    response=.1*text[:,0]+r.normal(size=L)+.18*r.normal(size=n)[g]
    y=np.column_stack([response+dose*p0 for dose in DOSES])
    # Move entire voices within the fold so no train/test audio is exchanged.
    partner=np.empty(n,dtype=int)
    for f in range(5):
        idx=np.flatnonzero(folds==f)
        need(len(idx)>1,'No stranger')
        partner[idx]=np.roll(idx,1)
    need((partner!=np.arange(n)).all(),'Self yoke')
    yoked=voice[partner[g]*m+np.arange(L)%m]
    alarm=call(transfer(text,yoked,y[:,[1]],g,folds))[0]
    planted=call(transfer(text,voice,y,g,folds))
    return [fp,alarm,*planted],leak

def fixture():
    r=bank.rng('NT','fixture')
    mu=np.array([.4,-.1,.1]);cov=np.diag([.5,.2,1.])
    x=cloud(r,mu,cov,400)
    if np.max(abs(np.cov(x.T,bias=True)-cov))>1e-10:return False
    if abs(x.mean(0)-mu).max()>1e-10:return False
    # Force all four corners with a nonzero central tail.
    q=.97*np.eye(4)[np.arange(400)%4]+.03/4
    q[:40]=.25
    need(support(q,r),'Discrete support witness')
    g=np.repeat(np.arange(20),10);fold=np.arange(20)%5
    x=r.normal(size=(len(g),24));z=x[:,11:16].copy();y=z[:,[0]]+.1*r.normal(size=(len(g),1))
    original=transfer(x,z,y,g,fold)
    mask=fold[g]==1;z[mask]+=90
    alt=transfer(x,z,y,g,fold)
    return bool(scrub.fixture() and np.allclose(original[fold==1],alt[fold==1],atol=1e-10,rtol=0.) and
        np.isfinite(nuisance(20,r)).all() and call(original)[0])

def execute(d,rec):
    k=rec['args'][0];values=[]
    def single(i):
        flag,leak=panel(k,i)
        need(np.isfinite(leak).all(),'Invalid leakage')
        values.append(leak.tolist())
        return flag
    out=bank.run(d,rec,single,180,DOSES)
    p=d/'work/leakage.json';freeze(p,values)
    out.update(leakage=sha(p),peak=np.max(values,axis=0).tolist())
    out['leakage_gate']=bool(max(out['peak'][1:])<.15)
    out['eligible']=out['eligible'] and out['leakage_gate']
    return out
