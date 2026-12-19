"""Section 8 visible-state controls. See LOOK_FLEX.md.

DESIGN CHECK (2026-12-19)
Lessons read: LESSONS sections 2 to 5 and CONTROLS sections 1 and 3.
Gates, null/alternative/direction: under the null the residual supplies
no additional signal after the cheaper features, so its expected held
gain is zero or negative. Under the alternative the expected gain is
positive, with a useful advantage above .005 nats per action. Under
both hypotheses the opening residual is zero by the price and weight
identity and all legal decisions must have exactly one held prediction.
Failure direction: leaked prizes or shared groups can inflate the gain
and create a false positive. Restricting to continued searches can
reverse the gain and hide an advantage concentrated in stopping.
Verdict bands per arm, exhaustive: bad coverage, payment support or fit
voids that comparison. Below or at the margin or with a lower bound at
or below zero a useful gain stays undetected. Above both thresholds
the result is descriptive pending stronger rivals and generated paths.
"""
from pathlib import Path
import time

import numpy as np
from scipy.special import logsumexp

from runners.stage14.common import atomic, freeze, read
from .week14 import STATE, RAW, DESIGN, REPO, digest, require, report
from .week14_common import means, interval
from . import week14_switch as reference

L = reference.L


def inputs(u):
    source = {**reference.inputs(u), Path(reference.__file__): None, DESIGN/'LOOK_FLEX.md': None}
    for script in ('look_block', 'checks', 'verification', 'transport', 'scaled', 'next'):
        source[REPO/'tools'/('week14_'+script+'.py')] = None
    return source


def matrices(x, gap):
    g = np.zeros(x.shape[:2])
    g[:, :25] = np.tile(gap, (1, 5))
    q = abs(g)
    c, w = x[:, :, 1], x[:, :, 2]
    extra = np.stack([g, q, g*c, g*w, q*c, q*w, c*w, c*w*q,
                      np.maximum(q-2, 0), np.maximum(q-5, 0),
                      (x[:, :, 6] > 0) & (c > 0)], axis=-1)
    a = np.concatenate((x[:, :, :15], extra), axis=2)
    require(np.isfinite(a).all() and not a[:, 25].any(), 'Bad stop or direct support')
    return a, x[:, :, 16]


def project(a, value, ok, train):
    mask = ok & train[:, None]
    mask[:, 25] = False
    z = a[mask]
    scale = np.sqrt(np.mean(z*z, axis=0))
    scale[scale < 1e-8] = 1
    design = a / scale
    beta = np.linalg.lstsq(z / scale, value[mask], rcond=1e-11)[0]
    residual = value - design @ beta
    require(not residual[:, 25].any() and np.isfinite(residual).all(), 'Projection')
    return design, residual, beta


def splits(p, task, axis):
    pf = L.st.folds(p, 'W14-people')
    tf = L.st.folds(task, 'W14-tasks')
    require(axis in ('joint','person','task'), 'Split axis')
    coverage = np.zeros(len(p), int)
    pairs = np.ndindex(5, 5) if axis == 'joint' else ((k, k) for k in range(5))
    for i, j in pairs:
        first, second = pf == i, tf == j
        if axis == 'joint':
            train, test = ~(first | second), first & second
        else:
            test = first if axis == 'person' else second
            train = ~test
        require(train.any() and test.any() and not (train & test).any(), 'Missing or duplicated support')
        coverage[test] += 1
        yield train, test
    require((coverage == 1).all(), 'Incomplete held union')


def categories(y, last):
    require((last >= 0).all() and (last < 25).all(), 'Missing previous click')
    return np.select([y == 25, y == last, y % 5 == last % 5], [0, 1, 2], default=3)


def evaluate(v, y, legal, last):
    require(legal[np.arange(len(y)), y].all() and legal[:, 25].all(), 'Illegal target')
    unconditional = L.loss(v, y, legal)
    switch = np.zeros(len(y))
    take = y != 25
    logits = np.where(legal[take, :25], v[take, :25], -np.inf)
    moved = (y[take] % 5) != (last[take] % 5)
    alternatives = (np.arange(25) % 5 != last[take, None] % 5)
    event = np.where(alternatives == moved[:, None], logits, -np.inf)
    switch[take] = logsumexp(logits, axis=1) - logsumexp(event, axis=1)
    require(np.isfinite(unconditional).all() and np.isfinite(switch).all(), 'Invalid loss')
    return np.column_stack((unconditional, switch))


def verify_fold(record, key, n):
    require(record['key'] == key and record['digest'] == digest(record['data']), 'Changed fold')
    a = np.asarray(record['data']['losses'])
    require(a.shape == (2, n, 2) and np.isfinite(a).all() and (a >= -1e-10).all(), 'Loss shape')
    require(record['data']['n'] > 0 and record['data']['ss'] >= 0, 'Residual support')
    return a


def fixture(u):
    L.fixture('LOOK-next')
    p, t = np.indices((5,5))
    for axis in ('joint', 'person', 'task'):
        for tr, te in splits(p.ravel(), t.ravel(), axis):
            require((tr.sum(), te.sum()) == ((16, 1) if axis == 'joint' else (20, 5)), 'Crossing')
    base = dict(price=np.array([2]+[1]*24), weights=np.repeat([4,3,2,1,1],5),
                paid=[0,0,3], seen=[0,3], prizes=np.full(25,9), ms=1300, pid=1, task=1,
                order=0, history=.5, recent=.5)
    x,y,ok,_,_,m = L.build([base], 'paid', False)
    gaps = np.stack([z[4] for z in L.states(base)])
    a, val = matrices(x, gaps)
    train = np.arange(len(y)) == 0
    _, residual, b = project(a, val, ok, train)
    # Check entry algebra directly. A rank-deficient one-row projection can
    # still reproduce the entry prices but has no unique coefficients.
    require(abs(residual[0, :25]).max() < 1e-8, 'Opening residual')
    changed = val.copy()
    changed[~train, :25] += 4
    require(np.array_equal(project(a, changed, ok, train)[2], b), 'Held leakage')
    require(not ok[2,0] and ok[1,0] and not m[0,3], 'Payment and reveal')
    cat = categories(np.array([25,0,5,1]), np.zeros(4, int))
    require(cat.tolist() == [0,1,2,3], 'Action types')
    scores = evaluate(np.zeros((2,26)), np.array([1,25]), np.ones((2,26),bool), np.zeros(2,int))
    require(np.allclose(scores[:,0],np.log(26)) and np.allclose(scores[:,1],[-np.log(.8),0]), 'Switch loss')
    item = dict(losses=np.ones((2,2,2)).tolist(), n=2, ss=0)
    rec = dict(key='fold', digest=digest(item), data=item)
    verify_fold(rec, 'fold', 2)
    for changed in [dict(rec, key='other'), dict(rec, digest='stale')]:
        try:
            verify_fold(changed, 'fold', 2)
        except ValueError:
            continue
        raise ValueError('Bad checkpoint accepted')
    return dict(coverage=25, action_types=4, opening=True, leakage=False, resume=True)


def run(u,d):
    _, _, view, axis = u.split('-')
    trials = [z for z in L.setup() if z['layout'] == 'random']
    x,y,ok,p,t,m = L.build(trials, 'paid', False)
    gaps = np.stack([z[4] for trial in trials for z in L.states(trial)])
    seen = (~ok[:, :25]).any(axis=1)
    pos = x[:,0,11] > 0
    first = np.flatnonzero(pos)[np.unique(m[pos,0], return_index=True)[1]]
    require([len(trials),len(y),int((~seen).sum()),int(seen.sum()),len(first)] ==
            [2500,14561,3037,11524,1287], 'Wrong trial support')
    entry = m[:,1] == 0
    require(entry.sum() == 2500, 'Entry count')
    # A payment may be incomplete even after some other value is known.
    resolved = seen & ~ok[np.arange(len(m)),m[:,2]]
    ix = {'revealed':np.flatnonzero(seen),'resolved':np.flatnonzero(resolved),'leader':first}[view]
    a, val = matrices(x, gaps)
    opening = a[entry, :25]
    beta = np.linalg.lstsq(opening.reshape(-1,a.shape[-1]), val[entry,:25].ravel(), rcond=1e-11)[0]
    require(np.max(abs(opening @ beta-val[entry,:25])) < 1e-8, 'Opening identity')
    a,val,y,ok,p,t,m = [z[ix] for z in (a,val,y,ok,p,t,m)]
    last = m[:,2]
    cat = categories(y,last)
    require((last >= 0).all() and np.all(ok[np.arange(len(y)),y]), 'Reveal history')
    pins = digest(read(STATE/'reviews'/read(d/'RESERVATION.json')['review']['review'])['pins'])
    losses = np.full((2,len(y),2),np.nan)
    exposure, total, ss = 0,0.,0.
    parts = list(splits(p,t,axis))
    for i,(train,test) in enumerate(parts):
        start = time.monotonic()
        key = digest([u,pins,i,np.flatnonzero(test).tolist()])
        f = 'fit-%02d.json' % i
        old = RAW/u/f
        if old.exists():
            record = read(old)
        else:
            design, r, _ = project(a,val,ok,train)
            legal = ok & test[:,None]
            legal[:,25] = False
            z = r[legal]
            ls = []
            for col in (design, np.dstack([design,r])):
                pred, _ = L.fit(col,y,ok,train,test)
                ls.append(evaluate(pred,y[test],ok[test],last[test]).tolist())
            data = dict(losses=ls,n=len(z),total=float(z.sum()),ss=float(z@z))
            record = dict(key=key, digest=digest(data), data=data)
        losses[:,test] = verify_fold(record,key,int(test.sum()))
        freeze(d/f,record)
        require(read(d/f)==record,'Checkpoint readback')
        obj = record['data']
        exposure += obj['n']
        total += obj['total']
        ss += obj['ss']
        atomic(d/'progress-fold.json',dict(at=time.time(),done=i+1,total=len(parts),
                                          fold_seconds=time.monotonic()-start))
    require(np.isfinite(losses).all(), 'Incomplete fit')
    rows = [['All trials',len(trials),'trials'], ['Trials reaching view',len(np.unique(m[:,0])),'trials'],
            ['Trial coverage',len(np.unique(m[:,0]))/len(trials),'fraction'],
            ['Trials without timed stop',sum(int(not np.isfinite(z['ms']) or z['ms']<=0) for z in trials),'trials'],
            ['Held actions',len(y),'decisions'],['Test groups',len(parts),'folds'],
            ['Held residual variance',float(max(0.,ss/exposure-(total/exposure)**2)),'squared payoff units'],
            ['Eligible exchanges',0,'states']]
    rows += [[label,int((cat==i).sum()),'choices'] for i,label in enumerate(
        ['Stop','Repeat payment','Other cell same option','Other option'])]
    iv, sizes = {}, {}
    for metric,mask,j in [('Action',np.ones(len(y),bool),0),('Switch given continuation',cat>0,1)]:
        for level,groups in [('person',p),('task',t)]:
            label = metric+' by '+level
            l0,l1 = [means(v[mask,j],groups[mask]) for v in losses]
            require(len(l0)>=11, 'Group floor')
            gain = l0-l1
            rows.extend([[label+' direct',float(l0.mean()),'nats per decision'],
                         [label+' augmented',float(l1.mean()),'nats per decision'],
                         [label+' gain',float(gain.mean()),'nats per decision']])
            iv[label+' gain'] = interval(gain,(u,label))
            sizes.update({label+' '+s:len(l0) for s in ('direct','augmented','gain')})
    return report('Does exact reveal value add to flexible visible clues on the '+view+' view with '+axis+' exclusion?',
                  'Callaway Experiment 5, random-price trials on exposed paths. Timed stops retained. View '+view+'.',
                  'Compare conditional logit to the same fit plus the training-projected residual of discrete expected improvement. Exclude '+axis+' folds. Score legal actions first and switches conditional on continuing separately. Resample people and tasks 2,000 times each.',
                  rows,'Descriptive only. Conditioning selects paths. No exchangeable perturbation, regenerated trajectory or mechanism claim. The prior transfer stays void.',
                  intervals=iv,sizes=sizes,headline='Action by person gain')
