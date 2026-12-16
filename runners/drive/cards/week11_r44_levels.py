"""U11-levels. Compare diary means with the same means plus held personal fits.

DESIGN CHECK (2026-12-15)
Lessons read: LESSONS on fold leakage, stable ordering, bootstrap units and L73.
Gates, null/alternative/direction: under the null personal slopes add no
held-out information. Under the alternative they raise forecast accuracy.
Leakage across folds can push gain above zero under the null. Copies of
one person always stay in one fold. Training data set every feature scale.
Verdict bands per arm, exhaustive: descriptive at every gain, including
negative values. Stop if a roster, fitted axis or held feature is missing.
"""
from pathlib import Path
import numpy as np
import pandas as pd
from runners.stage14.common import filehash,read
from . import week11_r44_diary as diary
from .week11_r44_common import ROOT,design_for,interval,result,summary

WEIGHTS=ROOT/'T21-0057/local-weights.json'


def scores(x,y,fold,p,width):
    # Multiplicities give the same fits as duplicate rows, including the intercept.
    err=np.zeros(2)
    for k in range(10):
        test=fold==k
        w=p*(~test)
        mean=np.average(x,axis=0,weights=w)
        scale=np.sqrt(np.average((x-mean)**2,axis=0,weights=w))
        z=(x-mean)/np.where(scale>1.e-12,scale,1.)
        target=y-np.average(y,weights=w)
        gram=z.T@(w[:,None]*z)+np.eye(z.shape[1])
        rhs=z.T@(w*target)
        for j,d in enumerate((width,z.shape[1])):
            beta=np.linalg.solve(gram[:d,:d],rhs[:d])
            err[j]+=p[test]@((target[test]-z[test,:d]@beta)**2)
    total=p@((y-np.average(y,weights=p))**2)
    if total<=0:
        raise ValueError('No trait variation')
    base,full=1-err/total
    return np.array([base,full,full-base])


def design():
    rng=np.random.default_rng(0)
    x=rng.normal(size=(100,4))
    f=np.arange(100)%10
    p=np.tile([1,0,2,1],25)
    # A known held signal in the last column must add predictive information.
    y=x[:,-1]
    got=scores(x,y,f,p,2)
    idx=np.repeat(np.arange(len(p)),p)
    np.testing.assert_allclose(got,scores(x[idx],y[idx],f[idx],np.ones(len(idx)),2))
    assert got[2]>.7 and abs(scores(x,y,f,p,4)[2])<1.e-12
    pins=diary.pins('U11-bind')
    pins[WEIGHTS]=read(WEIGHTS.parent/'COMPLETE.json')['results'][WEIGHTS.name]
    for path in [Path(diary.__file__),Path(__file__)]:
        pins[path]=filehash(path)
    return design_for('OpenESM 0057 mean reports and saved all-feature T21 fits',
                      ['U11-bind','T21-0057'],pins,cap=3600,peak=1.6)


def run(u,directory):
    saved=read(WEIGHTS)
    ids=pd.Index([str(v) for v in saved['id']])
    target=result('T21-0057')['panels']['all-features']['outcomes']['int_pleasure']
    if not ids.is_unique or len(ids)!=1252 or not np.array_equal(saved['w'][0],target['w']):
        raise ValueError('Unexpected fit roster or axis')
    dial=np.asarray(saved['dial'][0],float)
    split=np.asarray(saved['split'][0],float)
    if dial.shape!=(2,len(ids)) or split.shape!=(2,len(ids),6):
        raise ValueError('Wrong person dimensions')
    cols=diary.diary.FEELINGS+['pleasure6']+diary.diary.FEATURES
    levels=diary.interactions('0057').groupby('id')[cols].mean().reindex(ids)
    traits=diary.scores('0057').reindex(ids)
    x=np.column_stack((levels.to_numpy(float),dial.mean(axis=0),split.mean(axis=0)))
    if not np.isfinite(x).all() or len(cols)!=21:
        raise ValueError('Incomplete level or personal weight')
    cells={}
    for name,values in traits.items():
        rng=np.random.default_rng(0)
        keep=values.notna().to_numpy()
        y=values[keep].to_numpy(float)
        n=len(y)
        fold=rng.permutation(n)%10
        features=x[keep]
        point=scores(features,y,fold,np.ones(n),len(cols))
        boot=np.array([scores(features,y,fold,np.bincount(rng.integers(n,size=n),minlength=n),
                              len(cols)) for _ in range(200)])
        cells[name]=dict(people=n,**{label:interval(value,boot[:,j]) for j,(label,value) in
                         enumerate(zip(['means','with weights','gain'],point))})
    summary(directory,u,decision='description',cells=cells,
            limit='This describes people with a saved fit and a completed trait scale. '
                  'Diary means and personal weights can both reflect which situations they encountered. '
                  'The saved weight estimates share a common reference fit.')
