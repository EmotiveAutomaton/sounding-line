"""NV. Lag reset versus global temperature and tonic drift, W only.
DESIGN CHECK (2026-12-30)
Lessons read: LESSONS §§2–5 and CONTROLS §6.
Under the null leakage or polarity errors inflate calls. Under a planted
alternative a weak, missigned or over-shrunk instrument loses recovery.
Require both nulls <=10/200 and sum <=18, nondecreasing recovery and the
registered middle minimum. Incomplete, nonfinite or other failures hold
this arm. No human admission from an engineering test.
"""
import numpy as np
from scipy.special import expit
from scipy.stats import t as student
from . import week21_bank as bank
from . import week20_choice as cl
from . import week20_source as source
from .week21_run import need,sha,DESIGN,LOCAL,read

FILES = list(set(bank.FILES + cl.FILES + ['week20_choice.py','../../../docs/design/stage-15/week21/ATOMOXETINE.json']))
HUMAN=False
PEAK=2
DOSES=(.20,.30,.45)

def review(args):
    name=args[0]
    k='c1' if name=='atx' else name
    need(k in ('c1','urai'),'Choice source')
    q=bank.receipt('bind-streams')['checks'][k]
    layout=source.completed('wash01')['checks'][k]
    need(q['frame']['floor'] and layout['eligible'] and layout['n']==q['frame']['whole'],'Contributor frame')
    if k=='c1':
        v=source.completed('version-c1')
        need(v['eligible'] and v['whole'] and v['unknown']==v['conflict']==0,'Treatment key')
    return dict(**bank.review_slice(args),layout=layout['layout'],bind=sha(LOCAL/'bind-streams/BLOCK_DONE.json'))

def ridge(x,y,te):
    # One penalty on unit-scale logits. Pivot in the training split alone.
    keep=cl.identified(x)
    need(x.shape[1]-1 in keep,'Reset or nuisance unidentified')
    a=x[:,keep];p=np.zeros(len(keep))
    for step in range(24):
        mu=expit(a@p)
        delta=np.linalg.solve((a.T*(mu*(1.-mu)))@a + np.eye(len(p)),a.T@(y-mu)-p)
        p+=delta/max(1.,abs(delta).max())
        if abs(delta).max()<1e-7:break
    else:raise ValueError('Fit did not converge')
    return te[:,keep]@p,p[np.argmax(keep)]

def predictors(idx,clock,ev,choice,correct,rt,tonic,phasic,mapping,drug,arm,depth=8,plan=None):
    past=idx[:,None]-np.arange(1,depth+1)
    hx=choice[past]
    weights=np.exp(-.24*np.arange(depth))
    early=hx[:,0]
    memory=hx@weights/np.linalg.norm(weights)
    lag=np.arange(2,depth+1)*weights[1:]
    older=hx[:,1:]@lag/np.linalg.norm(lag)
    z=clock[idx];prev=idx-1;err=1.-correct[prev]
    error=np.abs(ev[prev])*err
    shock=.5*(phasic[prev]+error) if plan is None else phasic[prev]
    zt=tonic[idx];stim=ev[idx];dt=drug[idx]
    nuisance=np.column_stack((np.ones(len(idx)),z,z**2,z**3,mapping[idx],dt,stim,
              memory,err,rt[prev],early,err*early,shock,shock*early,dt*stim,dt*older,
              zt,zt*stim,zt*memory))
    if plan is not None:nuisance=np.column_stack((nuisance,plan))
    global_gain=np.column_stack((shock*stim,shock*memory))
    # The tonic rival is allowed a distinct long-lag modulation.
    tonic_gain=zt*older
    reset=-shock*older
    if arm:
        nuisance=np.column_stack((nuisance,reset,dt*shock,dt*shock*early,dt*shock*stim))
        reset=reset*dt
    return (np.column_stack((nuisance,global_gain)),
            np.column_stack((nuisance,tonic_gain)),
            np.column_stack((nuisance,global_gain,tonic_gain,reset)))

def scores(designs,y,plan):
    rows=[]
    for group in plan:
        diff=np.zeros(2);sg=[];n=0
        for tr,te in group:
            losses=[]
            for i,m in enumerate(designs):
                x=m[tr];u=m[te]
                if i<2:
                    j=cl.identified(x)
                    x=x[:,j];u=u[:,j]
                logits,beta=ridge(x,y[tr],u)
                losses.append((np.logaddexp(0.,logits)-logits*y[te]).sum())
            diff+=np.array(losses[:2])-losses[2]
            n+=len(te);sg.append(beta)
        rows.append([*(diff/n),np.mean(sg)])
    res=np.asarray(rows)
    need(np.isfinite(res).all() and np.all(res.std(0)>1e-12),'Invalid scores')
    return res

def call(v,null):
    t=v.mean(0)/v.std(0,ddof=1)*np.sqrt(len(v))
    cut=student.ppf(.975,len(v)-1)
    return min(t[:2])>cut and (abs(t[2]) if null else t[2])>cut

def simulator(layout,k):
    who,run,t,clock,ordinal,start,lengths,idx,fold=cl.segment(layout)
    plan=list(cl.cvplan(who[idx],fold));n=len(t)
    slots=[np.flatnonzero(ordinal==i) for i in range(max(lengths))]
    lags=np.arange(n)[:,None]-np.arange(1,9)
    ok=(lags>=0)&(run[lags]==run[:,None])&((t[:,None]-t[lags])==np.arange(1,9))
    ok=np.logical_and.accumulate(ok,axis=1)
    w=np.exp(-.24*np.arange(8));w/=np.linalg.norm(w)
    long=w[1:]*np.arange(2,9);long/=np.linalg.norm(long)
    drug=layout[3]-.5 if len(layout)==5 else np.zeros(n)
    mapping=layout[4]*2.-1 if len(layout)==5 else np.zeros(n)
    def trial(i,world):
        r=bank.rng('NV',k,i,world)
        drift=.5*clock+.35*clock**2-.25*clock**3
        tonic=r.normal(size=n)
        for j in slots[1:]:tonic[j]=.92*tonic[j-1]*ok[j,0]+.39*tonic[j]
        ev=r.normal(size=n);noise=r.normal(size=n);rt0=drift+.4*r.normal(size=n)
        rand=r.random(n);arm=k=='atx'
        def generate(dose):
            y=np.zeros(n);correct=np.ones(n);phase=np.zeros(n);rt=np.zeros(n)
            for j in slots:
                past=y[lags[j]]*ok[j]
                err=(1.-correct[j-1])*ok[j,0]
                rt[j]=rt0[j]+.4*err
                shock=.5*(phase[j-1]*ok[j,0]+np.abs(ev[j-1])*err)
                F=.9*ev[j]+.45*(past@w)
                gain=.18*shock if world==0 else .18*tonic[j]
                logit=(F*(1.+gain)+.3*drift[j]+.15*mapping[j]-.17*err*past[:,0]+
                       .12*rt[j-1]*ok[j,0]+.10*drug[j]*ev[j])
                reset=.15+dose*drug[j] if arm else dose
                logit-=reset*shock*(past[:,1:]@long)
                y[j]=2.*(rand[j]<expit(logit))-1.
                correct[j]=(y[j]*ev[j]>0)
                phase[j]=.7*noise[j]+.4*(1.-correct[j])+.3*rt[j]
            X=predictors(idx,clock,ev,y,correct,rt,tonic,phase,mapping,drug,arm)
            return call(scores(X,.5*(1.+y[idx]),plan),dose==0)
        return generate
    def panel(i):
        gen=trial(i,2)
        return [trial(i,0)(0.),trial(i,1)(0.),*[gen(d) for d in DOSES]]
    return panel

def fixture():
    r=bank.rng('nv fixture')
    n=600
    x=np.c_[np.ones(n),r.normal(size=(n,3))]
    y=(r.random(n)<expit(x[:,-1]*1.8)).astype(float)
    _,b=ridge(x,y,x[:5]);_,c=ridge(x,1-y,x[:5])
    idx=np.arange(9,300,10);a=[r.normal(size=n) for _ in range(9)]
    plain=predictors(idx,*a,False)[-1]
    a[6][idx]+=111.
    changed=predictors(idx,*a,False)[-1]
    z=np.arange(19)*.01+1
    plus=np.c_[z,z,-z]
    return bool(cl.fixture() and b>0 and abs(b+c)<1e-9 and np.array_equal(plain,changed)
                and call(plus,True) and not call(plus,False) and not call(-plus,False))

def execute(d,rec):
    name=rec['args'][0]
    p=source.LOCAL/'wash01/work'/(('c1' if name=='atx' else name)+'.npy')
    need(sha(p)==rec['parameters']['layout'],'Choice map changed')
    return bank.run(d,rec,simulator(np.load(p,allow_pickle=False),name),185,DOSES)
