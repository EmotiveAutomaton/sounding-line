"""NKY1. Within-person feeling weights for simultaneous diary need ratings.

DESIGN CHECK (2026-11-28). Lessons read: LESSONS §§2–5. Under the null
duplicating scaled feelings does not create a preference between needs.
Under the alternative a planted single-need response has the largest weight
on that need. The failure direction is a spurious lead from unequal item noise.
Verdict bands, exhaustive: the top directional weight must clear every other
weight in the joint bootstrap. Without such a gap the ranking is undecided.
Single-family fits are descriptive.
"""
from pathlib import Path
import numpy as np
import pandas as pd

from . import week8_diary_items as items
from . import week8_pbk2 as play
from . import week8_cluster_ols as model
from runners.stage14.common import read, freeze, filehash

PREFIX='NKY1-diary-weights-'
FEELINGS={
 '0039':{'sadness':['depressed']},
 '0056':{'sadness':['int_sad'],'anger':['int_angry'],'fear':['int_anxious'],'interest':['int_enthusiastic']},
 '0057':{'sadness':['int_sad'],'anger':['int_angry'],'fear':['int_anxious'],'interest':['int_enthusiastic']},
 '0060':{'sadness':['sad','depressed'],'anger':['angry'],'fear':['afraid'],'interest':['enthusiastic']},
 '0062':{'sadness':['sad_daily'],'anger':['angry_daily'],'fear':['afraid_daily']},
 '0063':{'sadness':['down'],'fear':['anxious'],'interest':['inspired']},
 '0064':{'sadness':['sad'],'anger':['angry'],'fear':['nervous','afraid'],'interest':['enthusiastic','inspired','interested']},
 '0070':{'sadness':['sad','gloomy'],'anger':['angry'],'fear':['nervous','fearful'],'interest':['enthusiastic']},
 '0072':{'sadness':['parent_sad'],'anger':['parent_angry'],'fear':['parent_afraid']}}


def needs(m):
    return {family:fields for family,fields in items.NEEDS[m].items()
            if not (m in ('0062','0072') and family=='respect')}


def fields(m):
    return [k for f in needs(m).values() for k in f]+[k for ff in FEELINGS[m].values() for k in ff]


def design(unit):
    m=unit.removeprefix(PREFIX)
    if m not in FEELINGS or unit!=PREFIX+m:raise ValueError('Unknown need diary')
    _,_,inputs,pins=items.binding(m,fields(m))
    return dict(inputs=[*inputs,Path(model.__file__),Path(play.__file__)],expected=pins,cap=4500,peak=.6,
                source='Open '+m+' diary with its item dictionary',operations=['execute','verify'])


def within(f,person):
    groups=f.groupby(person,sort=False)
    scale=groups.transform('std',ddof=0)
    return (f-groups.transform('mean'))/scale.where(scale>0)


def analyze(frame,m,feeling,interest,seed,B=2000,S=200):
    ns=needs(m)
    cols=[k for family in ns.values() for k in family]
    q=frame.dropna(subset=['ordinal',feeling,*cols]).reset_index(drop=True).copy()
    if q.empty:return {'status':'no complete reports'}
    z=within(q[[*cols,feeling]],q.id)
    predictors=[]
    products=[]
    for name,mapping in ns.items():
        oriented=z[list(mapping)]*pd.Series(mapping)
        predictors.append(within(oriented.mean(axis=1,skipna=False),q.id))
        if len(mapping)==2:products.append(oriented.prod(axis=1,skipna=False))
        else:products.append(pd.Series(np.ones(len(q)),index=q.index))
    x=pd.concat(predictors,axis=1).to_numpy()
    y=z[feeling].to_numpy()
    pairs=pd.concat(products,axis=1).to_numpy()
    valid=np.isfinite(x).all(1)&np.isfinite(y)&np.isfinite(pairs).all(1)
    x,y,pairs=x[valid],y[valid],pairs[valid]
    q=q.loc[valid].reset_index(drop=True)
    if q.empty:return {'status':'no complete within-person variation'}
    people,roster=pd.factorize(q.id,sort=True)
    N,K=len(roster),len(ns)
    lengths=np.bincount(people,minlength=N)
    gram=np.zeros((N,K,K))
    pair_sums=np.zeros((N,K))
    np.add.at(gram,people,x[:,:,None]*x[:,None,:])
    np.add.at(pair_sums,people,pairs)
    doubled=[j for j,mapping in enumerate(ns.values()) if len(mapping)==2]
    def fit(W,outcome):
        counts=W@lengths
        G=(W@gram.reshape(N,-1)).reshape(-1,K,K)/counts[:,None,None]
        correlations=(W@pair_sums)/counts[:,None]
        reliability=np.ones((len(W),K))
        for j in doubled:
            r=correlations[:,j]
            reliability[:,j]=np.divide(2*r,1+r,out=np.full_like(r,np.nan),where=1+r>0)
            G[:,j,j]=reliability[:,j]
        rhs=np.zeros((N,K))
        np.add.at(rhs,people,x*outcome[:,None])
        h=(W@rhs)/counts[:,None]
        # Negative reliabilities or non-positive corrected covariance cannot rank needs.
        finite=np.isfinite(G).all((1,2))&(reliability>0).all(1)&(reliability<=1+1e-9).all(1)
        beta=np.full_like(h,np.nan)
        ids=np.flatnonzero(finite)
        if ids.size:
            ix=ids[np.linalg.eigvalsh(G[ids])[:,0]>1e-9]
            beta[ix]=np.linalg.solve(G[ix],h[ix,:,None])[:,:,0]*np.sqrt(reliability[ix])
        return beta,reliability
    weights=np.vstack((np.ones(N),model.draws(N,seed,B)))
    beta,rel=fit(weights,y)
    exchange=play.exchangeable_days(q)
    rng=np.random.default_rng(seed+67)
    null=[]
    for _ in range(S):
        shuffled=y.copy()
        for g in exchange:shuffled[g.ravel()]=y[g[rng.permutation(len(g))].ravel()]
        null.append(fit(weights[:1],shuffled)[0][0])
    null=np.asarray(null)
    def clean(vec):return [float(v) if np.isfinite(v) else None for v in vec]
    results={}
    for j,key in enumerate(ns):
        results[key]=dict(**model.summary(beta[:,j]),bootstrap=clean(beta[1:,j]),shuffles=clean(null[:,j]),
                          reliability=float(rel[0,j]) if np.isfinite(rel[0,j]) else None)
    gap=None
    if K>1 and np.isfinite(beta[0]).all():
        ordered=beta*(-1 if interest else 1)
        lead=int(ordered[0].argmax())
        difference=ordered[:,lead]-np.delete(ordered,lead,axis=1).max(axis=1)
        gap={'top':list(ns)[lead],**model.summary(difference)}
    return dict(people=N,reports=len(q),movable_reports=sum(g.size for g in exchange),
                weights=results,gap=gap,single_family=K==1)


def fixture():
    rng=np.random.default_rng(42);n=300
    f=pd.DataFrame({'id':np.repeat(np.arange(30),10),'ordinal':np.tile(np.arange(10),30)})
    for k in fields('0063'):f[k]=rng.normal(size=n)
    f['down']=-f['part_of_company']
    out=analyze(f,'0063','down',False,123,20,5)
    assert out['gap']['top']=='belonging' and out['gap']['interval'][0]>.9
    f2=pd.DataFrame({'id':f.id,'ordinal':f.ordinal,'parent_sad':rng.normal(size=n)})
    for mapping in needs('0072').values():
        true=rng.normal(size=n)
        for k,sign in mapping.items():f2[k]=sign*(true+.15*rng.normal(size=n))
    a=analyze(f2,'0072','parent_sad',False,34,20,3)
    assert all(.8<r['reliability']<=1 for r in a['weights'].values())
    return dict(planted_winner=True,paired_reliability=True,common_person_draws=True)


def run(unit,directory,mode):
    m=unit.removeprefix(PREFIX)
    frame,clock=items.load(m,fields(m))
    output={}
    for family,keys in FEELINGS[m].items():
        for key in keys:output[key]=dict(feeling_family=family,**analyze(frame,m,key,family=='interest',20261128+int(m)))
    freeze(directory/(mode+'_NKY1.json'),dict(member=m,clock=clock,outcomes=output))


def check(unit,directory):
    files=[directory/(k+'_NKY1.json') for k in ('execute','verify')]
    if read(files[0])!=read(files[1]):raise ValueError('NKY1 independent source replay differs')
    return {p.name:filehash(p) for p in files}
