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
from scipy.optimize import minimize
from scipy.stats import t
from . import week22_bank as b,week22_stats as st,week20_source as src
from .week22_bank import need,read,sha,rng,STAGE

HUMAN=False
PEAK=2
FILES=['week22_stats.py',*src.BASE,'week20_frames.py']
SIZES={'0019':300,'0036':96,'c1':19,'urai':27}

def design(k):
    if k=='0036':
        entry=[v for v in read(src.path('open/openesm-0036/SOURCE.json'))['local_files']
               if v['path'].endswith('_ts.tsv')]
        need(len(entry)==1 and entry[0]['path'].startswith('open/openesm-0036/raw/'),'Clock identity')
        return src.pin(entry[0])
    old=STAGE/'WEEK20/private/workstation'
    job=old/('time02' if k=='0019' else 'wash01')
    done=read(job/'BLOCK_DONE.json')
    need(not done['human_fold'] and sha(job/'RESULT.json')==done['result'],'Layout parent')
    check=read(job/'RESULT.json')['checks'][k]
    p=job/'work'/(k+('.npz' if k=='0019' else '.npy'))
    need(sha(p)==check['mask' if k=='0019' else 'layout'],'Clock hash')
    return p

def review(args):
    need(len(args)==1 and args[0]in SIZES,'OT scope')
    need(args[0]=='0036','Diary clock correction only')
    k=args[0]
    return dict(minutes=[180,360],mask=sha(design(k)),source=k,population=SIZES[k],exposure='synthetic',
                endpoints='bounded POMP' if k.isdigit() else 'continuous decision propensity, synthetic feasibility only',
                dose=[.30,.30,.24],scale='log variance',minutes_tau=180)

def prior_rows(k):
    p=design(k)
    if k=='0019':
        with np.load(p,allow_pickle=False) as z:
            who,dt=z['person'],z['dt']
            ok=z['same'] & np.isfinite(dt) & (dt>=30) & (dt<=180)
            need(ok.sum()>0 and np.sum(z['same'])==164,'Ordered frame')
            return who[ok],dt[ok],None
    if k=='0036':
        # No item field, transcript, demographics or response value is projected.
        import pandas as pd
        cols=['id','creation_time','completion_time','day','beep']
        a=pd.read_csv(p,sep='\t',usecols=cols,dtype=str)
        need(len(a)==2973 and len(a.id.unique())==96,'Clock count')
        start=pd.to_datetime(a.creation_time,errors='coerce',format='mixed')
        end=pd.to_datetime(a.completion_time,errors='coerce',format='mixed')
        gap=start.diff().dt.total_seconds()/60.
        who=pd.factorize(a.id)[0]
        # This dictionary says no beep number was supplied. Use adjacent
        # observed reports only, rejecting ties, overlaps and disorder.
        need(pd.to_numeric(a.beep,errors='coerce').isna().all(), 'Unexpected ordinal')
        comparable=a.id.eq(a.id.shift())&a.day.eq(a.day.shift())
        invalid=comparable & (gap.isna() | (gap<=0))
        ok=(a.id.eq(a.id.shift()) & a.day.eq(a.day.shift()) & start.dt.date.eq(start.dt.date.shift())
            & ~invalid & ~invalid.shift(1,fill_value=False)
            & gap.between(180,360) & (end.shift()<=start) & (end>=start)
            & (end.shift()>=start.shift()))
        return who[ok],gap[ok].to_numpy(),None
    from .week20_frames import laggable
    layout=np.load(p,allow_pickle=False)
    who,block,trial=layout[:3]
    ok=laggable(block,trial,8)
    need(ok.sum()=={'c1':70144,'urai':55283}[k] and len(set(block))=={'c1':462,'urai':1350}[k],'Trial frame')
    # The old factorized treatment is used only as a two-level simulation layout.
    # It cannot identify the drug sign in a human evaluation.
    return who[ok],np.zeros(ok.sum()),(layout[3,ok].astype(float)*2-1 if k=='c1' else None)

def matrices(prior,low,dt):
    elapsed=np.exp(-dt/180)
    pos=np.maximum(prior,0)*elapsed
    neg=np.minimum(prior,0)*elapsed
    nuisance=[np.ones(len(low)),pos,neg,low]
    if np.ptp(elapsed)>0:
        nuisance.extend([elapsed,elapsed*low])
    X=np.column_stack([*nuisance,low*pos,low*neg])
    D=np.column_stack([np.ones(len(low)),abs(prior),low])
    need(np.linalg.matrix_rank(X)==X.shape[1], 'No independent variation')
    return X,D

def mle(x,d,y):
    p=x.shape[1]
    def fun(par):
        ls=d@par[p:]/2
        ll,sm,sl=st.tobit(y,x@par[:p],ls)
        return -ll.mean(),-np.r_[x.T@sm,d.T@sl/2]/len(x)
    init=np.zeros(p+d.shape[1])
    init[0]=.5
    init[p]=-3.2
    fit=minimize(fun,init,jac=True,method='L-BFGS-B',bounds=[(-3,3)]*p+[(-7.,-.5),(-2.,2.),(-2.,2.)],
                 options=dict(ftol=1.e-11,gtol=1.e-6,maxiter=180))
    need(fit.success and np.isfinite(fit.fun),'Tobit optimization')
    return fit.x

def censored_influence(g,folds,x,d,y):
    # Cross-fit a one-step estimate. Each held correction uses the TRAINING
    # likelihood curvature, including both boundary point masses.
    p=x.shape[1]
    out=np.empty((len(y),3))
    for f in range(5):
        take=folds!=f
        beta=mle(x[take],d[take],y[take])
        def scores(v):
            _,mu,ls=st.tobit(y,x@v[:p],d@v[p:]/2)
            return np.column_stack([x*mu[:,None],d*ls[:,None]/2])
        H=np.empty((len(beta),len(beta)))
        for j,e in enumerate(np.eye(len(beta))*1.e-5):
            H[:,j]=((scores(beta-e)-scores(beta+e))[take]).mean(0)/2.e-5
        idx=[p-2,p-1,len(beta)-1]
        out[~take]=beta[idx]+scores(beta)[~take]@np.linalg.solve(H.T,np.eye(len(beta))[:,idx])
    return st.mean(g,out)

def continuous_influence(g,folds,x,d,y):
    # Lossless fold cross-products for a continuous, uncensored decision measure.
    out=np.empty((len(y),y.shape[1],3))
    for f in range(5):
        tr=folds!=f
        X=x[tr]
        gram=X.T@X
        beta=np.linalg.solve(gram,X.T@y[tr])
        r=y-x@beta
        scale=d[tr]
        gg=scale.T@scale
        # Squared errors are the variance score. Use a log link with unit
        # intercept and one Newton step on each training fold.
        variance=r*r
        coeff=np.linalg.solve(gg,scale.T@(variance[tr]-1))
        for _ in range(4):
            ratio=variance/np.exp(d@coeff)
            coeff+=np.linalg.solve(gg,scale.T@(ratio[tr]-1))
        step=x[~tr]@np.linalg.solve(gram/len(X),np.eye(x.shape[1])[:,-2:])
        out[~tr,:,:2]=beta[-2:].T+step[:,None,:]*r[~tr,:,None]
        h=d[~tr]@np.linalg.solve(gg/len(X),np.eye(3)[:,-1])
        out[~tr,:,2]=coeff[-1]+h[:,None]*(variance[~tr]/np.exp(d[~tr]@coeff)-1)
    return st.mean(g,out)

def detect(values):
    need(np.isfinite(values).all(),'Finite scores')
    threshold=t.ppf(.975,len(values)-1)
    return (values.mean(0)*np.sqrt(len(values))>threshold*values.std(0,ddof=1)).all(-1)

def panel(key,index,g,folds,dt,treat):
    r=rng('OT',key,index)
    n=len(g)
    low=treat if treat is not None else r.uniform(-1.,1.,n)
    prior=r.uniform(-1.,1.,n)
    x,d=matrices(prior,low,dt)
    u=.07*r.normal(size=g.max()+1)[g]
    base=u+.17*low+.14*(x[:,1]+x[:,2])+.09*np.exp(-dt/180)
    if np.ptp(dt)>0:base+=.06*np.exp(-dt/180)*low
    noise=r.normal(size=n)
    v=noise*np.exp(.5*(.16*abs(prior)+.24*low))
    yy=np.stack([base+v+.30*x[:,-1],base+v,base+v+.30*(x[:,-1]+x[:,-2])],axis=1)
    if key.isdigit():
        y=np.clip(.5+.22*yy,0,1)
        return [detect(censored_influence(g,folds,x,d,z)) for z in y.T]
    return detect(continuous_influence(g,folds,x,d,yy))

def fixture():
    a=np.linspace(-1,1,200)
    x,d=matrices(a,np.sin(a*14),np.arange(len(a)))
    need((x[a<0,1]==0).all() and (x[a>0,2]==0).all(),'Sign')
    try:matrices(np.sign(a),np.sin(a*14),np.zeros(len(a)))
    except ValueError:pass
    else:raise ValueError('Binary alias allowed')
    return st.fixture() and b.fixture()

def execute(directory,rec):
    k=rec['args'][0]
    who,dt,arm=prior_rows(k)
    ids,g=np.unique(who,return_inverse=True)
    frame=dict(people=len(ids),pairs=len(g),history_shape=bool(len(ids) and src.history(range(SIZES[k]),[],[ids])),
               qualification='clock and synthetic feasibility only',prior_history_verified=False)
    if len(ids)<11 or len(g)<40:
        return dict(metadata=frame,qualified=False,hold='Insufficient ordered support',human_fold=False,release=False)
    f=st.folds(g,k)
    return b.bank(directory,k,['negative_only','drift','signed_leak'],
                  lambda i:panel(k,i,g,f,dt,arm),2,frame)
