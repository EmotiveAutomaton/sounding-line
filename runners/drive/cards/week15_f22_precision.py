"""F22 technical sensitivity audit on the frozen short history folds.
DESIGN CHECK (2026-12-22)
Lessons read: LESSONS sections 3 to 5 and CONTROLS section 1.
Gates, null/alternative/direction: under the null matching matrices and
fits agree up to numerical error. Under the alternative a difference in
inputs or support persists when tolerance tightens. The failure direction
is false attribution of a sign change to a mechanism when fitting is noisy.
Verdict bands per arm, exhaustive: hold failed reproductions and different
supports. Otherwise report sign agreement and absolute gaps at both tolerances.
"""
from .week15 import prior, require, digest, report, read, filehash, REPO, rng
from . import week14_history as h, week15_r4_overlay as r
from .week15_f22_banks import checkpoint
from runners.stage14.common import atomic, now
from pathlib import Path
import csv
import numpy as np
from sklearn.linear_model import LogisticRegression

NAME = 'OVERLAY-history-short'
SRC = prior.RAW/'reserve'/NAME
TABLES = [REPO/'docs/exchange/r48'/(pre+NAME+'.csv') for pre in ('W14-','W15-R4-')]
KEY = 'Opposed advantage over donor'


def inputs():
    t = read(SRC/'COMPLETE.json')
    rev = read(SRC/'RESERVATION.json')['review']
    path = prior.STATE/'reviews'/rev['review']
    require(filehash(path)==t['review']==rev['hash'] and t['verified'] and
            t['result_sha256']==filehash(SRC/'RESULT.json'),'Week 14 binding')
    pins = read(path)['pins']
    require(all(filehash(k)==v for k,v in pins.items()),'Recheck original input')
    return [path,Path(checkpoint.__code__.co_filename),SRC/'COMPLETE.json',SRC/'RESULT.json',
            SRC/'RESERVATION.json',*TABLES,*(Path(k) for k in pins),*(SRC/f'fold-{i}.json' for i in range(5))]


def published(index):
    with TABLES[index].open(encoding='utf-8-sig') as f:
        return {x['quantity']:float(x['estimate']) for x in csv.DictReader(f)}


def saved(k):
    old = read(SRC/f'fold-{k}.json')
    rev = read(SRC/'RESERVATION.json')['review']
    pins = read(prior.STATE/'reviews'/rev['review'])['pins']
    require(old['fold']==k and old['pin']==digest([NAME,pins]) and
            old['digest']==digest(old['body']),'Source fold')
    out = old['body']
    tab = published(0)
    require(out['model']==tab[f'Fold {k+1} model']==1 and out['c']==tab[f'Fold {k+1} c'],'Selection')
    return out


def estimates(x,y,tr,te,c,tol):
    train = x[tr]
    mu, sd = train.mean(0), np.maximum(1.e-7,train.std(0))
    model = LogisticRegression(C=c,max_iter=2000,tol=tol).fit((train-mu)/sd,y[tr])
    require(max(model.n_iter_)<2000,'No convergence')
    z = model.decision_function((x[te]-mu)/sd)
    return np.logaddexp(0,z)-y[te]*z


def matrix(src, players, counts, k, replay):
    ids,offset,later,average = h.prior_plays(src,players,counts)
    hist = src[players[:,None]+np.arange(3)].reshape(len(players),90,-1)
    x = src[later]
    t = h.T
    z = r.offer(x) if replay else h.g.offers(x)
    if replay:
        signal,bet = r.events(x,'short',False)
        past = r.prefix(x,z)
    else:
        signal,bet = [s.ravel() for s in h.scaled.clocks(x,(2,3),False)]
        past = h.prefix(x,z).reshape(len(signal),19)
    p = ids.repeat(17)
    folds = rng('game',0).permutation(len(players))%5
    tr = folds!=k
    if replay:
        recent,own,other,common = r.policies(hist,z,ids,tr)
    else:
        recent,own,other,common = h.surfaces(hist,h.g.offers(hist),z,ids,tr)
    y = x[:,t,6].ravel()
    last = x[:,t-1,6].ravel()
    amount = x[:,t-1,7].ravel()
    cur,prev = [z[:,i,:].reshape(len(y),-1) for i in (t,t-1)]
    fixed = np.column_stack([cur,prev,last,amount,past[:,4],offset.repeat(17),np.tile(t,len(ids)),
                             signal,abs(signal),bet,signal*last,signal*cur[:,2],last*amount,past[:,7:12].mean(1)])
    extra = np.column_stack([average.repeat(17,axis=0),past[:,:4],past[:,5:],signal*cur[:,0],signal*cur[:,1]])
    base = np.column_stack([fixed,recent,own,other,signal*recent])
    full = np.column_stack([base,extra,signal*common,abs(signal)*(.5-recent),signal*past[:,3]])
    opposed = (own*common<0)&(own*other<0)&(own*(.5-recent)<0)&(signal!=0)
    return full,np.stack([signal*own,signal*other]),p,y,~tr[p],opposed


def fold(k,src,start,n):
    old = saved(k)
    u,v = [matrix(src,start,n,k,other) for other in (False,True)]
    for a,b in zip(u[2:],v[2:]):
        require(np.array_equal(a,b),'Different player, outcome or mask')
    p,y,test,opp = u[2:]
    require(np.flatnonzero(np.bincount(p[test])).tolist()==old['people'] and
            int((test&opp).sum())==old['n'],'Fold coverage')
    data = dict(features=float(np.max(abs(u[0]-v[0]))),terms=float(np.max(abs(u[1]-v[1]))),
                n=int((test&opp).sum()),values=[])
    for a in [u,v]:
        for tol in [1.e-7,1.e-11]:
            losses = []
            for term in a[1]:
                error = estimates(np.column_stack([a[0],term]),y,~test,test,old['c'],tol)
                losses.append(r.means(error[opp[test]],p[opp&test]))
            data['values'].append((losses[1]-losses[0]).tolist())
            if a is u and tol==1.e-7:
                data['loss_gap'] = float(np.max(abs(np.asarray(old['opposed'][1:])-losses)))
    return data


def fixture(u):
    a = np.zeros((7,30,10))
    a[:,:,3] = 2
    a[0,11,6] = 1
    require(np.array_equal(h.prefix(a,h.g.offers(a)).reshape(-1,19),r.prefix(a,r.offer(a))),'Prefix')
    x = rng('F22-test').normal(size=(400,4))
    y = (x[:,0]+rng('F22-y').normal(size=400)>0).astype(float)
    tr = np.arange(400)<320
    require(np.array_equal(estimates(x,y,tr,~tr,.3,1e-7),h.fit(x,y,tr,~tr,.3)[0]),'Old fit')
    require(np.array_equal(estimates(x,y,tr,~tr,.3,1e-7),r.forecast(x,y,tr,~tr,.3)),'Replay fit')
    require(np.isfinite(estimates(x,y,tr,~tr,.3,1e-11)).all(),'Tight fit')
    return dict(prefix=True,fit=True,clocks=bool(r.fixture('R4-'+NAME)['shock']))


def assemble(u,d,token,replay=False):
    if not replay:
        x,start,n,_ = h.g.data()
        other,st,nn = r.take()
        require(np.array_equal(x,other,equal_nan=True) and np.array_equal(start,st[nn>=4]) and
                np.array_equal(n,nn[nn>=4]) and len(start)==4240 and (n-3).sum()*17==359227,'Support')
        del other
    cells = []
    for k in range(5):
        def compute():
            require(not replay,'Missing fold')
            return fold(k,x,start,n)
        cells.append(checkpoint(d,'cell-'+str(k),compute,token))
        if not replay:
            atomic(d/'PANELS.json',dict(at=now(),done=k+1,total=5))
    values = np.column_stack([np.asarray(c['values']) for c in cells])
    require(values.shape==(4,781) and np.isfinite(values).all() and sum(c['n'] for c in cells)==28084,'Coverage')
    refs = np.array([published(i)[KEY] for i in range(2)])
    means = values.mean(axis=1)
    err = abs(refs-means[::2])
    gaps = abs(means[:2]-means[2:])
    good = bool(err.max()<=1.e-10)
    rows = [['Opposed contributors',781,'players'],['Opposed decisions',28084,'decisions'],
            ['Default paths reproduced',int(good),'indicator'],
            ['Maximum feature gap',max(c['features'] for c in cells),'input units'],
            ['Maximum interaction gap',max(c['terms'] for c in cells),'input units'],
            ['Maximum original held loss gap',max(c['loss_gap'] for c in cells),'nats per decision']]
    intervals,sizes = {},{}
    for label,v in zip(['Original default','Original tight','Replay default','Replay tight'],values):
        rows.append([label,float(v.mean()),'nats per decision'])
        intervals[label] = r.interval(v,NAME+' advantage over donorOpposed')
        sizes[label] = len(v)
    for i,name in enumerate(('Default','Tight')):
        rows.extend([[name+' absolute path gap',float(gaps[i]),'nats per decision'],
                     [name+' signs agree',int(np.sign(means[i])==np.sign(means[i+2])),'indicator']])
    rows.append(['Gap contracted',int(gaps[1]<gaps[0]),'indicator'])
    return report('Does tighter fitting reconcile the short-history sign discrepancy?',
        'Returning players with at least four plays. The opposition mask and models are fixed.',
        'Compare both feature paths using the five original held folds and their selected penalties. Fit at 1e-7 and 1e-11. '
        'Average opposed donor minus personal log loss within player. Draw 2,000 player samples.',
        rows,'A fixed-selection comparison cannot rule out selection effects. Donors share a training pool. '
        'Both original records remain on hold. This numerical diagnostic cannot establish an effect.',
        intervals=intervals,sizes=sizes,basis=('Both default estimates reproduced.' if good else
        'Default estimates did not both reproduce. The discrepancy remains unexplained.'))
