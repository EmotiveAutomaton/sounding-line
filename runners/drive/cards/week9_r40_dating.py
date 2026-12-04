"""Registered within-rater and follow-up comparisons on the keyed release.

DESIGN CHECK (2026-12-03). Lessons read: LESSONS §§3–5.
Gates, null/alternative/direction: under the null the jointly resampled
difference includes zero. Under the alternative the registered difference
is positive. A negative interval is an opposite result. Bands are exhaustive:
a rank-deficient fit or unsupported follow-up remains undecided.
"""
from pathlib import Path
from zipfile import ZipFile
import numpy as np
import pandas as pd
from . import week8_gat3 as source, week9_r40 as common, week9_local as local

FIELDS={'SPD1':['iid','pid','dec','match','attr','shar','date_3'],
        'SPD2':['iid','pid','dec','intel','income','career_c']}


def design(card,unit):
    if unit!=card+'-keyed':raise ValueError('Unregistered dating fit')
    schema,path,_=source.source()
    return common.design('Columbia original keyed release', [schema,path,Path(source.__file__),Path(__file__)],
                         {path:source.PIN},10000,1.,requires=['SPD0-binding'],single=False)


def fit(frame, columns, within=True, draws=2000):
    df=frame[['iid','y',*columns]].dropna()
    if within:df=df.loc[df.groupby('iid').iid.transform('size')>=2]
    groups,who=pd.factorize(df.iid,sort=True)
    if len(who)<max(3,len(columns)+2):return dict(people=len(who),status='below support')
    data=df[[*columns,'y']].to_numpy(dtype=float,copy=True)
    if within:
        data-=df.groupby('iid')[[*columns,'y']].transform('mean').to_numpy(float)
    else:
        data=np.column_stack([np.ones(len(data)),data])
    grams=np.stack([v.T@v for v in np.split(data[np.argsort(groups,kind='stable')],np.cumsum(np.bincount(groups))[:-1])])
    def solve(g):
        A=g[:-1,:-1]
        if np.linalg.matrix_rank(A)!=len(A):return None
        solution=np.linalg.solve(A,g[:-1,-1])
        return solution if within else solution[1:]
    point=solve(grams.sum(axis=0))
    if point is None:return dict(people=len(who),status='rank deficient')
    rng=np.random.default_rng(40)
    res=[]
    for _ in range(draws):
        w=np.bincount(rng.integers(len(who),size=len(who)),minlength=len(who))
        estimate=solve(np.einsum('n,nij->ij',w,grams))
        if estimate is not None:res.append(estimate)
    out=dict(people=len(who),occasions=len(df),valid_draws=len(res),requested_draws=draws)
    # Sparse career categories can disappear on a draw. Preserve that support
    # failure instead of reporting intervals conditional on a successful solve.
    if len(res)!=draws:return out|dict(status='incomplete bootstrap',point=point.tolist())
    def interval(v,a):
        lo,hi=np.quantile(a,[.025,.975]);return dict(estimate=float(v),lo=float(lo),hi=float(hi))
    a=np.asarray(res)
    out['terms']={k:interval(v,a[:,i]) for i,(k,v) in enumerate(zip(columns,point))}
    if len(columns)>=2:
        out['first_minus_second']=interval(point[0]-point[1],a[:,0]-a[:,1])
    return out


def standard(frame,names):
    groups=frame.groupby('iid')[names]
    return (frame[names]-groups.transform('mean'))/groups.transform('std').replace(0,np.nan)


def read_fields(card):
    _,path,rec=source.source()
    with ZipFile(path) as z, z.open(rec['csv_member']) as f:
        frame=pd.read_csv(f,usecols=FIELDS[card],encoding='latin1',dtype='string')
    if 'income' in frame:frame['income']=frame.income.str.replace(',','',regex=False)
    return frame.apply(pd.to_numeric,errors='coerce')


def later_contact(frame):
    matches=frame.loc[frame.match.eq(1)].copy()
    totals=matches.groupby('iid').size().rename('matches')
    distinct=frame.groupby('iid').date_3.nunique()
    follow=frame.groupby('iid').date_3.first().loc[distinct==1]
    both=matches.dropna(subset=['attr','shar']).groupby('iid')[['attr','shar']].agg(['mean','size'])
    f=pd.DataFrame({'attr':both['attr','mean'],'shar':both['shar','mean'],'rated':both['attr','size']}).join(totals)
    f['y']=follow.reindex(f.index).map({1:1.,2:0.})
    return f.loc[f.rated.eq(f.matches)].reset_index()


def choice_panel(card,f):
    f=f.loc[f.iid.notna()].copy()
    if card=='SPD1':
        for key in ('shar','attr'):f[key]=f[key].where(f[key].between(1,10))
        panel=f.loc[f.dec.isin([0,1])].dropna(subset=['attr','shar']).copy()
        panel[['attr','shar']]=standard(panel,['attr','shar'])
        panel['y']=panel.dec
        return panel,['attr','shar']
    f['intel']=f.intel.where(f.intel.between(1,10))
    # The consensus helper gives each other rater one vote. Only intelligence is required.
    proxy=f.loc[f.pid.notna(),['iid','pid','intel']].copy()
    proxy['attr']=proxy['amb']=np.nan
    f['consensus']=source.consensus(proxy).c_intel
    original=f.groupby('iid')[['income','career_c']]
    lookup=original.first().where(original.nunique()==1)
    f['income']=f.pid.map(lookup.income)
    f['career']=f.pid.map(lookup.career_c)
    f['log_income']=np.log(f.income.where(f.income>0))
    panel=f.loc[f.dec.isin([0,1])&f.career.between(1,17)].dropna(subset=['consensus','log_income']).copy()
    panel[['log_income','consensus']]=standard(panel,['log_income','consensus'])
    panel['y']=panel.dec
    codes=pd.get_dummies(panel.career.astype(int),prefix='career',drop_first=True,dtype=float)
    return panel.join(codes),['log_income','consensus',*codes.columns]


def analyze(card,f):
    panel,terms=choice_panel(card,f)
    result=fit(panel,terms)
    if card=='SPD1':
        f=f.loc[f.iid.notna()].copy()
        for key in ('shar','attr'):
            f[key]=f[key].where(f[key].between(1,10))
        follow=later_contact(f)
        return dict(night=result,later=fit(follow,['shar','attr','matches'],within=False),
                    followup_people=int(follow.y.notna().sum()),people_with_matches=int(f.loc[f.match.eq(1),'iid'].nunique()))
    return dict(model=result,career_as_categorical_block=True)


def fixture():
    rng=np.random.default_rng(40)
    x=rng.normal(size=(100,2));i=np.repeat(np.arange(20),5)
    f=pd.DataFrame(dict(iid=i,a=x[:,0],b=x[:,1],y=2*x[:,0]-.5*x[:,1]+i))
    z=fit(f,['a','b'],draws=20)
    assert np.isclose(z['first_minus_second']['estimate'],2.5)
    toy=pd.DataFrame(dict(iid=[1,1,2],match=[1,1,1],attr=[2,6,4],shar=[4,6,9],date_3=[1,1,2]))
    f=later_contact(toy)
    assert f.matches.tolist()==[2,1] and f.y.tolist()==[1.,0.] and f.shar.tolist()==[5.,9.]
    return dict(whole_rater_contrast=True,followup_counts_people_once=True,within_rater_intercept_removed=True)


def run(card,unit,directory,mode):
    f=read_fields(card)
    local.summary(directory,mode,dict(rows=len(f),raters=int(f.iid.nunique()),partners=int(f.pid.nunique())),
                  fixture(),analyze(card,f))

