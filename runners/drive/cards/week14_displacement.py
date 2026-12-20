"""Signed-displacement diagnostics for five offer clocks.
DESIGN CHECK (2026-12-20)
Lessons read: LESSONS sections 2 to 5 and CONTROLS section 1.
Gates, null/alternative/direction: under the null a noisy common reference
inflates agreement. Under the alternative personal movement may persist
after splitting that reference and subtracting an equally supported donor.
Failure direction: sharing the noisy reference pushes the score too high.
The direction of this error is a false positive under a constant policy.
Sparse repeated observations could also hide a real association.
Verdict bands per arm, exhaustive: hold on invalid timing, population or
fixture. Fewer than 20 contributing people give counts only. Otherwise
all contrasts describe choices on the selected support.
"""
from pathlib import Path
from itertools import product

import numpy as np
from . import week14_history as h
from .week14_history import (scaled, windows, g, T, REPO, DESIGN, require, rng, report, interval)


def inputs(u):
    from tools import week14_reserve as bank
    parent = 'OVERLAY-history-'+u.split('-')[-1]
    d = bank.completed(parent)
    require(d and bank.result(parent)['rows'],'Required history terminal')
    return {**h.inputs(u),d/'COMPLETE.json':None,d/'RESULT.json':None,
            Path(h.__file__):None,DESIGN/'DISPLACEMENT.md':None,
            REPO/'tools/week14_displacement.py':None,REPO/'tools/week14_placebo.py':None}


def scores(y, e, r, a, b, donor):
    return np.column_stack([(y-r)*(e-r),(y-a)*(e-b),(y-b)*(e-a),
                            (y-r)*(e-donor),.5*((y-a)+(y-b))*(e-donor)])


def fixture(u):
    x = np.asarray(list(product([0.,1.],repeat=7)))
    v = scores(x[:,0],x[:,1],x[:,2:6].mean(1),x[:,2:4].mean(1),x[:,4:6].mean(1),x[:,6])
    require(v.mean(0).tolist()==[.0625,0.,0.,0.,0.],'Stationary identity')
    return dict(**h.fixture(u), shared=.0625, split=0., swapped=0.)


def contrast(pid, values, use, ref, people):
    def panel(mask):
        ids = pid[mask]
        n = np.bincount(ids,minlength=people)
        sums = np.stack([np.bincount(ids,weights=v,minlength=people) for v in values[mask].T],axis=1)
        return n,sums/np.maximum(n,1)[:,None]
    n1,v1 = panel(use)
    n0,v0 = panel(ref)
    keep = (n1>0)&(n0>0)
    return (v1-v0)[keep], int(n1[keep].sum()), int(n0[keep].sum())


def run(u,d):
    name = u.split('-')[-1]
    x,start,count,_ = g.data()
    ids,offset,index,_ = h.prior_plays(x,start,count)
    hist = x[start[:,None]+np.arange(3)].reshape(len(start),90,-1)
    v = g.offers(hist)
    plays = x[index]
    z = g.offers(plays)
    pid = np.repeat(ids,len(T))
    y = plays[:,T,6].ravel()
    require(len(y)==359227 and len(start)==4240 and np.isin(y,[0,1]).all(),'History panel')
    shock,bet = scaled.clocks(plays,windows.WINDOWS[name],False)
    shock = shock.ravel()
    bet = bet.ravel()
    folds = rng('game',0).permutation(len(start))%5
    held = np.zeros((len(y),10))
    seen = np.zeros(len(y),int)
    features = np.column_stack([z[:,T].reshape(len(y),-1),z[:,T-1].reshape(len(y),-1),
                                np.repeat(offset,len(T)),np.tile(T,len(ids))])
    # The replacement halves contain one whole play each. Keep the same full-history donor.
    for k in range(5):
        train = folds!=k
        tr = train[pid]
        te = ~tr
        r,own,other,_ = h.surfaces(hist,v,z,ids,train)
        a,b = [h.surfaces(hist[:,idx],v[:,idx],z,ids,train)[0]
               for idx in (np.arange(60),np.r_[0:30,60:90])]
        raw = scores(y,r+own,r,a,b,r+other)
        base = np.column_stack([features,r,own,other])
        sd = np.maximum(1.e-6,base[tr].std(0))
        feat = (base-base[tr].mean(0))/sd
        mean = raw[tr].mean(0)
        design = feat[tr]
        coef = np.linalg.solve(design.T@design+np.eye(design.shape[1]),design.T@(raw[tr]-mean))
        held[te] = np.column_stack([raw[te],raw[te]-mean-feat[te]@coef])
        seen[te] += 1
    require(np.isfinite(held).all() and np.all(seen==1),'Coverage')
    rows = [['People',len(start),'players'],['Decisions',len(y),'decisions'],
            ['Adverse',int((shock>0).sum()),'decisions'],['Zero',int((shock==0).sum()),'decisions'],
            ['Favourable',int((shock<0).sum()),'decisions'],
            ['Zero without a gamble',int(((shock==0)&(bet==0)).sum()),'decisions']]
    keys = ['shared','split','swapped','own minus donor','split own minus donor']
    sizes,ci = {},{}
    for group,ref in [('Zero',shock==0),('Favourable',shock<0)]:
        delta,n1,n0 = contrast(pid,held,shock>0,ref,len(start))
        n = len(delta)
        rows.extend([[group+' comparison',n,'players'],[group+' adverse decision count',n1,'decisions'],
                     [group+' reference decision count',n0,'decisions']])
        if n<20:
            continue
        for j,col in enumerate(delta.T):
            key = group+(' adjusted ' if j>=5 else ' raw ')+keys[j%5]
            rows.append([key,float(col.mean()),'probability product'])
            sizes[key] = n
            ci[key] = interval(col,u+key)
    return report('Does the adverse-minus-reference displacement change when the recent estimate is split on the '+name+' clock?',
        'Game returners with at least four plays. Trials 13 through 29 starting with play four. Each contrast requires both types of decisions within a player.',
        'Freeze early and recent response surfaces by held player. Separate plays two and three for the split products. Use both orders and the matched donor. Adjust products on training players for current and previous offers, practice and policies. Average within-player differences with 2,000 player resamples.',
        rows,('Lead uses unavailable future information. ' if name=='lead' else '')+
        'Zero includes safe choices and cancellation. Adverse and favourable opportunities differ. Shared shrinkage, dependence and selection survive splitting. The product is descriptive. No assigned shock, causal or mechanism claim.',
        sizes=sizes,intervals=ci)
