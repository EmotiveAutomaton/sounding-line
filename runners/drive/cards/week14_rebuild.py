"""CHECK14 independent reconstruction of the five phone-task clocks.
DESIGN CHECK (2026-12-19)
Lessons read: LESSONS sections 2, 3, 4 and 5, CONTROLS section 1.
Gates, null/alternative/direction: under the null the two solvers agree.
Under the alternative, a split, clock or estimator mismatch changes the sign.
Failure direction: a leak of later outcomes inflates the gain above the
reference. Excess shrinkage can depress the gain below the reference.
Verdict bands per arm, exhaustive: quarantine disagreement, unresolved if
incomplete, technical agreement only for matched counts, signs and rounding.
"""
from pathlib import Path
import numpy as np
from scipy.special import expit
from scipy.spatial.distance import cdist
from runners.stage14.common import atomic
from .week14 import STATE, RAW, DESIGN, REPO, read, freeze, digest, report, require, rng, result

CLOCKS={'immediate':[1], 'lead':[-1], 'short':[2,3], 'middle':list(range(4,9)), 'recovery':list(range(9,13))}

def inputs(u):
    from . import week11_ih_7 as aq
    source=aq.design('U10-AQ7-bind')
    return {**{p:source['expected'].get(str(p)) for p in source['inputs']},
            Path(aq.__file__):None,DESIGN/'WINDOWS.md':None,DESIGN/'CHECK_WINDOWS.md':None,
            REPO/'tools/week14_next.py':None}

def roster(raw):
    ids=raw['person'].reshape(-1)
    counters=raw['counter'].reshape(-1)
    valid=raw['repeat_eligible'].reshape(-1).astype(bool)
    groups={}
    for j,i in enumerate(ids):groups.setdefault(i,[]).append(j)
    index=[]
    counts=[]
    for i in sorted(groups):
        ix=groups[i]
        if not valid[ix].all() or len(ix)<4:continue
        ix.sort(key=counters.__getitem__)
        require(len(set(counters[ix]))==len(ix),'Duplicate counter')
        index.extend(ix)
        counts.append(len(ix))
    return raw['plays'][index],np.array(counts)

def surface(a):
    b,h,l=np.moveaxis(a[...,2:5],-1,0)
    gap=(h+l)*.5-b
    spread=h-l
    return np.stack((gap,spread,b,h<=0,l>=0,gap*(h<=0),gap*(l>=0),
                     spread*gap,b*spread),axis=-1)

def solve(features,response,c):
    center=features.mean(0)
    scale=features.std(0).clip(1e-7)
    X=np.column_stack((np.ones(len(features)),(features-center)/scale))
    beta=np.zeros(X.shape[1])
    penalty=np.full(len(beta),1./c)
    penalty[0]=0.
    for _ in range(45):
        pr=expit(X@beta)
        gradient=X.T@(pr-response)+penalty*beta
        if abs(gradient).max()<1e-9*len(response):break
        weights=pr*(1.-pr)
        hessian=X.T@(X*weights[:,None])+np.diag(penalty)
        beta-=np.linalg.solve(hessian,gradient)
    else:raise ValueError('IRLS did not converge')
    b=beta[1:]/scale
    return beta[0]-center@b,b

def means(loss,ids):
    _,j=np.unique(ids,return_inverse=True)
    return np.bincount(j,weights=loss)/np.bincount(j)

def shocks(a,clock):
    ix=np.arange(12,29)
    values=[]
    active=[]
    for lag in CLOCKS[clock]:
        p=a[:,ix-lag]
        bet=p[:,:,6]==1
        values.append(np.where(bet,(p[:,:,3]+p[:,:,4])/2-p[:,:,7],0.))
        active.append(bet)
    return np.mean(values,axis=0).reshape(-1),np.mean(active,axis=0).reshape(-1)

def design(a,counts,clock):
    n=len(counts)
    groups=np.split(a,np.cumsum(counts)[:-1])
    first=np.stack([v[:3].reshape(90,-1) for v in groups])
    future=np.concatenate([v[3:] for v in groups])
    require(np.isin(a[:,:,6],[0,1]).all() and np.all(a[:,:,0]==np.arange(1,31)),'Invalid support')
    splits=rng('game',0).permutation(n)%5
    persons=np.repeat(np.arange(n),counts-3)
    trials=np.arange(12,29)
    history=surface(first)
    policy=first[:,:,6]
    offers=surface(future)
    current=offers[:,trials].reshape(-1,9)
    key=np.repeat(persons,17)
    pred=np.empty((len(key),3))
    for k in range(5):
        fit=splits!=k
        ids=np.flatnonzero(~fit)
        bias,b=solve(history[fit].reshape(-1,9),policy[fit].reshape(-1),1.)
        prob=expit(bias+history@b)
        effects=[]
        for sl in [slice(30),slice(30,90)]:
            cur=prob[:,sl]
            info=(cur*(1-cur)).sum(1)
            err=(policy[:,sl]-cur).sum(1)
            variance=max(.0001,((err**2-info)/info**2)[fit].mean())
            effects.append(err/(info+1/variance))
        early,recent=effects
        features=np.column_stack((recent,policy[:,30:].mean(1),history[:,:30,0].mean(1),prob[:,:30].var(1),info))
        dist=cdist(features[ids]/features[fit].std(0).clip(.0001),features[ids]/features[fit].std(0).clip(.0001))
        np.fill_diagonal(dist,np.inf)
        donor=ids[dist.argmin(axis=1)]
        require(np.all(ids!=donor),'Self match')
        offsets=np.empty(n)
        offsets[ids]=early[donor]
        mask=splits[key]==k
        person=key[mask]
        pred[mask]=expit((bias+current[mask]@b)[:,None]+np.column_stack((recent[person],early[person],offsets[person])))
    recent=pred[:,0]
    own=pred[:,1]-recent
    donor=pred[:,2]-recent
    innovation,opportunity=shocks(future,clock)
    last=future[:,trials-1,6].ravel()
    payment=future[:,trials-1,7].ravel()
    history_rate=np.stack([future[:,t-5:t,6].mean(1) for t in trials],axis=1).ravel()
    baseline=np.column_stack((current,offers[:,trials-1].reshape(-1,9),recent,own,donor,last,payment,
        future[:,:,7].cumsum(1)[:,trials-1].ravel(),np.repeat(np.concatenate([np.arange(i-3) for i in counts]),17),
        np.tile(trials,len(future)),innovation,np.abs(innovation),opportunity,innovation*recent,
        innovation*last,innovation*current[:,0],last*payment,history_rate))
    return baseline,future[:,trials,6].ravel(),key,splits,own*innovation,donor*innovation,int((opportunity>0).sum())

def fit_one(A,y,people,folds,k):
    test=folds[people]==k
    valid=folds[people]==(k+1)%5
    def evaluate(training,holdout,c):
        intercept,weights=solve(A[training],y[training],c)
        logit=intercept+A[holdout]@weights
        return means(np.logaddexp(0,(1-2*y[holdout])*logit),people[holdout])
    grid=10.**np.arange(-5,3)
    errors=[evaluate(~(test|valid),valid,c).mean() for c in grid]
    return evaluate(~test,test,grid[np.argmin(errors)])

def fixture(u):
    gen=rng('check14-fixture')
    a=gen.normal(size=(120,30,10))
    a[:,:,0]=np.arange(1,31)
    a[:,:,6]=gen.integers(2,size=(120,30))
    a[:,:,3]=2
    a[:,:,4]=-1
    a[:,11,6:8]=[1,-1]
    require(np.all(shocks(a,'immediate')[0][::17]==1.5),'Wrong adverse sign')
    x2=a.copy()
    x2[:,13:,7]+=2
    require(np.array_equal(shocks(a,'short')[0][::17],shocks(x2,'short')[0][::17]),'Future entered')
    b,y,person,f,own,donor,_=design(a,np.full(30,4),u.split('-')[-1])
    loss=fit_one(np.column_stack((b,own)),y,person,f,0)
    require(len(loss)==6 and np.isfinite(loss).all(),'Held loss')
    i,s=solve(np.zeros((8,1)),np.array([0,0,1,1,1,1,1,1]),1.)
    require(abs(expit(i)-.75)<1e-8 and not s.any(),'Intercept or penalty')
    return dict(known=True,people=30,held=6)

def run(u,d):
    from . import week11_ih_7 as aq
    clock=u.split('-')[-1]
    with np.load(aq.game.SRC/'task.npz',allow_pickle=False) as raw:
        a,n=roster(raw)
    b,y,person,f,own,donor,exposures=design(a,n,clock)
    del a
    pins=digest(read(STATE/'reviews'/read(d/'RESERVATION.json')['review']['review'])['pins'])
    losses=np.full((3,len(n)),np.nan)
    for i,extra in enumerate([None,own,donor]):
        A=b if extra is None else np.column_stack((b,extra))
        for k in range(5):
            name=f'check-{i}-{k}.json'
            old=RAW/u/name
            if old.exists():
                rec=read(old)
                require(rec['pin']==pins and rec['id']==name and digest(rec['v'])==rec['hash'],'Changed checkpoint')
            else:
                v=fit_one(A,y,person,f,k).tolist()
                rec=dict(pin=pins,id=name,v=v,hash=digest(v))
            freeze(d/name,rec)
            losses[i,f==k]=rec['v']
            atomic(d/'progress-checks.json',dict(finished=i*5+k+1,total=15))
    require(np.isfinite(losses).all(),'Incomplete panel')
    summary={'Players':len(n),'Decisions':len(y),'With observed gamble':exposures,
             'Direct loss':float(losses[0].mean()),'Own gain':float((losses[0]-losses[1]).mean()),
             'Own advantage over donor':float((losses[2]-losses[1]).mean())}
    freeze(d/'REBUILT.json',summary)
    prior={k:v for k,v,_ in result('OVERLAY-'+clock)['rows']}
    counts=all(summary[k]==prior[k] for k in list(summary)[:3])
    numerics=all(round(summary[k],3)==round(prior[k],3) and np.sign(summary[k])==np.sign(prior[k]) for k in list(summary)[3:])
    rows=[['Exact support agreement',int(counts),'indicator'],['Rounded losses and signs agree',int(numerics),'indicator'],
          ['Players',len(n),'players'],['Decisions',len(y),'choices'],['Decisions with gamble',exposures,'choices']]
    for k in list(summary)[3:]:
        rows.extend([['Rebuilt '+k,summary[k],'nats per decision'],['Difference in '+k,summary[k]-prior[k],'nats per decision']])
    return report('Does the independent '+clock+' clock refit agree?',
        'Rutledge repeat players with four or more plays. Common trials 13 to 29 after play three.',
        'Rebuild from counters and raw fields, enumerate donor distances and fit penalized logistic models by IRLS. Compare the full panel only after saving the reconstruction.',
        rows,('Technical agreement only. The same people contribute to both fits.' if counts and numerics else 'Quarantine this clock. Check membership, donor assignment and numerical tolerances before interpretation.'))
