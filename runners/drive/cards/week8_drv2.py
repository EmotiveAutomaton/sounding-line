"""DRV2. Current person-centred ratings following accelerating falls in standing.

DESIGN CHECK (2026-11-28). Lessons read: LESSONS §§2–5. Under the null,
identical ratings give a zero contrast. Under the alternative, a planted
anxiety response gives a positive contrast. The failure direction is a
spurious triple across a missed day. Verdict bands, exhaustive: report all
and capped-gap coefficients descriptively, or document insufficient support.
"""
from pathlib import Path
import numpy as np
import pandas as pd

from . import week8_drv1 as original
from . import week8_pbk2 as play
from . import week8_cluster_ols as model
from . import week8_gear as gear
from runners.stage14.common import read,freeze,filehash

UNIT='DRV2-centred-status-ratings'


def design(unit):
    if unit!=UNIT:raise ValueError('Unknown DRV2 unit')
    spec=original.design(original.UNIT)
    spec['inputs']=[*spec['inputs'],Path(original.__file__),Path(play.__file__),gear.ADDENDUM]
    return spec


def fit(frame,roster,seed,B=2000,S=200):
    frame=frame.dropna(subset=['anxious','sad']).reset_index(drop=True)
    if frame.empty:return {'status':'no complete triples'}
    ys=frame[['anxious','sad']]
    Y=(ys-ys.groupby(frame.id).transform('mean')).to_numpy()
    W=np.vstack((np.ones(len(roster)),model.draws(len(roster),seed,B)))
    bins=play.exchangeable_days(frame)
    rng=np.random.default_rng(seed+47)
    perms=[]
    for _ in range(S):
        order=np.arange(len(frame))
        for group in bins:order[group.ravel()]=group[rng.permutation(len(group))].ravel()
        perms.append(order)
    result={}
    for label,mask in [('all',np.ones(len(frame),dtype=bool)),('short',frame.short.to_numpy(bool))]:
        t=frame[mask]
        if t.empty:
            result[label]={'status':'no complete triples'}
            continue
        x=t[['acceleration','level','fall']]
        X=(x-x.groupby(t.id).transform('mean')).to_numpy()
        pi=pd.Index(roster).get_indexer(t.id)
        if np.any(pi<0):raise ValueError('Unknown person')
        gram=np.zeros((len(roster),3,3))
        np.add.at(gram,pi,X[:,:,None]*X[:,None,:])
        xx=(W@gram.reshape(len(roster),-1)).reshape(-1,3,3)
        inverse=np.linalg.pinv(xx,hermitian=True,rcond=1e-11)
        identified=np.max(abs((inverse@xx)[:,0]-[1,0,0]),axis=1)<1e-7
        def slopes(y,weights,inv,ok):
            rhs=np.zeros((len(roster),3,2))
            np.add.at(rhs,pi,X[:,:,None]*y[mask,None,:])
            values=(inv@(weights@rhs.reshape(len(roster),-1)).reshape(-1,3,2))[:,0,:]
            values[~ok]=np.nan
            return np.column_stack((values,values[:,0]-values[:,1]))
        estimates=slopes(Y,W,inverse,identified)
        null=np.vstack([slopes(Y[order],W[:1],inverse[:1],identified[:1]) for order in perms])
        measures={}
        for j,name in enumerate(('anxiety','sadness','anxiety_minus_sadness')):
            measures[name]=dict(**model.summary(estimates[:,j]),shuffles=[
                float(z) if np.isfinite(z) else None for z in null[:,j]])
        result[label]=dict(people=int(t.id.nunique()),triples=len(t),measures=measures)
    return {'descriptive':True,'movable_reports':sum(g.size for g in bins),'readings':result}


def fixture():
    rng=np.random.default_rng(9)
    n=120
    f=pd.DataFrame(dict(id=np.repeat(np.arange(12),10),ordinal=np.tile(np.arange(10),12),
                        acceleration=rng.integers(0,2,n),level=rng.integers(1,7,n),fall=rng.integers(1,5,n),short=True))
    f['anxious']=1+2*f.acceleration
    f['sad']=1
    def contrast():
        return fit(f,list(range(12)),15,20,4)['readings']['all']['measures']['anxiety_minus_sadness']['estimate']
    assert abs(contrast()-2)<1e-9
    f['sad']=f.anxious
    assert abs(contrast())<1e-9
    return dict(original_clock=True,planted_rating=True,equal_ratings=True,descriptive=True)


def run(unit,d,mode):
    result={}
    for member,path,_,meta in original.sources():
        dictionary={r['name']:r for r in read(meta)['features']}
        if any(k not in dictionary for k in original.ITEMS) or any(dictionary[k]['answer_categories']!='6' for k in original.ITEMS[1:]):
            result[member]={'status':'unbound rating scale'}
            continue
        cols=list(dict.fromkeys([*original.clock.CLOCKS,*original.ITEMS]))
        data=pd.read_csv(path,sep='\t',usecols=cols,dtype={'id':str},low_memory=False)
        timing,counts=original.clock.chronology(data)
        rows,defs=original.construct(data,timing,counts['cap_minutes'])
        rows=rows.copy()
        rows['ordinal']=data.loc[rows.index,'day']
        result[member]=dict(clock=counts,consecutive_triples=defs['consecutive_triples'],
            **fit(rows,sorted(timing.id.unique()),20261128+int(member)))
    freeze(d/(mode+'_DRV2.json'),result)


def check(unit,d):
    files=[d/(k+'_DRV2.json') for k in ('execute','verify')]
    if read(files[0])!=read(files[1]):raise ValueError('Centred rating source replay differs')
    return {p.name:filehash(p) for p in files}
