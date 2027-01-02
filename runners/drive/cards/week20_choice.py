"""Stage 15 Week 20, amendments MX through NC.
DESIGN CHECK (2026-12-29)
Lessons read: LESSONS §§2, 3, 4 and 5, CONTROLS §6.
Under the null, leakage inflates calls. Under a planted alternative missing
support and reversed keys suppress recovery. Refuse mismatched provenance,
unsafe atoms and unverified clocks. Hold a failed arm, keep its siblings.
A qualified control only admits its own next step, never a release.
"""
from .week20_controls import *
from .week20_controls import fixture as basics
from .week20_frames import laggable
from scipy.special import expit
from scipy.linalg import qr
FILES=FILES+['week20_frames.py','../../../docs/design/stage-15/week20/CONTROL_RULES.md']
HUMAN=False
PEAK=3
DOSES=(.20,.30,.45)
LAGS=np.arange(1,9)
SLOW=np.exp(-.24*(LAGS-1));SLOW/=np.linalg.norm(SLOW)
AGE=LAGS*np.exp(-.24*(LAGS-1));AGE/=np.linalg.norm(AGE)
def review(args):
    k=args[0]
    need(k in ('c1','urai') and args in [[k],[k,'choice-'+k]],'Scope')
    q=completed('wash01')['checks'][k]
    need(q['eligible'],'No frame')
    return dict(bind=admissible(k),layout=q['layout'])
def segment(layout):
    person,b,t=layout[:3]
    start=np.flatnonzero(np.r_[True,b[1:]!=b[:-1]])
    need(np.array_equal(b[start],np.arange(len(start))),'Noncontiguous block')
    lengths=np.diff(np.r_[start,len(b)])
    ordinal=np.arange(len(b))-start[b]
    u=2*ordinal/np.maximum(lengths[b]-1,1)-1
    valid=laggable(b,t,8)
    # Balance holdouts within subject and drug. Urai has no
    # administered drug. Never split a run across folds.
    fold=np.zeros(len(start),int)
    key=person[start]*2+(layout[3,start]if len(layout)==5 else 0)
    for group in np.unique(key):
        ix=np.flatnonzero(key==group)
        fold[ix]=np.arange(len(ix))%5
    idx=np.flatnonzero(valid)
    return person,b,t,u,ordinal,start,lengths,idx,fold[b[idx]]
def cvplan(person,fold):
    for i in np.unique(person):
        row=np.flatnonzero(person==i)
        splits=[]
        for k in range(5):
            te=row[fold[row]==k];tr=row[fold[row]!=k]
            need(len(te)>0 and len(tr)>25,'Block support')
            splits.append((tr,te))
        yield splits
def observed_features(idx,clock,tonic,ev,rt,mapping,y,correct,phasic):
    lags=idx[:,None]-LAGS
    hx=y[lags]
    z=clock[idx];m=mapping[idx];a=rt[idx-1];b=rt[idx-2]
    # Lagged feedback and phasic state only. A contemporaneous
    # decision, its RT and its feedback cannot predict that decision.
    nuisance=np.column_stack((np.ones(len(z)),z,z*z,z**3,m,a,b,m*a,m*b,
            (hx*(2*correct[lags]-1))@SLOW,phasic[idx-1]*hx[:,0],tonic[idx]))
    x=np.column_stack((ev[idx],hx@SLOW))
    wash=tonic[idx]
    change=-wash*(hx@AGE)
    return nuisance,x,wash,change,(y[idx]+1.)*.5
def identified(x,tol=1.e-8):
    _,r,p=qr(x,mode='economic',pivoting=True,check_finite=False)
    return p[abs(np.diag(r))>abs(r[0,0])*tol]
def fit(u,x,a,h,y,plan):
    scores=[]
    for blocks in plan:
        gains=[];select=[]
        for tr,te in blocks:
            z=u[tr];j=identified(z)
            z=z[:,j];use=u[te][:,j]
            # Common positive gain rescales both sensory evidence and the
            # same eight-lag kernel. Nonlinear Fisher scoring estimates one
            # log-temperature slope. Alternative adds a selective decay
            # term (the derivative of the exponential with respect to rate).
            def train(extra):
                xt=x[tr];at=a[tr];ht=h[tr,None]
                p=np.zeros(len(j)+3+int(extra));p[-3:]=[.8,.3,0.]
                for step in range(18):
                    gain=np.exp(np.clip(p[-1]*at,-3,3))
                    drives=gain[:,None]*xt
                    d=drives@p[-3:-1]
                    n=np.hstack((z,ht)) if extra else z
                    mu=expit(d+n@p[:-3])
                    jac=np.column_stack((n,drives,at*d))
                    info=(jac.T*(mu*(1.-mu)))@jac
                    diff=np.linalg.solve(info+np.eye(len(p)),jac.T@(y[tr]-mu)-p)
                    p+=diff/max(1.,np.max(abs(diff)))
                    p[-1]=np.clip(p[-1],-.8,.8)
                    if np.max(abs(diff))<1e-6:break
                xt=x[te];at=a[te]
                n=np.column_stack([use,h[te]]) if extra else use
                logit=(xt@p[-3:-1])*np.exp(np.clip(p[-1]*at,-3,3))+n@p[:-3]
                need(np.isfinite(logit).all(),'Nonfinite fit')
                return np.logaddexp(0.,logit)-y[te]*logit,p
            va,_=train(False);vb,p=train(True)
            gains.extend(va-vb);select.append(p[-4])
        scores.append([np.mean(gains),np.mean(select)])
    return np.asarray(scores)
def fixture():
    t=np.arange(100);u=np.column_stack([np.ones(len(t)),t,t*2])
    b=np.repeat(np.arange(5),20)
    a=np.array([np.zeros(100),b,np.tile(np.arange(20),5)],dtype=int)
    _,_,_,_,_,_,_,ix,fold=segment(a)
    return bool(basics() and len(identified(u))==2 and len(ix)==60 and not np.any(ix%20<8) and
                len(list(cvplan(a[0,ix],fold)))==1 and np.all(np.bincount(fold)==12))
def synthetic(layout):
    who,run,t,u,ordr,start,lengths,idx,fold=segment(layout)
    plan=list(cvplan(who[idx],fold));n=len(t)
    # Pad in time only for vectorized sequential sampling. Reset all
    # recursions on each missing ordinal, just as in the real design.
    slots=[np.flatnonzero(ordr==i) for i in range(max(lengths))]
    lags=np.arange(n)[:,None]-LAGS
    ok=(lags>=0)&(run[lags]==run[:,None])&((t[:,None]-t[lags])==LAGS)
    ok=np.logical_and.accumulate(ok,axis=1)
    def trial(r,kind):
        drift=.5*u+.35*u*u-.25*u**3
        rt=drift+.4*r.normal(size=n)
        mapping=layout[4]*2.-1 if len(layout)==5 else r.choice([-1.,1.],len(start))[run]
        tonic=layout[3]*2.-1 if len(layout)==5 else np.tanh(r.normal(size=n)+drift+.2*rt)
        phasic=.45*rt+r.normal(size=n)
        stimulus=r.normal(size=n)
        if kind==1:
            for j in slots[1:]:stimulus[j]+=.45*stimulus[j-1]*ok[j,0]
        random=r.random(n)
        def generate(dose):
            y=np.zeros(n);correct=np.zeros(n)
            for j in slots:
                past=y[lags[j]]*ok[j]
                feedback=(past*(2*correct[lags[j]]-1))@SLOW
                common=(.9*stimulus[j]+.45*(past@SLOW))*np.exp(.18*tonic[j])
                prior=-dose*tonic[j]*(past@AGE)
                logit=common+prior+.14*feedback+.14*phasic[j-1]*past[:,0]+.3*drift[j]
                if kind==1:logit+=.26*mapping[j]
                y[j]=2.*(random[j]<expit(logit))-1
                correct[j]=(y[j]*stimulus[j]>0)
            vals=fit(*observed_features(idx,u,tonic,stimulus,rt,mapping,y,correct,phasic),plan)
            return compare(vals[:,0]) and compare(vals[:,1])
        return generate
    return trial
def execute(d,rec):
    k=rec['args'][0]
    p=LOCAL/'wash01/work'/(k+'.npy')
    need(sha(p)==rec['parameters']['layout'],'Source mask')
    model=synthetic(np.load(p,allow_pickle=False))
    def panel(i):
        tests=[model(rng(k,i,'drift'),0)(0.),model(rng(k,i,'mapping'),1)(0.)]
        generator=model(rng(k,i,'dose'),1)
        return tests+[generator(x)for x in DOSES]
    return bank(d,k,panel,185,DOSES,start=rec['args'][1] if len(rec['args'])==2 else None)
