"""Return selection on the first evaluated play of the game.
DESIGN CHECK (2026-12-20)
Lessons read: LESSONS sections 2 to 5 and CONTROLS section 1.
Gates, null/alternative/direction: under the null a redundant interaction
cannot lower optimal held loss. Under the alternative the personal response
beats the full rival and a donor after matching the exposure horizon.
The direction of this error is a false positive if unusually predictable
players return disproportionately. Excluding other players can push the
estimate too low if those with larger differences tend to leave instead.
Verdict bands per arm, exhaustive: hold invalid panel, fit or bound. Below
20 contributors only report counts. All other outcomes are descriptive.
"""
from pathlib import Path
from time import perf_counter
import numpy as np
from sklearn.linear_model import LogisticRegression
from . import week14_history as h
from .week14_history import (scaled, windows, g, T, REPO, DESIGN, STATE, read, require,
                             rng, report, digest, freeze, interval, means, surfaces, atomic)

GRID = tuple(10.**i for i in range(-4,4))
LIMIT = float(np.log(99.))


def inputs(u):
    return {**h.inputs(u),Path(h.__file__):None,DESIGN/'RETURN_SELECTION.md':None,
            REPO/'tools/week14_placebo.py':None,REPO/'tools/week14_displacement.py':None,
            REPO/'tools/week14_retention.py':None}


def bounded(difference, n):
    missing = n-len(difference)
    require(missing>=0 and np.max(np.abs(difference))<=LIMIT+1.e-12,'Invalid attrition bound')
    return [(difference.sum()+sign*missing*LIMIT)/n for sign in (-1,1)]


def predictors(hist):
    v = g.offers(hist)
    series = np.stack([hist[:,:,6],hist[:,:,7],v[:,:,0],v[:,:,1],v[:,:,2],
                       hist[:,:,6]*(hist[:,:,7]<0),hist[:,:,6]*v[:,:,2]],axis=2)
    return series.reshape(len(hist),3,30,-1).mean(2).reshape(len(hist),-1)


def fixture(u):
    a = np.zeros((2,120,10))
    x = predictors(a[:,:90])
    a[:,90:] = 4
    require(np.array_equal(x,predictors(a[:,:90])),'Fourth play visible')
    require(bounded(np.array([.5,-.5]),2)==[0.,0.] and
            np.allclose(bounded(np.array([0.]),2),[-LIMIT/2,LIMIT/2]),'Lost support')
    return dict(**h.fixture(u),bounded=True,grid=len(GRID))


def loss(X,y,tr,te,c):
    a = X[tr]
    mu,sd = a.mean(0),np.maximum(1.e-7,a.std(0))
    fit = LogisticRegression(C=c,max_iter=800,tol=1.e-7).fit((a-mu)/sd,y[tr])
    require(max(fit.n_iter_)<800,'Choice convergence')
    z = fit.decision_function((X[te]-mu)/sd)
    return np.logaddexp(0,(1-2*y[te])*np.clip(z,-LIMIT,LIMIT))


def weighted(v,w,u):
    gen = rng(u,'weights')
    group = []
    for _ in range(20):
        i = gen.integers(0,len(v),size=(100,len(v)))
        group.extend(((v[i]*w[i]).sum(1)/w[i].sum(1)).tolist())
    return list(map(float,np.quantile(group,[.025,.975])))


def run(u,d):
    name = u.split('-')[-1]
    t = perf_counter()
    x,start,count,allcount = g.data()
    third = (np.cumsum(allcount)-allcount)[allcount>=3]
    returned = allcount[allcount>=3]>=4
    require(np.array_equal(start,third[returned]) and len(start)==4240 and (~returned).sum()>=20,'Risk set')
    allhist = x[third[:,None]+np.arange(3)].reshape(len(third),90,-1)
    features = predictors(allhist)
    hist = allhist[returned]
    plays = x[start+3]
    v,z = g.offers(hist),g.offers(plays)
    ids = np.arange(len(start))
    p = np.repeat(ids,len(T))
    past = h.prefix(plays,z)
    y = plays[:,T,6].ravel()
    require(len(y)==72080 and np.isin(y,[0,1]).all(),'Play four')
    q,bet = scaled.clocks(plays,windows.WINDOWS[name],False)
    q = q.ravel()
    cur = z[:,T].reshape(len(y),-1)
    last = plays[:,T-1,6].ravel()
    fixed = np.column_stack([cur,z[:,T-1].reshape(len(y),-1),np.tile(T,len(start)),q,abs(q),
        bet.ravel(),last,plays[:,T-1,7].ravel(),past.reshape(len(y),-1),q*last,q*cur[:,0],
        q*cur[:,1],q*cur[:,2],np.repeat(features[returned],len(T),axis=0)])
    folds = rng('game',0).permutation(len(start))%5
    allfolds = np.empty(len(third),int)
    allfolds[returned] = folds
    allfolds[~returned] = rng('three-only',0).permutation((~returned).sum())%5
    def matrix(train):
        r,own,other,common = surfaces(hist,v,z,ids,train)
        return (np.column_stack([fixed,r,own,other,q*r,q*common,abs(q)*(.5-r),q*past[:,:,3].ravel()]),
                q*own,q*other)
    rev = read(STATE/'reviews'/read(d/'RESERVATION.json')['review']['review'])
    pin = digest([u,rev['pins']])
    bank = []
    for k in range(5):
        f = d/f'fold-{k}.json'
        original = d.parent/u/f.name
        if original.exists():
            rec = read(original)
            require(rec['pin']==pin and rec['fold']==k and rec['digest']==digest(rec['body']),'Stale fold')
        else:
            outer = folds==k
            dev = folds==((k+1)%5)
            train = ~(dev|outer)
            use = allfolds!=k
            a = features[use]
            mu,sd = a.mean(0),np.maximum(a.std(0),1.e-7)
            propensity = LogisticRegression(C=.1,tol=1.e-7,max_iter=500).fit((a-mu)/sd,returned[use])
            require(max(propensity.n_iter_)<500,'Unresolved return model')
            prob = propensity.predict_proba((features[returned][outer]-mu)/sd)[:,1]
            X,_,_ = matrix(train)
            scores = [float(loss(X,y,train[p],dev[p],1/pen).mean()) for pen in GRID]
            pick = GRID[int(np.argmin(scores))]
            X,own,donor = matrix(~outer)
            te = outer[p]
            panel = []
            for term in (None,own,donor):
                xx = X if term is None else np.column_stack([X,term])
                panel.append(means(loss(xx,y,~te,te,1/pick),p[te]).tolist())
            body = dict(people=ids[outer].tolist(),prob=prob.tolist(),loss=panel,grid=scores,penalty=pick)
            rec = dict(pin=pin,fold=k,digest=digest(body),body=body)
        freeze(f,rec)
        bank.append(rec['body'])
        atomic(d/'progress-history.json',dict(finished=k+1,total=5,wall=perf_counter()-t))
    return summary(bank,u,len(third),int((q>0).sum()),int((q!=0).sum()))


def summary(bank,u,n,high,nonzero):
    require(len(bank)==5 and sorted(i for r in bank for i in r['people'])==list(range(4240)),'People')
    prob = np.concatenate([r['prob'] for r in bank])
    values = np.column_stack([np.asarray(r['loss']) for r in bank])
    require(values.shape==(3,4240) and prob.shape==(4240,) and np.isfinite(values).all()
            and ((prob>=0)&(prob<=1)).all(),'Weights')
    weights = 1/np.maximum(.1,prob)
    rows = [['Three plays available',n,'players'],['Returned',4240,'players'],
            ['Observed return fraction',4240/n,'fraction'],['Fourth play decisions',72080,'decisions'],
            ['Adverse windows',high,'decisions'],['Nonzero signals',nonzero,'decisions'],
            ['Effective players',float(weights.sum()**2/(weights@weights)),'players']]
    for i,b in enumerate(bank,1):
        require(len(b['grid'])==8 and np.isfinite(b['grid']).all()
                and b['penalty']==GRID[int(np.argmin(b['grid']))],'Training selection')
        rows.append([f'Fold {i} penalty',b['penalty'],'inverse C'])
    ci,sizes = {},{}
    for j,label in enumerate(('Rival','Personal','Donor')):
        rows.append([label+' loss',float(values[j].mean()),'clipped nats per decision'])
    for j,label in ((0,'Personal gain'),(2,'Advantage over donor')):
        diff = values[j]-values[1]
        for tag,est in [(' observed',diff.mean()),(' weighted',np.average(diff,weights=weights))]:
            key = label+tag
            rows.append([key,float(est),'clipped nats per decision'])
            sizes[key] = len(diff)
            ci[key] = interval(diff,u+key) if tag==' observed' else weighted(diff,weights,u+key)
        for tail,bd in zip((' lower',' upper'),bounded(diff,n)):
            rows.append([label+tail,float(bd),'worst case nats per decision'])
    return report('How sensitive is the personal interaction on the '+u.split('-')[-1]+' clock to selective return?',
        'Players observed through play three. Predictions cover decisions 13 through 29 of the fourth play for every returner.',
        'Train a return model on the first three plays of other people. Choose one of eight penalties inside each training set. Compare a full choice history with added own and matched donor interactions. Clip probabilities to [.01, .99]. Resample 2,000 paired player averages with and without capped inverse return weights.',
        rows,('The future window is a timing check only. ' if u.endswith('-lead') else '')+
        'Weights require observed predictors to explain absence. Bounds allow any clipped loss difference for each missing fourth play. They are identification limits, not confidence intervals. This sensitivity uses a shorter horizon. No causal or mechanism claim.',
        sizes=sizes,intervals=ci)
