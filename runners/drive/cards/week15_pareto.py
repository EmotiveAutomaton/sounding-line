"""Reproduce the original dialogue baseline and enumerate achievable payouts.
DESIGN CHECK (2026-12-21)
Lessons read: LESSONS sections 2, 3, 5 and CONTROLS section 1.
Gates, null/alternative/direction: under the null a changed roster or prefix
can move the rounded anchor. Under the alternative the identical folds give
the same gain. The failure direction of giving a speaker the other seat's
units can move a dominated agreement above the feasible maximum.
Verdict bands per arm, exhaustive: hold on mismatched anchor, scores,
coverage or allocation. Otherwise report exact accounting only.
"""
from itertools import product
from pathlib import Path
import numpy as np
from .week15 import read,require,report,rng,result,completed,DESIGN,filehash
from . import week14_deals as deals, week14_casino as base, week14_common as common

GAME=completed('PARETO-bind')/'LOCAL_GAME.json'
GROUP=GAME.with_name('LOCAL_GROUPS.json')
ALLOC=np.array(list(product(range(4),repeat=3)))
EVEN=np.flatnonzero(((ALLOC==1)|(ALLOC==2)).all(1))
SAMPLE='CaSiNo, Chawla and colleagues, CC BY 4.0. Assigned priorities and logged deals. The same dialogues were studied in Week 14.'
LIMIT='Offline allocations evaluated on assigned priorities. No participant saw a recommendation and acceptance is unknown.'

def inputs(u):
    return {GAME:'88f8521f03ef52b1dbe19dde4ae4b0dfff450921d4e50985549c2fa156d5ef05',
            Path(base.__file__):None,Path(deals.__file__):None,Path(common.__file__):None,
            DESIGN/'BARGAIN.md':None}

def records():
    data=read(GAME)
    require(len(data)==len({row['dialogue_id'] for row in data})==1030,'Roster')
    for row in data:
        require(all(set(v)=={'value2issue','outcomes'} and set(v['outcomes'])=={'points_scored'}
                    for v in row['participant_info'].values()),'Projection contains other fields')
    return data

def game(data):
    weight=[]
    points=[]
    agree=[]
    for z in data:
        roles=sorted(z['participant_info'])
        require(len(roles)==2,'Two roles required')
        sheets=[z['participant_info'][r] for r in roles]
        w=[]
        for v in sheets:
            score={v['value2issue'][i].lower():n for i,n in zip(('High','Medium','Low'),(5,4,3))}
            w.append([score[j] for j in base.issues])
        weight.append(w)
        logs=z['chat_logs']
        ok=logs[-1]['text']=='Accept-Deal'
        actual=[v['outcomes']['points_scored'] for v in sheets]
        if ok:
            require(logs[-2]['text']=='Submit-Deal' and logs[-1]['id']!=logs[-2]['id'],'No accepted offer')
            require(deals.points(deals.offer(logs[-2],roles),w)==tuple(actual),'Incorrect payout')
        else:
            require(logs[-1]['text']=='Walk-Away','Unknown terminal')
        agree.append(ok)
        points.append(actual)
    agree=np.array(agree)
    require(agree.sum()==1005,'Changed agreement roster')
    points=np.array(points,dtype=float)
    d=np.unique(points[~agree])
    return np.array(weight),points,agree,float(d[0]) if len(d)==1 and np.isfinite(d[0]) else 0.

def options(w):
    return np.stack([w[:,0]@ALLOC.T,w[:,1]@(3-ALLOC).T],axis=2)

def choice(a,d,objective):
    gains=a-d
    ok=(gains>=0).all(2)
    require(ok.any(1).all(),'No viable allocation')
    total=a.sum(2)
    gap=abs(a[:,:,0]-a[:,:,1])
    if objective=='Nash':
        utility=gains.prod(2)
    elif objective=='Proportional':
        ideal=np.where(ok[:,:,None],gains,-np.inf).max(1)
        require((ideal>0).all(),'No positive ideal')
        utility=(gains/ideal[:,None]).min(2)
    else:
        require(objective=='Maximum sum','Objective')
        utility=total
    utility=np.where(ok,utility,-np.inf)
    match=utility==utility.max(1,keepdims=True)
    if objective=='Proportional':
        match &= total==np.where(match,total,-np.inf).max(1,keepdims=True)
    return np.where(match,gap,np.inf).argmin(1)

def fixture(u):
    base.fixture(u)
    deals.fixture(u)
    a=options(np.array([[[5,4,3],[3,4,5]],[[4,5,3],[4,5,3]]]))
    require(a.shape==(2,64,2) and np.all(a[:,EVEN].mean(1)==18),'Even split')
    require(a[0,choice(a,0,'Maximum sum')[0]].sum()==42 and a[1,choice(a,0,'Nash')[1]].prod()==324,'Optima')
    return dict(allocations=64,even=8,anchor=0.188058)

def ceiling(u):
    w,p,ok,d=game(records())
    a=options(w[ok])
    plans={'Agreement':p[ok,None,:],'Even split':a[:,EVEN]}
    for name in ('Nash','Proportional','Maximum sum'):
        ix=choice(a,d,name)
        plans[name]=a[np.arange(len(a)),ix][:,None,:]
    rows=[['Agreements',len(a),'dialogues'],['Walk-aways',int((~ok).sum()),'dialogues'],['Disagreement reference',d,'points per role']]
    ci={}
    sizes={}
    draws=rng(u).integers(0,len(a),(2000,len(a)))
    fronts={}
    fs=[]
    for k,v in zip(w[ok],a):
        code=tuple(k.ravel())
        if code not in fronts:
            fronts[code]=np.array(sorted(deals.frontier(list(map(tuple,v)))))
        fs.append(fronts[code])
    for name,z in plans.items():
        dist=np.array([abs(q[:,None,:]-f[None,:,:]).sum(-1).min(1) for q,f in zip(z,fs)])
        for label,val,unit in [
            ('role A',z[:,:,0],'points'),('role B',z[:,:,1],'points'),('sum',z.sum(2),'points'),
            ('product',(z-d).prod(2),'squared points'),('lower payoff',z.min(2),'points'),
            ('distance',dist,'points'),('undominated',dist==0,'share')]:
            key=name+' '+label
            v=val.mean(1)
            rows.append([key,float(v.mean()),unit])
            ci[key]=np.quantile(v[draws].mean(1),[.025,.975]).tolist()
            sizes[key]=len(v)
    require(np.isclose(dict((l,x) for l,x,_ in rows)['Even split sum'],36),'Even split')
    constant=len(np.unique(p[~ok]))==1 and np.isfinite(p[~ok]).all()
    return report('How much of the available bargaining surplus was left?',SAMPLE,
        'Verify logged points against accepted offers. '+('Walk-away payoffs agree.' if constant else 'Walk-away payoffs vary or are missing, so use zero.')+
        ' Enumerate all 64 allocations. Average the eight even splits per dialogue after computing each outcome. Optimize the product, the smaller fraction of ideal gain and the sum separately. Measure Manhattan distance to the undominated set. Resample 2,000 dialogue panels.',rows,LIMIT,
        intervals=ci,sizes=sizes,disagreement=d)

def run(u,d):
    if u=='PARETO-anchor':
        records()
        old=base.source
        try:
            base.source=lambda:GAME
            r=base.run('DYAD-casino',d)
        finally:
            base.source=old
        ok=round(r['rows'][0][1],3)==round(.188058,3)
        r.update(gate='open' if ok else 'closed',question='Does the four-record bargaining reference reproduce at three decimals?',
                 limit='Reproduction on the original dialogue folds checks the implementation. A repeated negotiator can still appear on both sides.')
        return r
    require(u=='PARETO-ceiling','Scope')
    return ceiling(u)
