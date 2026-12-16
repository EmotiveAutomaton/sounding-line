"""AQ2 support on the answered clock. Count before fitting.

DESIGN CHECK (LESSONS §§2–5, L73, L132). Under null and alternative,
missing answers can remove a pair but cannot bridge two reports. The
different-kind sample opens at 3,000 complete pairs inclusive. Below it
the fit stays closed. Neither side of the count gate supports a theory.
"""
from pathlib import Path
import numpy as np
import pandas as pd
from runners.stage14.common import filehash
from . import week11_r44_clock as clock
from .week11_r44_common import gear, design_for, check, summary, result

FEATURES=clock.diary.FEATURES
FEELINGS=clock.diary.FEELINGS
PARTNERS=clock.diary.PARTNERS
PRIMARY=['int_angry','int_excluded','int_lonely']
BAD=FEATURES[2:]
FULL=[p+v for p in ('a_','b_') for v in FEATURES]
LIMIT=('Both occasions are self-reported, and answers date reports, not the underlying events. '
       'A double reversal would say that something typed carries from one interaction to the next. '
       'It would not part the theory from an account that tracks five needs, since that account predicts '
       'a typed leftover too. One leg is what one carried number gives. No made world calibrated this description when it ran.')


def authorities():
    return {gear.AUTHORITY.with_name('INTERRUPT_2026-12-16.md'):
            'e11b8b497d58aaae0e492cb6edeb8e975f2e98b525f7fef383d300bf42765fe8',
            gear.AUTHORITY.with_name('THEORY_HANDOFF_2026-12-16_ADDENDUM.md'):
            'bd2aa03ed922348ed78dbaa10a681f0bcfaf25aefb8a13c14939f50b7a577372'}


def sources():
    pins=clock.pins('U12-clock')
    for p in (Path(clock.__file__), Path(__file__)):
        pins[p]=filehash(p)
    return {**pins, **authorities()}


def design(unit):
    if unit!='U28-AQ2-bind':
        raise ValueError(unit)
    return design_for('OpenESM 0057 answered interactions, Wave 1',['U10-clock','U28-mirror'],sources(),cap=480,peak=2.5)


def adjacent(frame):
    x=frame.loc[frame.interaction.eq(1)].reset_index(drop=True)
    cols=[*FEATURES,*FEELINGS]
    values=x[cols].copy()
    values['kind']=x[PARTNERS].bfill(axis=1).iloc[:,0]
    a=pd.concat([x[['id']],values.shift().add_prefix('a_'),values.add_prefix('b_')],axis=1)
    return x,a.loc[clock.pairs(x)].reset_index(drop=True)


def clean(x,side,floors):
    return x[[side+k for k in BAD]].eq([floors[k] for k in BAD]).all(axis=1)


def other(x):
    return x.a_kind.notna() & x.b_kind.notna() & x.a_kind.ne(x.b_kind)


def size(x):
    return dict(pairs=len(x),people=x.id.nunique())


def bind(f):
    inter,adj=adjacent(f)
    a=adj.dropna(subset=FULL)
    dist={}
    for col in FEATURES+PRIMARY:
        v=inter[col].dropna()
        if not len(v) or not v.isin(range(1,7)).all():
            raise ValueError('Unexpected answer range for '+col)
        count=v.value_counts().reindex(range(1,7),fill_value=0)
        dist[col]=dict(floor=int(v.min()),answers=len(v),people=inter.loc[v.index,'id'].nunique(),
                       counts=count.tolist(),shares=(count/len(v)).tolist())
    floors={k:x['floor'] for k,x in dist.items()}
    def partner(x):
        valid=x.dropna(subset=['a_kind','b_kind'])
        return dict(known=size(valid),same=size(valid.loc[~other(valid)]),different=size(valid.loc[other(valid)]))
    support={k:size(a.dropna(subset=['a_'+k,'b_'+k])) for k in FEELINGS}
    return dict(adjacent=size(adj),complete=size(a),feelings=support,levels=dist,
                later_floor=size(a.loc[clean(a,'b_',floors)]),earlier_floor=size(a.loc[clean(a,'a_',floors)]),
                partner_before_filter=partner(adj),partner=partner(a),other_opens=int(other(a).sum())>=3000)


def fixture():
    f=pd.DataFrame(dict(id=[1,1,1,1,2,2,2],day=[1,1,1,2,1,1,1],interaction=1))
    for c in FEATURES+FEELINGS:f[c]=1.
    for k in PARTNERS:f[k]=np.nan
    f[PARTNERS[1]]=[1,1,1,1,2,3,3]
    f.loc[4,PARTNERS[0]]=3
    f.loc[1,'comfort']=np.nan
    f.loc[6,'status_ignored']=3
    f.loc[6,'int_angry']=np.nan
    b=bind(f)
    assert b['adjacent']['pairs']==4 and b['complete']==dict(pairs=2,people=1)
    assert b['feelings']['int_angry']['pairs']==1 and b['partner']['same']['pairs']==2
    assert b['earlier_floor']['pairs']==2 and b['later_floor']['pairs']==1
    assert b['levels']['comfort']['answers']==6 and not b['other_opens']
    return dict(no_bridge=True,day_boundary=True,first_answered=True,reflected_cut=True)


def load_frame():
    if result('U10-clock')['decision']!='answered':
        raise ValueError('Answered clock failed')
    f,_=clock.answered('0057',[*FEATURES,*FEELINGS,*PARTNERS])
    for k in FEATURES+FEELINGS:
        if not f.loc[f.interaction.eq(1),k].dropna().isin(range(1,7)).all():
            raise ValueError('Unregistered level for '+k)
    return f


def run(unit,directory,mode):
    f=load_frame()
    b=bind(f)
    _,adj=adjacent(f)
    old=adj.dropna(subset=['a_comfort','b_comfort','a_int_sad','b_int_sad'])
    parent=result('U28-mirror')['cells']['int_sad']
    if size(old)!=dict(pairs=parent['adjacent_pairs'],people=parent['people']):
        raise ValueError('U28 support changed')
    summary(directory,unit,decision='descriptive',cells=b,limit=LIMIT)
