"""Stage 15 Week 20, amendments MX through NC.
DESIGN CHECK (2026-12-29)
Lessons read: LESSONS §§2, 3, 4 and 5, CONTROLS §6.
Under the null, leakage inflates calls. Under a planted alternative missing
support and reversed keys suppress recovery. Refuse mismatched provenance,
unsafe atoms and unverified clocks. Hold a failed arm, keep its siblings.
A qualified control only admits its own next step, never a release.
"""
from .week20_choice import *
from . import week20_choice as main
FILES=main.FILES+['week20_choice.py','../../../docs/design/stage-15/week20/DISTANT.md']
HUMAN=False
def review(args):
    k,=args
    res=main.review(args)
    need(completed('choice-'+k)['eligible'],'Parent')
    res['parent']=sha(LOCAL/('choice-'+k)/'BLOCK_DONE.json')
    return res
def cost(y,z,near,far):
    # The complete-forecast cost cancels within each comparison.
    return np.logaddexp(0,z-far)-np.logaddexp(0,z-near)+y*(far-near)
def observed_features(idx,clock,tonic,ev,rt,mapping,y,correct,phasic):
    f=main.observed_features(idx,clock,tonic,ev,rt,mapping,y,correct,phasic)
    return (*f,y[idx[:,None]-LAGS])
def fit(u,x,a,h,y,hx,plan):
    scores=[]
    for blocks in plan:
        low=[];high=[]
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
                weights=np.exp(np.clip(p[-1]*at,-3,3))[:,None]*p[-2]*SLOW
                if extra:weights-=p[-4]*at[:,None]*AGE
                rows=hx[te]*weights
                return cost(y[te],logit,rows[:,:4].sum(1),rows[:,4:].sum(1))
            delta=train(True)-train(False)
            low.extend(delta[a[te]<=0])
            high.extend(delta[a[te]>0])
        need(len(low) and len(high),'Tonic support')
        scores.append([np.mean(low)-np.mean(high)])
    return np.asarray(scores)
def fixture():
    y=np.array([1.,0.]);z=2*y-1
    same=cost(y,z,z,z)
    d=cost(y,z,z*0,z)
    return bool(main.fixture() and np.allclose(same,0) and np.all(d>0)
             and np.allclose(d,-cost(y,z,z,z*0)) and np.allclose(d,cost(1-y,-z,z*0,-z)))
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
            return compare(vals[:,0])
        return generate
    return trial
def execute(d,rec):
    k=rec['args'][0]
    p=LOCAL/'wash01/work'/(k+'.npy')
    need(sha(p)==rec['parameters']['layout'],'Source mask')
    model=synthetic(np.load(p,allow_pickle=False))
    def panel(i):
        tests=[model(rng("distant",k,i,'drift'),0)(0.),model(rng("distant",k,i,'mapping'),1)(0.)]
        generator=model(rng("distant",k,i,'dose'),1)
        return tests+[generator(x)for x in DOSES]
    return bank(d,k,panel,185,DOSES)
