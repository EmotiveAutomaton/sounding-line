"""Partner consensus and within-rater choice fits on the pinned Columbia edition.

DESIGN CHECK (2026-11-28). Lessons read: LESSONS §§2–3 and CONTROLS §1.
Under the null, shuffling choices within raters leaves the population slope at zero.
Under the alternative, a planted
attraction to ambition the ambition slope is positive even with rater intercepts.
One halo-prone rater must contribute nothing to her own predictor. Bootstrap
raters and partners separately. A term qualifies only on the same side of zero
in both intervals. Verdict bands per arm, exhaustive: a clear positive ambition term supports the registered rank
reading. Clear positive intelligence alone is compatible with a cue or intelligence
itself. Neither term clear is the no-clear-draw reading. Unpredicted directions,
singular fits and incompatible bounds are undecided. For GAT4 a negative bend
requires two intervals below zero. Otherwise distinguish an undetected bend
from an opposite or unidentified contrast. Descriptive models cannot decide either row.
"""
import hashlib
from pathlib import Path
from zipfile import ZipFile
import numpy as np
import pandas as pd
from scipy.special import logit
from . import week7_gat2 as original
from . import week8_gear as gear
from .week8_adm2 import data_root
from runners.stage14.common import filehash, freeze, read

UNITS = {'GAT3-consensus-v2':'GAT3','GAT4-flexible-bend-v2':'GAT4'}
SCHEMA = '_handoffs/repo-requests/DC-20261128-CURATOR-0645/SPEED_DATING_SCHEMA.json'
PIN = '9b5e059a8ed6d4c54fabf369fb4dfa8b6e9b21dab7705b6c1c6ee86503ba87cf'
RATINGS = ('amb','intel','attr')


def source():
    base=data_root()
    schema=base/SCHEMA
    rec=read(schema)
    if rec['archive_sha256']!=PIN or rec['csv_member']!='Speed Dating Data.csv':
        raise ValueError('Keyed edition or table differs')
    path=(base/rec['archive']).resolve()
    path.relative_to(base.resolve())
    return schema,path,rec


def design(unit):
    card=UNITS[unit]
    schema,path,_=source()
    return dict(inputs=[gear.ADDENDUM,schema,path,Path(__file__),Path(original.__file__)],
                expected={path:PIN}, cap=20000,peak=.6,operations=['execute','verify'],
                source='Keyed Columbia speed-dating edition, class P')


def consensus(frame):
    v=frame.copy()
    for field in RATINGS:
        x=v[field].where(v[field].between(1,10))
        # A repeat rating by the same rater is one vote. Leave that rater's
        # whole contribution out, including any repeated encounter.
        votes=x.groupby([v.pid,v.iid]).mean().rename('vote').reset_index()
        grouped=votes.groupby('pid').vote
        votes['others']=(grouped.transform('sum')-votes.vote.fillna(0))/(
            grouped.transform('count')-votes.vote.notna().astype(int)).replace(0,np.nan)
        v['c_'+field]=v.set_index(['pid','iid']).index.map(votes.set_index(['pid','iid']).others)
    return v


def spline(x):
    x=np.asarray(x,float)
    k=np.quantile(x,[0,.25,.5,.75,1])
    if len(np.unique(k))!=5:raise ValueError('Five distinct registered knots unavailable')
    def d(t):
        return (np.maximum(x-t,0)**3-np.maximum(x-k[-1],0)**3)/(k[-1]-t)
    return np.column_stack([x,*(d(t)-d(k[-2]) for t in k[:3])])


def analyze(f, X, names, logistic=False, draws=2000, shuffles=200):
    valid=np.isfinite(X).all(axis=1)&f.dec.isin([0,1]).to_numpy()
    subset=f.loc[valid].copy();X=np.asarray(X)[valid]
    repeat=subset.groupby('iid').iid.transform('size').to_numpy()>=2
    subset=subset[repeat];X=X[repeat]
    if not len(X):return {'status':'No complete repeated-rater cases.'}
    r=pd.factorize(subset.iid,sort=True)[0];p=pd.factorize(subset.pid,sort=True)[0]
    y=subset.dec.to_numpy(float)
    if min(r.max(),p.max())<1:return {'status':'Insufficient rater or partner clusters.'}
    n=np.bincount(r)
    def estimate(w,y):
        if logistic:
            other=logit((np.bincount(r,y)[r]-y+.5)/n[r])
            value=original.slope(np.column_stack((np.ones(len(X)),X,other)),y,w)
            # Original helper returns coordinate 3, which is the edge in our design.
            return None if value is None else np.array([value])
        n_w=np.bincount(r,w).clip(1e-30)
        z=np.column_stack((X,y))
        mean=np.column_stack([np.bincount(r,w*col)/n_w for col in z.T])
        z-=mean[r]
        g=z.T@(w[:,None]*z)
        if np.linalg.matrix_rank(g[:-1,:-1])<X.shape[1]:return None
        return np.linalg.solve(g[:-1,:-1],g[:-1,-1])
    ones=np.ones(len(X))
    point=estimate(ones,y)
    if point is None:return {'status':'The registered design is rank deficient or the fit did not converge.'}
    rng=np.random.default_rng(2026112803)
    intervals={}
    for label,cl in [('rater',r),('partner',p)]:
        k=cl.max()+1; rep=[]
        for _ in range(draws):
            b=estimate(rng.multinomial(k,np.full(k,1/k))[cl],y)
            if b is not None:rep.append(b)
        intervals[label]=dict(valid_draws=len(rep),intervals=np.quantile(rep,[.025,.975],axis=0).T.tolist() if len(rep)==draws else None)
    by_r=np.argsort(r,kind='stable')
    indexes=np.split(by_r,np.flatnonzero(np.diff(r[by_r]))+1)
    null=[]
    for _ in range(shuffles):
        yp=y.copy()
        for group in indexes:yp[group]=rng.permutation(y[group])
        b=estimate(ones,yp)
        null.append(None if b is None else b.tolist())
    return dict(terms=names,point=point.tolist(),intervals=intervals,null=null,
                raters=int(r.max()+1),partners=int(p.max()+1),dates=len(X))


def fixture():
    rows=pd.DataFrame({'pid':[4,4,4,4],'iid':[1,1,2,3],**{k:[9,7,3,5] for k in RATINGS}})
    assert consensus(rows).c_intel.tolist()==[4,4,6.5,5.5]
    rng=np.random.default_rng(19)
    n=300;r=np.repeat(np.arange(12),25);p=np.tile(np.arange(25),12)
    x=rng.normal(size=(n,2));y=(x[:,0]+rng.normal(size=n)>.3).astype(float)
    result=analyze(pd.DataFrame(dict(iid=r,pid=p,dec=y)),x,['a','b'],draws=15,shuffles=12)
    assert result['point'][0]>.1 and len(result['null'])==12
    assert np.linalg.matrix_rank(spline(np.arange(40.)))==4
    dates=pd.DataFrame(dict(iid=r,pid=p,wave=1,order=p,dec=y,
                            intel=1+p%9,amb=1+(p*3)%10,intel3_1=6,amb3_1=5))
    dates.loc[2,'amb']=np.nan
    kept=logistic_cohort(dates)
    assert len(kept)==len(dates)-1 and kept.pid.equals(dates.loc[kept.index,'pid'])
    return dict(leave_whole_rater_out=True,whole_partner_draws=True,within_rater_shuffles=True)


def logistic_cohort(frame):
    kept,_=original.cohort(frame)
    return kept.join(frame[['pid']],validate='one_to_one')


def run(unit,d,mode):
    card=UNITS[unit]
    _,path,rec=source()
    import io
    need=['iid','pid','dec',*RATINGS]
    if card=='GAT4':need.extend(['intel3_1','amb3_1','wave','order'])
    with ZipFile(path) as z:
        data=z.read(rec['csv_member'])
        if hashlib.sha256(data).hexdigest()!=rec['csv_sha256']:raise ValueError('Changed source member')
        header=pd.read_csv(io.BytesIO(data),nrows=0,encoding='latin1').columns
        if 'pid' not in header:
            freeze(d/(mode+'_SUMMARY.json'),{'status':'No partner key; consensus is void.'})
            return
        if card=='GAT3' and 'like' in header:need.append('like')
        f=pd.read_csv(io.BytesIO(data),encoding='latin1',usecols=need)
    f=f.apply(pd.to_numeric,errors='raise').dropna(subset=['iid','pid']).reset_index(drop=True)
    f=consensus(f)
    outputs={}
    if card=='GAT3':
        base=['c_'+k for k in RATINGS]
        outputs['B']=analyze(f,f[base].to_numpy(),list(RATINGS))
        if 'like' in f:
            outputs['L']=analyze(f,np.column_stack((f[base],f.like.where(f.like.between(1,10)))),[*RATINGS,'liking'])
    else:
        for a in ('amb','intel'):
            for source_name in ('consensus','own'):
                rating=f['c_'+a] if source_name=='consensus' else f[a]
                v=f.loc[rating.between(1,10)&f[a+'3_1'].between(1,10)&f.dec.isin([0,1])]
                x=rating.loc[v.index].to_numpy()
                label=source_name+'_'+a
                try:basis=spline(x)
                except (IndexError,ValueError):
                    outputs[label]={'status':'Registered spline knots unavailable.'}
                    continue
                edge=np.maximum(0,x-v[a+'3_1'].to_numpy())
                outputs[label]=analyze(v,np.column_stack((basis,edge)),['linear','spline1','spline2','spline3','edge'])
        v=logistic_cohort(f)
        if len(v):
            _,_,matrices=original.designs(v)
            for label,mat in zip(original.READINGS,matrices):
                try:basis=spline(mat[:,1])
                except ValueError:
                    outputs['logit_'+label]={'status':'Registered spline knots unavailable.'}
                    continue
                # After intercept and the first two spline columns, edge occupies
                # the historical coefficient slot (index 3) used by the GAT2 solver.
                cols=np.column_stack((basis[:,:2],mat[:,3],basis[:,2:]))
                outputs['logit_'+label]=analyze(v,cols,['edge'],logistic=True)
    freeze(d/(mode+'_SUMMARY.json'),outputs)


def check(unit,d):
    paths=[d/(m+'_SUMMARY.json') for m in ('execute','verify')]
    if read(paths[0])!=read(paths[1]):raise ValueError('Independent source replay differs')
    return {p.name:filehash(p) for p in paths}
