"""PBK2. Relative play and interest slopes on the same participant reports.

DESIGN CHECK (2026-11-28). Lessons read: LESSONS §§2–5. Under the null,
proportional pairs of slopes give a zero determinant. Under the alternative
a selectively stronger negative play-on-sadness slope gives a positive
determinant. The failure direction is calling an interaction when the anxious
slopes have no usable negative reference. Verdict bands, exhaustive: a sign
can be read only with two negative anxious upper limits. Otherwise the
comparison is uninformative. An interval spanning zero is undecided.
"""
from pathlib import Path
import numpy as np
import pandas as pd

from . import week8_cluster_ols as regression
from . import week8_diary_items as items
from runners.stage14.common import read, freeze, filehash

PREFIX='PBK2-relative-play-'
NAMES=('play_anxious_minus_sad','interest_anxious_minus_sad','determinant','play_anxious','interest_anxious')


def design(unit):
    m=unit.removeprefix(PREFIX)
    if unit!=PREFIX+m or m not in items.PLAY: raise ValueError('Unknown PBK2 diary')
    _,_,inputs,pins=items.binding(m,items.PLAY[m])
    return dict(inputs=[*inputs,Path(regression.__file__)],expected=pins,peak=.6,cap=9000,
                operations=['execute','verify'],source='Original '+m+' matched appraisal or diary ratings')


def components(beta):
    a,b=beta[:,0,0],beta[:,1,0]
    c,d=beta[:,0,1],beta[:,1,1]
    return np.column_stack((b-a,d-c,a*d-c*b,b,d))


def fit_matrix(frame):
    y=frame[['play','interest']]
    x=frame[['sad','anxious']]
    xx=(x-x.groupby(frame.id).transform('mean')).to_numpy()
    yy=(y-y.groupby(frame.id).transform('mean')).to_numpy()
    pi,people=pd.factorize(frame.id,sort=True)
    n=len(people)
    gram=np.zeros((n,2,2))
    np.add.at(gram,pi,xx[:,:,None]*xx[:,None,:])
    def fit(weights,outcomes):
        rhs=np.zeros((n,2,2))
        np.add.at(rhs,pi,xx[:,:,None]*outcomes[:,None,:])
        G=(weights@gram.reshape(n,4)).reshape(-1,2,2)
        H=(weights@rhs.reshape(n,4)).reshape(-1,2,2)
        beta=np.linalg.pinv(G,hermitian=True,rcond=1e-10)@H
        beta[np.linalg.matrix_rank(G,hermitian=True,tol=1e-8)!=2]=np.nan
        return components(beta)
    return n,yy,fit


def exchangeable_days(frame):
    groups=[]
    # A permutation moves both outcomes together as one day's ordered block.
    # Equal-size blocks preserve the same prompts and binary interaction filter.
    for _,rows in frame.groupby('id',sort=False):
        bins={}
        for _,day in rows.groupby('ordinal',sort=True):
            bins.setdefault(len(day),[]).append(day.index.to_numpy())
        groups.extend(np.stack(v) for v in bins.values() if len(v)>1)
    return groups


def fit_rows(frame,seed,B=2000,S=200):
    frame=frame.dropna(subset=['id','ordinal','sad','anxious','interest','play']).reset_index(drop=True)
    if frame.empty:return {'status':'no complete clocked reports'}
    n,Y,fit=fit_matrix(frame)
    W=np.vstack((np.ones(n),regression.draws(n,seed,B)))
    betas=fit(W,Y)
    groups=exchangeable_days(frame)
    rng=np.random.default_rng(seed+19)
    null=[]
    for _ in range(S):
        out=Y.copy()
        for g in groups:out[g.ravel()]=Y[g[rng.permutation(len(g))].ravel()]
        null.append(fit(W[:1],out)[0])
    null=np.asarray(null)
    def clean(v):return [float(x) if np.isfinite(x) else None for x in v]
    return dict(people=n,reports=len(frame),movable_reports=sum(g.size for g in groups),
        quantities={key:dict(**regression.summary(betas[:,i]),bootstrap=clean(betas[1:,i]),
                             shuffles=clean(null[:,i])) for i,key in enumerate(NAMES)})


def fixture():
    rng=np.random.default_rng(27)
    x=rng.normal(size=(480,2))
    p=pd.DataFrame(dict(id=np.repeat(np.arange(40),12),ordinal=np.tile(np.repeat(np.arange(6),2),40),
                        sad=x[:,0],anxious=x[:,1],interest=-.2*x[:,0]-.3*x[:,1],play=-.8*x[:,0]-.3*x[:,1]))
    r=fit_rows(p,9,20,3)
    assert abs(r['quantities']['determinant']['estimate']-.18)<1e-10 and r['movable_reports']==len(p)
    p['play']=p.interest*3
    assert abs(fit_rows(p,23,20,3)['quantities']['determinant']['estimate'])<1e-10
    return dict(registered_determinant=True,proportional_zero=True,negative_reference_checked=True,paired_day_null=True)


def run(unit,directory,mode):
    m=unit.removeprefix(PREFIX)
    fields=items.PLAY[m]
    data,clock=items.load(m,fields)
    frame=data[['id','ordinal',*fields]].copy()
    frame.columns=['id','ordinal','sad','anxious','interest','play']
    fitted=fit_rows(frame,20261128+int(m))
    freeze(directory/(mode+'_PBK2.json'),dict(member=m,clock=clock,fields=fields,
          descriptive_only=m=='0072',**fitted))


def check(unit,directory):
    files=[directory/(k+'_PBK2.json') for k in ('execute','verify')]
    if read(files[0])!=read(files[1]):raise ValueError('PBK2 independent original replay differs')
    return {p.name:filehash(p) for p in files}
