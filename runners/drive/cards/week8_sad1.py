"""SAD1. Sadness across continuous runs of elevated reported shortfall.

DESIGN CHECK (2026-11-28). Lessons read: LESSONS §§2–5. Under the null,
constant within-run outcomes give zero steps. Under the alternative a planted
third-day step is recovered. The failure direction is a rise induced by joining
across an unanswered day or by selecting a noisy first report. Verdict bands,
exhaustive: above +0.10 or below -0.10 on the final pooled third-day interval
supports a rise or fade. Other intervals are undecided. Item fits are descriptive.
"""
from pathlib import Path
import numpy as np
import pandas as pd

from . import week8_diary_items as items
from runners.stage14.common import read, freeze, filehash

PREFIX='SAD1-steady-days-'
LIMIT=100


def study_fields(member):
    return list(dict.fromkeys([*items.SAD[member],
                              *(field for family in items.NEEDS[member].values() for field in family)]))


def design(unit):
    member=unit.removeprefix(PREFIX)
    if unit!=PREFIX+member or member not in items.SAD: raise ValueError('Unknown SAD1 source')
    _,_,inputs,pins=items.binding(member,study_fields(member))
    return dict(inputs=inputs,expected=pins,peak=.85,cap=11000,operations=['execute','verify'],
                source='Original '+member+' diary and provider item dictionary')


def run_indices(t,x):
    result=[]
    i=0
    while i<len(x):
        if not np.isfinite(x[i]) or x[i]<.5:
            i+=1
            continue
        end=i+1
        while end<len(x) and t[end]==t[end-1]+1 and x[end]>=.5 and abs(x[end]-x[i])<=.75:
            end+=1
        if end-i>=3:
            result.append(np.arange(i,end))
            i=end
        else:
            i+=1
    return result


def zscore(x):
    spread=x.std(ddof=0)
    return (x-x.mean())/spread if spread>0 else x*0


def daily(f,need,feeling,sign,min_prompts):
    a=f.dropna(subset=['ordinal'])
    g=a.groupby(['id','ordinal'],sort=True)[[need,feeling]]
    values=g.mean().where(g.count()>=min_prompts)
    for field in (need,feeling):
        values[field]=values[field].groupby(level=0).transform(zscore)
    return values.rename(columns={need:'x',feeling:'y'}).assign(x=lambda d:d.x*sign).reset_index()


def sample_rows(d,roster):
    person=roster.get_indexer(d.id)
    day=d.ordinal.to_numpy(int)
    if np.any(person<0): raise ValueError('Person outside frozen diary roster')
    x,y=d.x.to_numpy(float),d.y.to_numpy(float)
    groups=[]
    for _,indices in d.groupby('id',sort=False).indices.items():
        groups.extend(indices[a] for a in run_indices(day[indices],x[indices]))
    supported=[v for v in groups if np.isfinite(y[v]).all()]
    return person,day,x,y,groups,supported


def model_parts(person,day,x,y,runs,people):
    # Use all available sadness person-days for the study-day adjustment.
    _,dt=np.unique(day,return_inverse=True)
    daily_n=np.zeros((people,dt.max()+1))
    ok=np.isfinite(y)
    np.add.at(daily_n,(person[ok],dt[ok]),1)
    ix=np.concatenate(runs)
    pos=np.concatenate([np.arange(1,len(i)+1) for i in runs])
    X=np.column_stack((x[ix],pos==2,pos==3,pos>=4)).astype(float)
    offsets=np.r_[0,np.cumsum([len(r) for r in runs])]
    for a,b in zip(offsets[:-1],offsets[1:]): X[a:b]-=X[a:b].mean(axis=0)
    row_people=person[ix]
    gram=np.zeros((people,4,4))
    np.add.at(gram,row_people,X[:,:,None]*X[:,None,:])
    day_x=np.zeros((people,daily_n.shape[1],4))
    np.add.at(day_x,(row_people,dt[ix]),X)
    def fit(Y,W):
        sums=np.zeros_like(daily_n)
        np.add.at(sums,(person[ok],dt[ok]),Y[ok])
        rhs=np.zeros((people,4))
        np.add.at(rhs,row_people,X*Y[ix,None])
        results=[]
        for w in np.array_split(W,max(1,(len(W)+31)//32)):
            n=w@daily_n
            means=np.divide(w@sums,n,out=np.zeros_like(n),where=n>0)
            cross=w@rhs-np.einsum('bd,bdk->bk',means,(w@day_x.reshape(people,-1)).reshape(len(w),-1,4))
            A=(w@gram.reshape(people,16)).reshape(-1,4,4)
            inv=np.linalg.pinv(A,hermitian=True,rcond=1e-10)
            coeff=(inv@cross[...,None])[...,0]
            # A missing fourth day cannot invalidate an estimable day-three step.
            estimable=np.linalg.norm(inv@A-np.eye(4),axis=1)<1e-6
            results.append(np.where(estimable,coeff,np.nan))
        return np.vstack(results)
    return fit


def numbers(a):
    return [float(v) if np.isfinite(v) else None for v in a]


def estimates(d,roster,seed,min_prompts,descriptive):
    if d.empty:return {'status':'unavailable clock or no days'}
    p,day,x,y,candidates,runs=sample_rows(d,roster)
    support=dict(runs_on_shortfall=len(candidates),complete_runs=len(runs),
                 incomplete_runs_excluded=len(candidates)-len(runs),people=len({p[r[0]] for r in runs}),
                 minimum_prompts=min_prompts,binary_event_description=descriptive)
    if len(runs)<LIMIT:return {'status':'below 100 complete runs','support':support}
    N=len(roster)
    weights=np.vstack((np.ones(N),np.random.default_rng(seed).multinomial(N,np.full(N,1/N),size=2000)))
    one=weights[:1]
    shuffle_sets=[v[np.isfinite(y[v])] for v in d.groupby('id',sort=False).indices.values()]
    def panel(parts):
        fit=model_parts(p,day,x,y,parts,N)
        beta=fit(y,weights)
        rng=np.random.default_rng(seed+31)
        null=[]
        for _ in range(200):
            shuffled=y.copy()
            for indices in shuffle_sets: shuffled[indices]=rng.permutation(y[indices])
            null.append(numbers(fit(shuffled,one)[0,1:]))
        return {'steps_2_3_4plus':numbers(beta[0,1:]),'bootstrap_steps':[numbers(b) for b in beta[1:,1:]],
                'shuffle_steps':null}
    out={'status':'item description','support':support,'ordinary':panel(runs)}
    five=[r for r in runs if len(r)>=5]
    out['five_day_runs']=len(five)
    if len(five)>=2 and np.max(day)-np.min(day)+1>=20:
        out['five_day_description']=panel(five)
    return out


def fixture():
    a=np.array([.7,1.5,1.1,1.1,1.1,.1,.9,.8,.9])
    r=run_indices(np.array([1,2,3,4,5,6,8,9,11]),a)
    assert [v.tolist() for v in r]==[[1,2,3,4]]
    # Independent comparison with explicit run and study-day nuisance adjustments.
    rng=np.random.default_rng(2)
    nr=24
    p=np.repeat(np.arange(nr),5)
    day=np.concatenate([np.arange(5)+i%3 for i in range(nr)])
    x=rng.normal(size=len(p))
    groups=[np.arange(i*5,i*5+5) for i in range(nr)]
    pos=np.tile(np.arange(1,6),nr)
    y=(pos==3)*.7+rng.normal(size=len(p))
    W=np.ones((1,nr))
    got=model_parts(p,day,x,y,groups,nr)(y,W)[0]
    ref=pd.Series(y).groupby(day).transform('mean')
    X=np.column_stack((x,pos==2,pos==3,pos>=4,pd.get_dummies(p).to_numpy()))
    expected=np.linalg.lstsq(X,y-ref,rcond=None)[0][:4]
    assert np.allclose(got,expected)
    assert np.allclose(model_parts(p,day,x,y,groups,nr)(np.ones_like(y),W),0)
    return dict(missed_day=True,fixed_effect_replay=True,constant_outcome=True,draws=2000,shuffles=200)


def run(unit,directory,mode):
    member=unit.removeprefix(PREFIX)
    frame,clock=items.load(member,study_fields(member))
    roster=pd.Index(sorted(frame.id.unique()))
    need_min=1 if member in items.DAILY else 2
    pairs=[]
    for family,fields in items.NEEDS[member].items():
        for need,sign in fields.items():
            for feeling in items.SAD[member]:
                values=daily(frame,need,feeling,sign,need_min)
                fitted=estimates(values,roster,20261128+int(member),need_min,member=='0060')
                pairs.append(dict(family=family,need=need,feeling=feeling,**fitted))
    freeze(directory/(mode+'_SAD1.json'),dict(member=member,clock=clock,pairs=pairs))


def check(unit,directory):
    files=[directory/(k+'_SAD1.json') for k in ('execute','verify')]
    if read(files[0])!=read(files[1]):raise ValueError('Independent source replay differs')
    return {p.name:filehash(p) for p in files}
