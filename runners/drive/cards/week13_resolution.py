"""Rank-five identifiability and fixed-design resolution of the LOOK comparison.

DESIGN CHECK (2026-12-18)
Lessons read: LESSONS sections 2 to 5 and CONTROLS section 1.
Gates, null/alternative/direction: under the null a linear combination
of existing columns should not add independent information. Under the
alternative a unique post-reveal value term can change the forecast.
The failure direction is false positive benefit when motor effort
or a duplicated penalized feature stands in for information value.
Verdict bands per arm, exhaustive: nonzero residual on the entry identity
voids this check. More than 20 false alarms, fewer than 160 useful hits
or a material reversal holds the detector. Strict recovery needs 180.
Inadequate budget gives a preliminary balanced prefix. No human verdict.
"""
import time
from pathlib import Path
import numpy as np
from scipy.special import softmax,logsumexp
from scipy.optimize import minimize
from scipy.stats import binomtest
from . import week13_look as L,week13_heads as h,week13_stats as st
from .week13 import RAW,UNITS,require,report,digest,result,rng
from runners.stage14.common import atomic,read,filehash
ARMS=('direct','motor','nonlinear motor','half','useful','twice')
SIZES=(.0025,.005,.010)
def inputs(u):return {**L.inputs('LOOK-next'),Path(L.__file__):None}

def basis(X,ok):
    # Opponent design and increment relative to stopping.
    v=X[:,:,-1]
    B=X[:,:,:15]
    coefficient=np.linalg.lstsq(B[ok],v[ok],rcond=None)[0]
    return v-B@coefficient,coefficient

def fixture(u):
    t=dict(price=np.ones(25,int),weights=np.repeat([1,3,4,2,1],5),paid=[0,1],seen=[0,1],
           ms=3000,prizes=np.full(25,8),order=0,history=.5,recent=.5,pid=1,task=1)
    X,y,ok,p,task,meta=L.build([t],'paid',False)
    r,c=basis(X[:1],ok[:1])
    require(abs(r[ok[:1]]).max()<1.e-9,'opening not equivalent')
    slope=h.worth(1,0,0)
    require(np.max(abs(X[1,:25,-1]+X[1,:25,1]-slope*X[1,:25,2]))>.1,'no later distinction')
    altered=L.build([dict(t,prizes=np.ones(25))],'paid',False)[0]
    require(np.array_equal(altered[0],X[0]),'future leak')
    # Soft labels with known optimum for the independent numerical route.
    b=np.tile(np.array([[[1.,0.],[0.,1.],[0.,0.]]]),(10,1,1))
    truth=np.array([.7,-.3])
    fitted=solve(b,softmax(b@truth,axis=1),np.ones((10,3),bool),np.zeros(2),0.)
    require(abs(fitted-truth).max()<1e-5,'solver')
    # Exercise the recovery path on known answers, including a masked
    # alternative and a penalized fit with observation weights.
    mask=np.ones((10,3),bool)
    mask[:3,1]=False
    weights=np.linspace(.5,2,10)
    y=softmax(np.where(mask,b@truth,-np.inf),axis=1)
    correction=[]
    alt=solve(b,y,mask,np.zeros(2),.5,weights,correction,force_newton=True)
    prob=softmax(np.where(mask,b@alt,-np.inf),axis=1)
    score=np.einsum('ij,ijk->k',(prob-y)*weights[:,None],b)+.5*alt
    require(len(correction)==1 and abs(score).max()<1.e-8,'uncertified recovery')
    require(abs(solve(b,y,mask,np.zeros(2),.5,weights)-alt).max()<1.e-5,'different optimum')
    return dict(tie=True,distinguishes=True,solver=True,certified_newton=True,**st.validate())

def panel():
    group=[t for t in L.setup() if t['layout']=='random']
    X,_,ok,p,task,meta=L.build(group,'paid',False)
    require(len(X)==14561 and len(np.unique(p))==250 and (meta[:,1]==0).sum()==2500,'changed panel')
    return X,ok,p,task,meta

def identity():
    X,ok,p,task,meta=panel()
    slope=float(h.worth(1,0,0))
    start=meta[:,1]==0
    mismatch=abs(X[:,:,-1]-(slope*X[:,:,2]-X[:,:,1]))
    rows=[['tied multiplier',slope,'points per unit weight']]
    gap=X[:,0,11]>0
    seen=(~ok[:,:25]).any(axis=1)
    first=np.zeros(len(X),bool)
    _,loc=np.unique(meta[gap,0],return_index=True)
    first[np.flatnonzero(gap)[loc]]=True
    for tag,pick in [('start',start),('first nonzero lead',first),('before reveal',~seen),
                     ('post reveal',seen),('all',np.ones(len(X),bool))]:
        use=ok[pick]
        r,_=basis(X[pick],use)
        m=mismatch[pick][use]
        ranks=[int(np.linalg.matrix_rank(X[pick][use][:,list(range(15))+([16] if k else [])])) for k in (0,1)]
        rows.extend([[tag+' states',int(pick.sum()),'decision opportunities'],
                     [tag+' maximum error',float(m.max()),'points'],
                     [tag+' differs from entry formula',int(((mismatch[pick]>1e-9)&use).any(1).sum()),'states'],
                     [tag+' residual rms',float(np.sqrt(np.mean(r[use]**2))),'points'],
                     [tag+' additional rank',ranks[1]-ranks[0],'independent columns']])
        if tag in ('start','before reveal'):require(m.max()<1e-9 and ranks[1]==ranks[0],'entry identity rejected')
    return report('Does the single-look calculation provide a new predictor before any reveal?',
        'All 2,500 random-price openings and the subsequent paid decision opportunities. Each unseen cell has the same eleven-point prize distribution.',
        'At a tie, expected improvement is the displayed weight times the mean positive deviation from five, less remaining price. Check this identity on legal actions, including zero for stopping. Regress the exact column on all direct columns and compare numerical rank. Repeat after revealed information.',
        rows,'An equivalent opening regressor can still change a penalized fit. An extra independent column later only makes a test possible. It does not prove that people use that calculation.',
        headline='start additional rank',later=bool(any(v for k,v,_ in rows if k=='post reveal additional rank')),rival='price and weight')

def solve(X,Y,ok,init,penalty=.5,weights=None,repairs=None,*,force_newton=False):
    # Penalized conditional multinomial log likelihood. The sufficient statistic is
    # computed once per fit. Curvature scaling uses training rows alone.
    rhs=np.einsum('ij,ijk->k',Y if weights is None else Y*weights[:,None],X)
    def loss(b):
        z=X@b
        z[~ok]=-np.inf
        peak=z.max(axis=1)
        a=np.exp(z-peak[:,None])
        scale=a.sum(1)
        normalizer=np.log(scale)+peak
        prob=a/scale[:,None]
        if weights is not None:
            normalizer=normalizer*weights
            prob=prob*weights[:,None]
        return (normalizer.sum()-rhs@b+.5*penalty*(b@b),
                np.einsum('ij,ijk->k',prob,X)-rhs+penalty*b)
    # Use the fixed starting distribution to condition the numerical problem.
    z=np.where(ok,X@init,-np.inf)
    prob=softmax(z,1)
    grad=np.einsum('ij,ijk->ik',prob,X)
    flat=X.reshape(-1,len(init))
    w=np.ones(len(X)) if weights is None else weights
    info=flat.T@(flat*(prob*w[:,None]).reshape(-1,1))-grad.T@(grad*w[:,None])
    T=np.linalg.inv(np.linalg.cholesky(info+max(penalty,1e-7)*np.eye(len(init)))).T
    def f(q):
        v,g=loss(init+T@q)
        return v,T.T@g
    fit=minimize(f,np.zeros(len(init)),jac=True,method='L-BFGS-B',
                 options={'maxiter':300,'maxls':45,'ftol':1.e-12,'gtol':1.e-8})
    require(np.isfinite(fit.fun) and np.isfinite(fit.x).all(),'nonfinite fit')
    if fit.success and not force_newton:
        return init+T@fit.x
    # Only for a failed numerical solve. The same objective, mask, starting
    # coordinates and penalty have analytic curvature. Require the original
    # gradient tolerance even if loss differences round to zero.
    q=np.zeros(len(init)) if force_newton else fit.x.copy()
    for iteration in range(60):
        val,g=f(q)
        norm=np.linalg.norm(g,np.inf)
        require(np.isfinite(val) and np.isfinite(norm),'invalid Newton state')
        if norm<=1.e-8:
            if repairs is not None:
                repairs.append(dict(status=int(fit.status),message=str(fit.message),
                                    iterations=iteration,residual=float(norm)))
            return init+T@q
        prob=softmax(np.where(ok,X@(init+T@q),-np.inf),axis=1)
        mean=np.einsum('ij,ijk->ik',prob,X)
        H=flat.T@(flat*(prob*w[:,None]).reshape(-1,1))-mean.T@(mean*w[:,None])
        H=T.T@(H+penalty*np.eye(len(init)))@T
        delta=np.linalg.solve(H,g)
        require(g@delta>0,'non-descent Newton direction')
        for j in range(40):
            step=2.**-j
            new=q-step*delta
            nv,ng=f(new)
            if (nv<val and nv<=val-1.e-4*step*(g@delta)) or (
                    nv<=val+64*np.spacing(max(1.,abs(val))) and np.linalg.norm(ng,np.inf)<norm):
                q=new
                break
        else:raise ValueError('Newton line search failed')
    raise ValueError('fit did not converge')

def law(X,ok,p):
    # Fixed coefficients are invented inputs, independent of human choices.
    B=X[:,:,:15]
    start=np.array([-2.7,-.85,.18,-.06,-.04,.4,.1,-.12,.3,1.1,-.2,-.1,.05,.1,.1])
    direct=B@start
    def P(v):return softmax(np.where(ok,v,-np.inf),axis=1)
    ix=np.unique(p,return_inverse=True)[1]
    weight=1/np.bincount(ix)[ix];weight*=len(ix)/weight.sum()
    r,_=basis(X,ok)
    # Projection on the reference information geometry of legal alternatives.
    p0=P(direct)
    F=B-np.einsum('ij,ijk->ik',p0,B)[:,None,:]
    v=r-(p0*r).sum(1)[:,None]
    w=(weight[:,None]*p0).ravel()
    A=F.reshape(-1,15)
    coef=np.linalg.lstsq(A.T@(A*w[:,None]),A.T@(v.ravel()*w),rcond=None)[0]
    signal=r-B@coef
    def KL(mult):
        truth=P(direct+mult*signal)
        b=solve(B,truth,ok,start,0.,weight)
        prob=P(B@b)
        dist=np.sum(truth*(np.log(truth.clip(1.e-250))-np.log(prob.clip(1.e-250))),1)
        return float(np.average(dist,weights=weight)),truth
    laws={'direct':p0,'motor':P(direct-.22*B[:,:,7]),'nonlinear motor':P(direct-.045*B[:,:,7]**2)}
    realized={}
    from scipy.optimize import brentq
    for arm,goal in zip(ARMS[3:],SIZES):
        top=1.
        while KL(top)[0]<goal and top<8:top*=2
        coeff=brentq(lambda z:KL(z)[0]-goal,0.,top,xtol=1e-7)
        realized[arm],laws[arm]=KL(coeff)
        require(abs(realized[arm]-goal)<1.e-6,'oracle calibration')
    return laws,realized,start

def trial(u,arm,stage,j,A,ok,people,fold,prob,init,repairs=None):
    g=rng(u,arm,stage,j)
    # Conditional labels only, without using any observed choice as the target.
    y=(prob.cumsum(1)<g.random((len(prob),1))).sum(1)
    require(ok[np.arange(len(y)),y].all(),'invalid sampled choice')
    Y=np.eye(26)[y]
    scores=[]
    for k in (15,16):
        score=np.zeros(len(y))
        for f in range(5):
            te=fold==f
            fixed=[]
            b=solve(A[~te,:,:k],Y[~te],ok[~te],init[:k],repairs=fixed)
            if fixed and repairs is not None:
                repairs.append(dict(arm=arm,stage=stage,draw=j,fold=f,columns=k,**fixed[0]))
            z=np.where(ok[te],A[te,:,:k]@b,-np.inf)
            score[te]=logsumexp(z,axis=1)-z[np.arange(te.sum()),y[te]]
        scores.append(score)
    d=st.means(scores[0]-scores[1],people)
    lower,upper=st.interval(d,[u,arm,stage,j])
    return [float(d.mean()),float(lower),float(upper)]

def certified_prefix(u,original,current):
    # Exactly the settled 18 December attempt. Only this module changed.
    # Failed fits never returned a score. Check every prior byte before use.
    from .week13 import STATE
    src=RAW/u
    review=STATE/'reviews'/original['review']['review']
    require(filehash(review)==original['review']['hash']=='d7266834a49ed31c4a10d322c4f2b81b919e6c681c2fcd55d3c80ebc3ec72e63'
            and filehash(src/'FAILED.json')=='a52114a352fcf549d7bc201606d9e22e0652c0f27f7da7ded5c8d414c2105db1'
            and filehash(src/'COST.json')==read(src/'FAILED.json')['cost_sha256']
            and filehash(src/'RESERVATION.json')==read(src/'COST.json')['reservation_sha256'],
            'unverified failed attempt')
    old=read(review)['pins']
    module=str(Path(__file__).resolve())
    require(old[module]=='a15e941978006a85f28170c7453376affc060ddab2b29e1a51d0e67738962aae'
            and {**old,module:filehash(Path(module))}==current,'source or design drift')
    files={p.name:filehash(p) for t in ('pilot','cal','audit','repeat') for p in src.glob(t+'-*.json')}
    require(len(files)==415 and digest(files)=='b07122d700df9bf21af47bd9e180cd26dffb17661fca3b886b83305bbee9585c',
            'altered checkpoint set')
    return digest(old),files

def run(u,d):
    if u=='LOOK-equivalence':return identity()
    require(result('LOOK-equivalence')['later'],'no identifiable increment')
    X,ok,p,task,meta=panel()
    laws,real,start=law(X,ok,p)
    A=np.ascontiguousarray(X[:,:,[*range(15),16]])
    fold=st.folds(p,'LOOK')
    require(len(set(fold))==5,'empty fold')
    from tools.week13_block import DRAIN
    clock=time.process_time()
    state={'pilot':{},'cal':{},'audit':{},'repeat':{}}
    current=read(d/'RESERVATION.json')
    def pins(r):
        from .week13 import STATE
        return read(STATE/'reviews'/r['review']['review'])['pins']
    active=pins(current)
    stamp=digest(active)
    prefix={}
    original_stamp=stamp
    if d!=RAW/u:
        original_stamp,prefix=certified_prefix(u,read(RAW/u/'RESERVATION.json'),active)
    repairs=[]
    reused=set()
    pilot_wall=[]
    def draw(kind,stage,j):
        name=f'{stage}-{j:03d}-{kind.replace(" ","_")}.json'
        src=RAW/u/name;dest=d/name
        if name in prefix:
            cached=read(src)
            require(filehash(src)==prefix[name] and cached['stamp']==original_stamp
                    and cached['key']==[kind,stage,j] and len(cached['gain'])==3
                    and np.isfinite(cached['gain']).all(),'stale seed')
            item=cached
            reused.add(name)
        else:
            before=time.perf_counter()
            ans=trial(u,kind,stage,j,A,ok,p,fold,laws[kind],np.r_[start,0.],repairs)
            item=dict(key=[kind,stage,j],stamp=stamp,gain=ans,wall=time.perf_counter()-before)
        if stage=='pilot':pilot_wall.append(item['wall'])
        atomic(dest,item)
        if name in prefix:require(filehash(dest)==prefix[name],'checkpoint copy changed')
        state[stage].setdefault(kind,[]).append(item['gain'])
    def full(stage,kinds,n):
        for j in range(n):
            left=min((UNITS[u][2]-time.process_time()-240)/2,DRAIN-time.time()-240)
            elapsed=time.process_time()-clock
            total=sum(len(v) for s in state.values() for v in s.values())
            if total and left<max(240.,3*len(kinds)*elapsed/total):return False
            for kind in kinds:draw(kind,stage,j)
            atomic(d/'CURRENT.json',dict(completed_per_arm=j+1,stage=stage,arms=kinds,sets=total+len(kinds),
                                         elapsed_cpu=time.process_time()-clock,oracle=real))
        return True
    h=full('pilot',ARMS,20)
    pilot=time.process_time()-clock
    rows=[['fixed states',len(A),'decision opportunities'],['held people',len(np.unique(p)),'participants'],
          ['pilot time',float(pilot),'CPU seconds this attempt including checkpoint load'],
          ['pilot draws time',float(sum(pilot_wall)),'summed wall seconds in originating draws']]
    for kind,gain in real.items():rows.append([kind+' oracle gain',float(gain),'nats per decision'])
    ivs={};sizes={};calibrated=False
    if h:h=full('cal',('direct',),200)
    if h:
        margin=max(.005,float(np.quantile(np.asarray(state['cal']['direct'])[:,0],.96)))
        rows.append(['decision threshold',margin,'nats per decision'])
        h=full('audit',ARMS,200)
        calibrated=True
    def counts(part):
        hits=[]
        for arm,arr in state[part].items():
            z,low,high=np.asarray(arr).T
            label=arm+' '+part
            n=int(((low>0)&(z>margin)).sum());hits.append(n)
            rows.extend([[label+' mean gain',float(z.mean()),'nats per decision'],
                         [label+' positive lower bound',int((low>0).sum()),'sets'],
                         [label+' clears',n,'of '+str(len(z))+' sets']])
            ivs[label+' clears']=[float(a)*len(z) for a in binomtest(n,len(z)).proportion_ci()]
        return np.asarray(hits)
    rows.append(['balanced audit sets per arm',len(state['audit'].get('direct',[])),'sets'])
    if calibrated and state['audit']:
        rates=counts('audit')
        if h:
            se=np.sqrt(rates[3:]*(1-rates[3:]/200))
            bad=bool((np.diff(rates[3:]) < -2*np.hypot(se[:-1],se[1:])).any())
            if bad:
                h=full('repeat',ARMS[3:],200)
                if state['repeat']:counts('repeat')
            valid=not bad and max(rates[:3])<=20
            rows.extend([['useful recovery gate',int(valid and rates[4]>=160),'one if clear'],
                         ['strict recovery gate',int(valid and rates[4]>=180),'one if clear'],
                         ['identical-law distinction',0,'identical labels forced abstention']])
    require(reused==set(prefix),'incomplete recovery')
    atomic(d/'NUMERICS.json',dict(repairs=repairs,prior=original_stamp,active=stamp,
                                 recovered=len(reused),prefix=digest(prefix)))
    rows.extend([['reused sets',len(reused),'original complete draws counted once'],
                 ['certified fallback fits',len(repairs),'fits meeting original gradient tolerance'],
                 ['planned audit sets omitted',1200-sum(map(len,state['audit'].values())),'sets']])
    return report('What size of search advantage would this conditional comparison reliably resolve?',
        'Generated decisions on 14,561 fixed, publicly exposed random-price opportunities. The conditional design retains 250 participants. Later states are fixed, not generated by the new labels.',
        'Hold price and trajectory features fixed. Set the unique value component to three expected person-average gains relative to the best direct logit. Fit both full logits outside each person fold. Bootstrap person means 2,000 times per generated set. Margin from a separate direct calibration, floor .005. Check direct, linear motor and nonlinear motor controls separately. Thresholds 20, 160 and 180 of 200.',
        rows,('Full conditional audit. ' if h else 'Time-limited balanced prefix. No gate interpretation. ')+
        'The planted reading and an identical behavioral law share labels and cannot identify a cause. This measures conditional resolution only. No new verdict on the exposed panel.',
        intervals=ivs,headline='useful audit clears' if h else 'balanced audit sets per arm',
        rival='direct history plus price and motor distance',complete=bool(h),oracle=real)
