"""Restricted common-item transport reference for two exposed diaries.

DESIGN CHECK (2026-12-19)
Lessons read: LESSONS sections 2–5 and CONTROLS section 1.
Gates, null/alternative/direction: under the null a frozen context forecast
adds no expected log gain to a frozen marginal. Under the alternative, common
context supplies positive gain beyond .005 nats per item in the other diary.
Failure direction: shared participants or a common report style inflate
apparent transport. Different item base rates can mask a useful association.
Verdict bands per arm, exhaustive: failed mapping or empty folds void the fit.
Below margin or a lower bound at zero or less stays descriptive. Above both
thresholds still requires separate replication. No independence claim.
"""
from pathlib import Path
import numpy as np
from .week14 import DESIGN, REPO, require, report, rng
from .week14_common import means, interval
from . import week14_diary as previous
from .week14_diary import di, t

INPUTS = 'status_respected status_criticised status_sidelined status_ignored status_upstaged'.split()
OUTPUTS = ['int_'+s for s in 'proud success superior angry envious resentful ashamed insecure enthusiastic relaxed anxious sad'.split()]
BOOKS = {'0057':'09f26c94225083f7c2c2f846e64b4128ba90bcfff49ff7e26a61fb09900c063a',
         '0056':'95fc49f298d4102b43e66db79c98ad4cb2cf6dc2ab586027334424da14da46eb'}

def inputs(u):
    pins = previous.inputs(u)
    pins.update({di.previous.book(k):h for k,h in BOOKS.items()})
    pins.update({Path(previous.__file__):None, DESIGN/'COMMON_FIELDS.md':None,
                 REPO/'tools/week14_transport.py':None, REPO/'tools/week14_scaled.py':None})
    return pins

def mapping():
    a,b = t.columns('0057')
    c,d = t.columns('0056')
    require([k for k in a if k in c] == INPUTS and [k for k in b if k in d] == OUTPUTS,
            'Changed intersection')

def checked_panel(frame):
    cols = INPUTS+OUTPUTS
    f = frame.dropna(subset=cols)
    f = f[f.groupby('id').id.transform('size')>=6]
    p = np.unique(f.id,return_inverse=True)[1]
    require(len(np.unique(p))>=20 and f[cols].isin(range(1,7)).all(axis=None), 'Insufficient common support')
    return f[INPUTS].to_numpy(int)-1, f[OUTPUTS].to_numpy(int)-1, p, len(frame)

def panel(k):
    return checked_panel(di.interactions(k,INPUTS+OUTPUTS))

def fit(x,y,p):
    # One unit of mass per person. One uniform pseudo-person at the margin.
    _,idx,counts = np.unique(p,return_inverse=True,return_counts=True)
    w = 1./counts[idx]
    z = np.eye(6)[y]*w[:,None,None]
    marginal = (z.sum(0)+1/6)/(len(counts)+1)
    tables = []
    for col in x.T:
        tab = np.zeros((6,y.shape[1],6))
        np.add.at(tab,col,z)
        tables.append((tab+10*marginal)/(tab.sum(-1,keepdims=True)+10))
    return marginal,np.asarray(tables)

def predict(model,x):
    return sum(tab[col] for tab,col in zip(model[1],x.T))/x.shape[1]

def loss(q,y):
    require(np.isfinite(q).all() and (q>0).all() and np.allclose(q.sum(-1),1), 'Invalid forecast')
    return -np.log(np.take_along_axis(np.broadcast_to(q,(*y.shape,6)),y[...,None],axis=-1)).mean((1,2))

def scores(x,y,p,key,frozen=None):
    fold = rng(key).permutation(len(np.unique(p)))[p]%5
    results = np.full((5 if frozen is not None else 2,len(y)),np.nan)
    for k in range(5):
        tr,te = fold!=k,fold==k
        local = fit(x[tr],y[tr],p[tr])
        results[0,te] = loss(local[0],y[te])
        results[1,te] = loss(predict(local,x[te]),y[te])
        if frozen is not None:
            q = predict(frozen,x[te])
            results[2,te] = loss(frozen[0],y[te])
            results[3,te] = loss(q,y[te])
            r = q*local[0]/frozen[0]
            results[4,te] = loss(r/r.sum(-1,keepdims=True),y[te])
    require(np.isfinite(results).all(),'Missing held predictions')
    return np.stack([means(v,p) for v in results]),results.mean(1)

def fixture(u):
    import pandas as pd
    mapping()
    cols = INPUTS+OUTPUTS
    frame = pd.DataFrame({c:np.tile(np.arange(1,7),20) for c in cols})
    frame['id'] = np.repeat(np.arange(20),6)
    xx,yy,pp,total = checked_panel(frame)
    require(total==120 and xx.shape==(120,5) and yy.shape==(120,12)
            and np.array_equal(pp,frame['id']) and np.array_equal(xx[:,0],yy[:,-1])
            and set(xx[:,0])==set(range(6)), 'Invalid common panel conversion')
    for col,bad in [(cols[0],0),(cols[-1],7),(cols[1],np.nan)]:
        invalid = frame.copy()
        invalid.loc[0,col] = bad
        try:
            checked_panel(invalid)
        except ValueError as exc:
            require(str(exc)=='Insufficient common support','Unexpected panel failure')
        else:
            raise ValueError('Invalid level or too few complete people accepted')
    p = np.repeat(np.arange(30),12)
    x = np.tile((np.arange(len(p))%6)[:,None],(1,5))
    y = np.tile(x[:,0,None],(1,12))
    frozen = fit(x,y,p)
    s,_ = scores(x,y,p,'transport-fixture',frozen)
    require(np.all(s[3]<s[2]) and np.all(s[1]<s[0]),'Planted gain')
    require(np.allclose(s[3],s[4]),'Spurious marginal correction')
    alt = fit(x[:2],y[:2],p[:2])
    require(np.allclose(predict(alt,x[2:3])[0],alt[0]),'Unseen level fallback')
    changed = y.copy()
    changed[p==0] = (changed[p==0]+1)%6
    s2,_ = scores(x,changed,p,'transport-fixture',frozen)
    require(np.array_equal(s[3,1:],s2[3,1:]),'Target leaked into frozen model')
    twice = np.r_[np.arange(len(p)),np.flatnonzero(p==0)]
    require(np.allclose(fit(x[twice],y[twice],p[twice])[1],frozen[1]),'Unequal person weights')
    return dict(levels=6,features=5,items=12,fallback=True,frozen=True)

def run(u,d):
    mapping()
    x,y,p,total = panel('0057')
    model = fit(x,y,p)
    a,_ = scores(x,y,p,'common-0057')
    X,Y,P,target_total = panel('0056')
    b,episodes = scores(X,Y,P,'common-0056',model)
    rows = [['0057 retained people',a.shape[1],'people'],['0056 retained people',b.shape[1],'people'],
            ['0057 retained reports',len(x),'reports'],['0056 retained reports',len(X),'reports'],
            ['0057 other interactions',total-len(x),'reports'],['0056 other interactions',target_total-len(X),'reports']]
    iv,sizes = {},{}
    for name,vector in [('0057 local context gain',a[0]-a[1]),('0056 local context gain',b[0]-b[1]),
                        ('Frozen context gain',b[2]-b[3]),('Recalibration gain',b[3]-b[4]),
                        ('Local advantage over frozen',b[3]-b[1])]:
        rows.append([name,float(vector.mean()),'nats per item'])
        iv[name] = interval(vector,(u,name))
        sizes[name] = len(vector)
    for name,v in zip(('Local marginal','Local context','Frozen marginal','Frozen context','Recalibrated context'),b):
        rows.append(['0056 '+name+' loss',float(v.mean()),'nats per item'])
    rows.append(['Frozen context gain by episode',float(episodes[2]-episodes[3]),'nats per item'])
    return report('Can a fixed rating forecast travel from diary 0057 to 0056?',
        di.SOURCE+'. At least six complete interactions on the five common social ratings and twelve simultaneous feelings.',
        'Average five smoothed six-category probability tables. Fit 0057 before loading 0056. Compare against the frozen 0057 marginal. Separately evaluate five held-person folds within each diary and a training-only target marginal adjustment. Average item log losses by report and then person. Intervals use 2,000 fitted-person resamples.',
        rows,'Exploratory probability reference on exposed reports. Participants may overlap. No independent cohort, causal, action, geometry or unseen-situation claim. No exchangeability assumed.',
        headline='Frozen context gain',intervals=iv,sizes=sizes)
