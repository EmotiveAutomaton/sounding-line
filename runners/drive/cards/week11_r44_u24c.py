"""Descriptions of isolated and accompanying ratings within a diary.

DESIGN CHECK (2026-12-15)
Lessons read: LESSONS L73 and L132 on exhaustive coding and direction.
Gates, null/alternative/direction: under the null no feature separation
is expected. Under the alternative the profiles could differ. Failure
direction: counting a missing companion rating as low inflates isolation.
Verdict bands per arm, exhaustive: a complete five-rating report contributes
to the isolated or accompanied group for each raised feeling. Otherwise it
does not contribute. No comparison has an inferential verdict.
"""
from pathlib import Path
import numpy as np
import pandas as pd
from runners.stage14.common import filehash
from . import week11_topup_diary as s
from .week11_r44_common import check,summary,design_for

FEELINGS=['int_'+f for f in ('angry','anxious','sad','ashamed','envious')]


def design(unit):
    k={'U24c-0057':'0057','U24c-0056':'0056'}[unit]
    inputs=s.pins('T21-bind')
    inputs[Path(s.__file__)]=filehash(Path(s.__file__))
    return design_for('OpenESM interaction reports '+k,['U11-bind'+('-0056' if k=='0056' else '')],
                      inputs,cap=1200,peak=2.5)


def describe(f,features):
    f=f.loc[f.interaction.eq(1)].dropna(subset=FEELINGS)
    if not f[FEELINGS+features].stack().dropna().isin(range(1,7)).all():
        raise ValueError('Unexpected answer code')
    raised=f[FEELINGS].gt(1)
    n=raised.sum(axis=1)
    kinds=sorted(f[s.PARTNERS].stack().dropna().unique())
    out={}
    for key in FEELINGS:
        out[key]={}
        for label,mask in [('alone',n.eq(1)),('accompanied',n.gt(1))]:
            z=f[mask & raised[key]]
            named=z[s.PARTNERS].dropna(how='all')
            shares={str(int(k)):named.eq(k).any(axis=1).mean() for k in kinds}
            out[key][label]=dict(people=z.id.nunique(),reports=len(z),reports_with_partner=len(named),
                feature_counts=z[features].count().to_dict(),means=z[features].mean().to_dict(),
                partner_shares=shares)
    return out


def fixture():
    f=pd.DataFrame(dict(id=[1,2,1,3],interaction=[1,1,1,1],comfort=[2,5,3,1]))
    f[FEELINGS]=[[3,1,1,1,1],[2,4,1,1,1],[3,1,1,1,np.nan],[1]*5]
    for c in s.PARTNERS:
        f[c]=np.nan
    f[s.PARTNERS[0]]=[1,2,2,3]
    f[s.PARTNERS[1]]=[1,3,3,3]
    d=describe(f,['comfort'])
    assert d['int_angry']['alone']['reports']==1 and d['int_angry']['alone']['partner_shares']['1']==1
    assert d['int_anxious']['accompanied']['means']['comfort']==5
    assert d['int_sad']['alone']['people']==0
    return dict(isolation=True,incomplete_excluded=True,partner_once=True)


def run(unit,directory,mode):
    k=unit[-4:]
    features=s.fields(k,s.FEATURES)
    f=s.previous.get(k,['id','interaction',*FEELINGS,*features,*s.PARTNERS])
    summary(directory,unit,decision='descriptive',cells=describe(f,features),
            unavailable=sorted(set(s.FEATURES)-set(features)),
            limit='The ratings share a reporting occasion. Multiple partner kinds may occur in one report. Feature means use available answers. No causal reading is assigned.')
