"""Section 8 optional second reveal. See LOOK_TWO.md.

DESIGN CHECK (2026-12-19)
Lessons read: LESSONS sections 2 to 5 and CONTROLS sections 1 and 3.
Gates, null/alternative/direction: under the null an extra horizon gains
zero or less on held actions. Under the alternative it improves held loss
by more than .005 nats. Both require the same legal panels and exact
enumeration on known screens. Failure direction: prize leakage or double
counting a disclosure can inflate gains. Forced searches can hide them.
Verdict bands per arm, exhaustive: corrupted support, prices or fits void
that arm. Gains at or below the margin or with lower bound at or below
zero are undetected. Above both cutoffs the description remains exploratory.
"""
from pathlib import Path
import time

import numpy as np

from runners.stage14.common import atomic, freeze, read
from .week14 import STATE, RAW, DESIGN, REPO, digest, require, report
from .week14_common import means, interval
from . import week14_flex as base
from .week14_flex import L, matrices, categories, splits, project, evaluate, verify_fold


def inputs(u):
    return {**base.inputs(u), Path(base.__file__): None, DESIGN/'LOOK_TWO.md': None,
            REPO/'tools/week14_two_block.py': None}


def premium(scores, weight, remaining):
    """Expected value of the best optional second disclosure, net of its price."""
    require(scores.shape == (len(weight), 5) and weight.shape == remaining.shape
            and weight.shape[1] == 25, 'Screen shape')
    require((weight >= 0).all() and (remaining >= 0).all(), 'Negative weight or price')
    mass = L.h.task_mass()
    knots = np.arange(6)
    gain = L.h.worth(1., knots, 0.)
    gain[-1] = 0.
    opt = np.arange(25) % 5
    col = np.eye(5)[opt]
    distinct = ~np.eye(25, dtype=bool)
    out = np.zeros((len(weight), 26))
    for start in range(0, len(weight), 96):
        part = slice(start, start+96)
        w, c = weight[part], remaining[part]
        # Axes are state, first cell, first prize, then option or second cell.
        changes = w[:, :, None] * (np.arange(11)-5)
        after = scores[part, None, None, :] + changes[..., None]*col[None, :, None, :]
        ranked = np.sort(after, axis=-1)
        best = ranked[..., -1:]
        rival = np.where(after == best, ranked[..., -2:-1], best)
        gap = np.abs(after - rival)[..., opt]
        weight2 = w[:, None, None, :]
        price2 = c[:, None, None, :]
        net = np.interp(gap / np.where(weight2 > 0, weight2, 1.), knots, gain) * weight2 - price2
        legal = (price2 > 0) & distinct[None, :, None, :]
        second = np.max(net, axis=-1, where=legal, initial=0.)
        out[part, :25] = np.where(c > 0, second @ mass, 0.)
    require(np.isfinite(out).all() and (out >= 0).all() and not out[:, 25].any(), 'Bad option')
    return out


def brute(scores, w, c, a):
    mass = L.h.task_mass()
    value = 0.
    for x, px in enumerate(mass):
        visible = scores.astype(float).copy()
        visible[a % 5] += w[a]*(x-5)
        best = 0.
        for b in np.flatnonzero(c > 0):
            if a == b:
                continue
            future = np.tile(visible, (11, 1))
            future[:, b % 5] += w[b]*(np.arange(11)-5)
            best = max(best, mass @ (future.max(axis=1)-visible.max()) - c[b])
        value += px*best
    return value


def fixture(u):
    result = base.fixture(u)
    scores = np.array([[0]*5, [5,4,4,0,1], [4,4,2,1,0], [0]*5], float)
    w = np.tile(np.repeat([4, 3, 2, 1, 0], 5), (4, 1))
    c = np.zeros_like(w)
    c[0, [0,1,6]] = [1,1,3]
    c[1, [0,2,5,10,20]] = [2,1,1,3,1]
    c[2, 0] = 1
    got = premium(scores, w, c)
    for i, a in zip(*np.nonzero(c)):
        require(abs(got[i,a]-brute(scores[i],w[i],c[i],a)) < 1e-11, 'Two-look enumeration')
    require(not got[:, :25][c == 0].any() and not got[2:].any()
            and got[0, 0] > 0, 'Stop, already seen or last cell')
    return dict(**result, optional_second=True, enumerated=int(np.count_nonzero(c)))


def run(u,d):
    _, _, view, axis = u.split('-')
    trials = [z for z in L.setup() if z['layout'] == 'random']
    x,y,ok,p,t,m = L.build(trials, 'paid', False)
    screens = [z for trial in trials for z in L.states(trial)]
    gaps = np.stack([z[4] for z in screens])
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
    two = premium(np.stack([screens[i][3] for i in ix]), x[ix,:25,2], x[ix,:25,1])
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
            scaled, one, _ = project(a,val,ok,train)
            design = np.dstack([scaled, one])
            _, r, _ = project(design,two,ok,train)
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
    return report('Does an optional second reveal add to the one-look model on the '+view+' view with '+axis+' exclusion?',
                  'Callaway Experiment 5, random-price trials on exposed paths. Timed stops retained. View '+view+'.',
                  'Compare flexible cues and one-look value with the same conditional logit plus the training-projected premium for an optional second reveal. Exclude '+axis+' folds. Score legal actions first and switches conditional on continuing separately. Resample people and tasks 2,000 times each.',
                  rows,'Descriptive only. Conditioning selects paths. No exchangeable perturbation, regenerated trajectory or mechanism claim. The prior transfer stays void.',
                  intervals=iv,sizes=sizes,headline='Action by person gain')
