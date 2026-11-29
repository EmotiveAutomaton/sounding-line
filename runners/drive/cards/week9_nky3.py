"""Within-person need weights in the Neubauer ratings, with three-item reliability."""
from itertools import combinations
from pathlib import Path

import numpy as np
import pandas as pd

from . import week8_nky1 as prior, week9_local as local, week9_ratings as source
from .week9_local import checked as check
from runners.stage14.common import read

UNIT = "NKY3-neubauer-six-needs"
KEYS = ["aut_sat", "aut_dis", "com_sat", "com_dis", "rel_sat", "rel_dis"]
FEELINGS = ["pa"+str(i) for i in range(1,6)] + ["na"+str(i) for i in range(1,6)]
REGISTERED = {"na4":"aut_dis", "na5":"com_dis", "pa4":"com_sat"}


def design(unit):
    if unit != UNIT:
        raise ValueError("Unknown Neubauer comparison")
    files, pins = source.inputs(source.DIARY, ["data study 2.dat", "data dictionary.docx"])
    return local.design("NKY3","Neubauer Study 2, CC BY 4.0",
                        [*files, Path(prior.__file__), Path(prior.model.__file__)],pins,55000,2.,
                        ["SET5-ewhvs-ratings-admission"])


def reliability(mean_pair):
    return np.divide(3*mean_pair,1+2*mean_pair,out=np.full_like(mean_pair,np.nan),
                     where=1+2*mean_pair>0)


def fit(gram, rhs, products, count):
    gram = gram / count[:,None,None]
    alpha = reliability(products / count[:,None])
    idx = np.arange(len(KEYS))
    gram[:,idx,idx] = alpha
    good = (np.isfinite(alpha).all(1) & (alpha>0).all(1) & (alpha<=1+1.e-9).all(1))
    selected = np.flatnonzero(good)
    keep = selected[np.linalg.eigvalsh(gram[selected])[:,0]>1.e-9]
    beta = np.full_like(rhs,np.nan)
    beta[keep] = np.linalg.solve(gram[keep],rhs[keep]/count[keep,None,None])*np.sqrt(alpha[keep,:,None])
    return beta,alpha


def fixture():
    v=np.repeat(.5,6)[None,:];g=np.eye(6)[None,:,:];y=np.eye(6)[None,:,:]
    out,a=fit(g,y,v,np.array([1.]))
    np.testing.assert_allclose(a,.75)
    np.testing.assert_allclose(out[0],np.eye(6)/np.sqrt(.75))
    null,_=fit(g,np.zeros_like(y),v,np.array([1.]))
    np.testing.assert_allclose(null,0)
    assert np.isnan(fit(g,y,-v,np.array([1.]))[0]).all()
    return {"known_equal_pair_correlation":.5,"three_item_reliability":.75,"null_weight":0}


def run(unit,directory,mode):
    frame,counts=source.neubauer()
    groups=read(source.folder(source.DIARY)/"SCHEMA.json")["daily_need_items"]
    raw=[c for k in KEYS for c in groups[k]]
    f=frame.dropna(subset=raw+FEELINGS).copy()
    z=prior.within(f[raw+FEELINGS],f.id)
    x=[];pairs=[]
    for k in KEYS:
        a=z[groups[k]]
        x.append(prior.within(a.mean(axis=1,skipna=False),f.id))
        pairs.append(sum(a[i]*a[j] for i,j in combinations(a.columns,2))/3)
    x=np.column_stack(x);pairs=np.column_stack(pairs);y=z[FEELINGS].to_numpy()
    mask=np.isfinite(x).all(1)&np.isfinite(pairs).all(1)&np.isfinite(y).all(1)
    x,pairs,y=x[mask],pairs[mask],y[mask]
    people,ids=pd.factorize(f.id.to_numpy()[mask],sort=True)
    n=len(ids)
    if n<20:raise ValueError("Insufficient complete person-day support")
    lengths=np.bincount(people);g=np.zeros((n,6,6));h=np.zeros((n,6,10));pr=np.zeros((n,6))
    np.add.at(g,people,x[:,:,None]*x[:,None,:])
    np.add.at(h,people,x[:,:,None]*y[:,None,:])
    np.add.at(pr,people,pairs)
    w=np.vstack((np.ones(n),prior.model.draws(n,39,2000)))
    b,a=fit((w@g.reshape(n,-1)).reshape(-1,6,6),(w@h.reshape(n,-1)).reshape(-1,6,10),w@pr,w@lengths)
    def summary(vec):
        return prior.model.summary(vec)
    effects={name:{k:summary(b[:,j,i]) for j,k in enumerate(KEYS)} for i,name in enumerate(FEELINGS)}
    contrasts={}
    for name,k in REGISTERED.items():
        i=FEELINGS.index(name);j=KEYS.index(k)
        contrasts[name]=summary(b[:,j,i]-np.delete(b[:,:,i],j,axis=1).max(axis=1))
    for j in (0,2,4):
        contrasts[KEYS[j][:3]+"_bad_minus_good"]=summary(b[:,j+1,5:].mean(axis=1)-b[:,j,:5].mean(axis=1))
    rng=np.random.default_rng(106)
    days=[np.flatnonzero(people==person) for person in range(n)]
    shuffled=[]
    for _ in range(200):
        perm=np.arange(len(y))
        for block in days:
            perm[block]=rng.permutation(block)
        simulated,_=fit(g.sum(0)[None,:,:],(x.T@y[perm])[None,:,:],pr.sum(0)[None,:],np.array([len(y)]))
        shuffled.append(simulated[0])
    reference=np.stack(shuffled)
    controls=fixture()
    controls["whole_day_shuffle_intervals"]={name:{k:(np.quantile(reference[:,j,i],[.025,.975]).tolist()
        if np.isfinite(reference[:,j,i]).all() else None) for j,k in enumerate(KEYS)} for i,name in enumerate(FEELINGS)}
    counts.update(complete_varied_people=n,complete_varied_days=len(x))
    local.summary(directory,mode,counts,controls,dict(weights=effects,contrasts=contrasts,
                  reliability={k:summary(a[:,j]) for j,k in enumerate(KEYS)},
                  scope="Common complete person-days for all ten feelings. Positive dissatisfaction weights on negative affect and satisfaction weights on positive affect are averaged within their five-item sets."))
