"""Player history rivals on the locked returner grid.
DESIGN CHECK (2026-12-20)
Lessons read: LESSONS sections 2 to 5 and CONTROLS section 1.
Gates, null/alternative/direction: under the null a redundant interaction
cannot improve optimal expected log loss. Under the alternative the player's
own earlier direction reduces held loss more than a matched donor does.
Failure direction: leaking later choices makes the apparent gain too high.
Missing later plays can bias the estimated return in either direction.
Verdict bands per arm, exhaustive: fail broken support, fits or clocks.
Under 20 players give counts only. Every other result stays descriptive.
"""
from pathlib import Path
from time import perf_counter

import numpy as np
from scipy.special import expit
from scipy.spatial import cKDTree
from sklearn.linear_model import LogisticRegression
from runners.stage14.common import atomic
from . import week14_scaled as scaled
from .week14 import REPO, DESIGN, STATE, read, require, rng, report, digest, freeze
from .week14_common import interval, means

windows = scaled.windows
g = windows.g
T = np.arange(12,29)
C = (.003,.3)


def inputs(u):
    return {**scaled.inputs(u),Path(scaled.__file__):None,DESIGN/'HISTORY.md':None,
            **{REPO/('tools/week14_'+name+'.py'):None for name in
               ('reserve','sunday','revisions','spans','decisions','paired','history')}}


def prior_plays(x,start,count):
    # Exclude the target play before accumulating across later plays of the same person.
    ids = np.repeat(np.arange(len(start)), count-3)
    offset = np.arange(len(ids))-np.repeat(np.cumsum(count-3)-(count-3),count-3)
    index = start[ids]+3+offset
    sums = np.vstack([np.zeros(2),np.cumsum(x[:,:,6:8].sum(1),axis=0)])
    averages = (sums[index]-sums[start[ids]])/(30*(offset+3))[:,None]
    return ids,offset,index,averages


def prefix(plays, v):
    actions = plays[:,:,6]
    pay = plays[:,:,7]
    flags = ((v[:,:,3]>0)*4 + (v[:,:,4]>0)*2 + (v[:,:,2]>0)).astype(int)
    lags = np.stack([actions[:,T-j] for j in range(1,13)],axis=-1)
    fast,slow = [np.average(lags,axis=-1,weights=rate**np.arange(12)) for rate in (.5,.9)]
    retrieve = []
    for j in T:
        same = flags[:,:j]==flags[:,j,None]
        retrieve.append(((same*actions[:,:j]).sum(1)+1)/(same.sum(1)+2))
    path = np.stack([actions.cumsum(1)[:,T-1]/T,fast,slow,np.stack(retrieve,axis=1),
                     pay.cumsum(1)[:,T-1],(lags[:,:,0]==lags[:,:,1]).astype(float),
                     (pay[:,T-1]<0)*lags[:,:,0]],axis=-1)
    return np.concatenate([path,lags],axis=2)


def fixture(u):
    a = np.zeros((9,30,10))
    a[:,:,3]=2
    a[0,:,6]=1
    a[0,:,7]=2
    a[3,11,6]=1
    ids,off,ix,avg = prior_plays(a,np.array([0,5]),np.array([5,4]))
    require(ix.tolist()==[3,4,8] and abs(avg[0,0]-1/3)<1e-12 and not avg[-1].any(),'Play boundary')
    before = prefix(a,g.offers(a))
    b = a.copy()
    b[:,12:,6:8]=1
    require(np.array_equal(before[:,0],prefix(b,g.offers(b))[:,0]),'Future outcome')
    require(not np.array_equal(before[:,1],prefix(b,g.offers(b))[:,1]),'Visible action')
    require(scaled.clocks(a,(1,),False)[0][3,0]==1,'Sign')
    return dict(history=True, boundary=True, visible=True, time=windows.fixture(u)['window'])


def surfaces(hist, v, z, ids, train):
    x = v[train].reshape(-1,v.shape[-1])
    y = hist[:,:,6]
    mu = x.mean(0)
    sd = np.maximum(x.std(0),1.e-5)
    fit = LogisticRegression(C=1,tol=1.e-7,max_iter=400).fit((x-mu)/sd,y[train].ravel())
    require(max(fit.n_iter_)<400,'Policy convergence')
    b = fit.coef_[0]/sd
    a = fit.intercept_[0]-mu@b
    prob = expit(v@b+a)
    signal = []
    for sl in (slice(0,30),slice(30,90)):
        p = prob[:,sl]
        info = (p*(1-p)).sum(1)
        score = (y[:,sl]-p).sum(1)
        var = max(.0001,np.mean(((score**2-info)/info**2)[train]))
        signal.append((score/(info+1/var),info))
    (early,precision),(recent,_) = signal
    match = np.column_stack([recent,y[:,30:].mean(1),v[:,:30,2].mean(1),v[:,:30,1].mean(1),
                             precision,prob[:,:30].var(1)])
    scaled_match = (match-match[train].mean(0))/np.maximum(.00001,match[train].std(0))
    pool = np.flatnonzero(train)
    nearest = pool[cKDTree(scaled_match[train]).query(scaled_match,k=2)[1]]
    donor = np.where(nearest[:,0]==np.arange(len(early)),nearest[:,1],nearest[:,0])
    require(train[donor].all() and (donor!=np.arange(len(early))).all(),'Donor eligibility')
    eta = z[:,T]@b+a
    r = expit(eta+recent[ids,None])
    e = expit(eta+early[ids,None])
    other = expit(eta+early[donor[ids],None])
    return tuple(t.ravel() for t in (r,e-r,other-r,expit(eta)-r))


def fit(x,y,tr,te,c):
    mu = x[tr].mean(0)
    sd = np.maximum(1.e-7,x[tr].std(0))
    model = LogisticRegression(C=c,max_iter=800,tol=1.e-7).fit((x[tr]-mu)/sd,y[tr])
    require(max(model.n_iter_)<800,'Choice convergence')
    z = model.decision_function((x[te]-mu)/sd)
    return np.logaddexp(0,z)-y[te]*z,float(model.coef_[0,-1]/sd[-1])


def run(u,d):
    name = u.split('-')[-1]
    start_time = perf_counter()
    x,start,count,allcount = g.data()
    require(np.isfinite(x[:,:,6:8]).all() and np.isin(x[:,:,6],[0,1]).all(),'Prior plays')
    ids,offset,index,averages = prior_plays(x,start,count)
    hist = x[start[:,None]+np.arange(3)].reshape(len(start),90,-1)
    v = g.offers(hist)
    plays = x[index]
    z = g.offers(plays)
    past = prefix(plays,z)
    p = np.repeat(ids,len(T))
    y = plays[:,T,6].ravel()
    shock,bet = scaled.clocks(plays,windows.WINDOWS[name],False)
    shock = shock.ravel()
    gamble = bet.ravel()
    require(len(y)==359227 and len(start)==4240 and np.isin(y,[0,1]).all(),'Common panel')
    folds = rng('game',0).permutation(len(start))%5
    last = plays[:,T-1,6].ravel()
    amount = plays[:,T-1,7].ravel()
    current = z[:,T,:].reshape(len(y),-1)
    fixed = np.column_stack([current,z[:,T-1,:].reshape(len(y),-1),last,amount,
        past[:,:,4].ravel(),np.repeat(offset,len(T)),np.tile(T,len(ids)),shock,abs(shock),gamble,
        shock*last,shock*current[:,2],last*amount,past[:,:,-12:-7].mean(2).ravel()])
    extra = np.column_stack([np.repeat(averages,len(T),axis=0),past[:,:,:4].reshape(len(y),-1),
                            past[:,:,5:].reshape(len(y),-1),shock*current[:,0],shock*current[:,1]])
    def designs(train):
        recent,own,other,common = surfaces(hist,v,z,ids,train)
        base = np.column_stack([fixed,recent,own,other,shock*recent])
        # Include lapse and population displacement under signed and absolute shocks respectively.
        rich = np.column_stack([base,extra,shock*common,abs(shock)*(.5-recent),shock*past[:,:,3].ravel()])
        opposition = (own*common<0)&(own*(.5-recent)<0)&(own*other<0)&(shock!=0)
        return (base,rich),own,other,opposition
    rev = read(STATE/'reviews'/read(d/'RESERVATION.json')['review']['review'])
    pin = digest([u,rev['pins']])
    results = []
    for k in range(5):
        target = d/f'fold-{k}.json'
        old = d.parent/u/target.name
        if old.exists():
            rec = read(old)
            require(rec['pin']==pin and rec['fold']==k and rec['digest']==digest(rec['body']),'Changed fold')
        else:
            outer = folds==k
            inner = folds==((k+1)%5)
            train = ~(inner|outer)
            routes,_,_,_ = designs(train)
            trials = []
            for model,design in enumerate(routes):
                for c in C:
                    ll,_ = fit(design,y,train[p],inner[p],c)
                    trials.append((float(means(ll,p[inner[p]]).mean()),model,c))
            _,model,c = min(trials)
            del routes,design
            routes,own,other,opp = designs(~outer)
            te = outer[p]
            use = routes[model]
            vals,opposed,coefs = [],[],[]
            for term in (None,own,other):
                design = use if term is None else np.column_stack([use,shock*term])
                ll,coef = fit(design,y,~te,te,c)
                vals.append(means(ll,p[te]).tolist())
                opposed.append(means(ll[opp[te]],p[te&opp]).tolist() if (te&opp).any() else [])
                coefs.append(coef)
            body = dict(model=model,c=c,loss=vals,opposed=opposed,n=int((te&opp).sum()),
                        people=np.flatnonzero(outer).tolist(),own=coefs[1],donor=coefs[2])
            rec = dict(pin=pin,fold=k,digest=digest(body),body=body)
        freeze(target,rec)
        results.append(rec['body'])
        atomic(d/'progress-history.json',dict(finished=k+1,total=5,wall=perf_counter()-start_time))
    require(sorted(i for b in results for i in b['people'])==list(range(len(start))),'Player coverage')
    rows = [['Players',len(start),'players'],['Decisions',len(y),'decisions'],
            ['Prior to filter',len(allcount),'players'],['Opposed nonzero shocks',sum(r['n'] for r in results),'decisions'],
            ['Full history selected',sum(r['model'] for r in results),'folds']]
    sizes,cis = {},{}
    for key,label in [('loss','All'),('opposed','Opposed')]:
        values = np.column_stack([np.asarray(r[key]) for r in results])
        require(np.isfinite(values).all(),'Finite losses')
        n = values.shape[1]
        rows.append([label+' contributors',n,'players'])
        if n<20:
            continue
        for j,tag in enumerate((' rival',' personal',' donor')):
            rows.append([label+tag+' loss',float(values[j].mean()),'nats per decision'])
        for j,tag in [(0,' personal gain'),(2,' advantage over donor')]:
            dif = values[j]-values[1]
            rows.append([label+tag,float(dif.mean()),'nats per decision'])
            sizes[label+tag]=n
            cis[label+tag]=interval(dif,u+tag+label)
    for i,r in enumerate(results,1):
        for key in ('model','c','own','donor'):
            rows.append([f'Fold {i} '+key,r[key],'full history indicator' if key=='model' else 'ridge C' if key=='c' else 'logit coefficient'])
    return report('Does a personal feedback interaction beat a selected history rival on the '+name+' clock?',
        'Returning game players with at least four plays. Hold out people. Evaluate trials 13 through 29 from play four onward on the original scaled panel.',
        'Use earlier offers and choices to estimate early and replacement policies. Choose a short or fuller history model and penalty in an inner person fold. Rebuild using the other four folds. Compare personal and donor displacements interacted with the signed draw. Resample 2,000 player means. Opposed requires a nonzero shock and disagreement with population, chance and donor.',
        rows,('The future draw is unavailable at choice time. This is a timing falsification only. ' if name=='lead' else '')+
        'Decisions after return are selected. Donors share a training pool. Intervals describe the evaluated players conditional on the fitted policies. No causal, effort or retrieval claim.',
        sizes=sizes,intervals=cis)
