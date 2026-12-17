"""AQ10. Entering days on the full answered clock.

DESIGN CHECK (2026-12-16)
Lessons read: LESSONS §§2–5, L73 and L132, CONTROLS §1.
Gates, null/alternative/direction: Under the null and alternative, next must vary
within a day. Failure direction: skipping a no-interaction prompt can inflate
company and erase the very transition a regulation would change.
Verdict bands per arm, exhaustive: open on >=1000 varying days from >=300 people,
otherwise close by support. The count itself has no reading.
"""
import numpy as np
import pandas as pd
from . import week11_ij as ij, week11_ih_diary as di
from .week11_r44_common import check

L,S='int_lonely','int_ashamed'

def design(unit):
    if ij.key(unit)!='AQ10-count':raise ValueError(unit)
    return ij.design_for(unit,'Diary 0057, same-day triples on the answered clock',
                         di.pins(False),['U10-clock','AQ10-bind'],[di],cap=480,peak=2)

def pool(slots):
    v=slots.astype(int).copy()
    while v.nunique()>1:
        counts=v.value_counts(normalize=True).sort_index()
        rare=counts.index[counts.lt(.05)]
        if rare.empty:break
        i=counts.index.get_loc(rare[0])
        v=v.replace(rare[0],counts.index[i+1 if i+1<len(counts) else i-1])
    return v

def frame(f,feelings,all_forms=False):
    valid=di.clock.pairs(f)
    company=f.interaction.eq(1)
    x=f.copy()
    x['partner']=x[di.KINDS].bfill(axis=1).iloc[:,0]
    x['next_partner']=x.partner.shift(-1)
    x['before']=company.shift(fill_value=False).astype(int)
    x['next']=company.shift(-1,fill_value=False).astype(int)
    x['near']=x.answered.diff().abs().le(10800)&x.answered.diff(-1).abs().le(10800)
    x['slot']=(x.created%86400//7200).astype(int)
    x['company']=company.astype(int)
    x['dayid']=x.groupby(['id','day'],sort=False).ngroup()
    ok=valid & valid.shift(-1,fill_value=False)
    if all_forms:
        for k in feelings:x[k]=x[k].where(company,x[k.replace('int_','occup_')])
    else:
        ok &= company
    out=x[ok].dropna(subset=feelings).copy()
    out['band']=pool(out.slot)
    return out

def source(k,cols):
    f=di.sequence(k,list(dict.fromkeys(di.KINDS+['type_interaction']+cols)))
    f['created']=f.created_esm.map(di.clock.clock.seconds)
    if not f.interaction.isin([1,2]).all():raise ValueError('Unknown interaction branch')
    return f

def counts(x):
    group=x.groupby('dayid')
    varies=group['next'].nunique().eq(2)
    return dict(rows=len(x),people=x.id.nunique(),days=group.ngroups,
                two_rows=group.size().ge(2).sum(),entering_days=varies.sum(),
                entering_people=group.id.first()[varies].nunique())

def fixture():
    f=pd.DataFrame(dict(id=[1]*6+[2]*3,day=[1]*5+[2]+[1]*3,interaction=[2,1,1,2,1,1,1,1,1],
                        answered=np.arange(9),created=np.arange(9)))
    for k in di.KINDS+[L,S]:f[k]=1.
    x=frame(f,[L,S])
    assert list(x['next'])==[1,0,1] and counts(x)['entering_days']==1
    assert list(pool(pd.Series([1]+[2]*98+[3])))==[2]*100
    return dict(no_bridge=True,day_change=True,rare_bands=True)

def run(unit,d,mode):
    f=source('0057',[L,S])
    x=frame(f,[L,S])
    cnt=counts(x)
    levels={k:di.marginal(x,k,range(1,7) if k in [L,S] else None)
            for k in ['band','type_interaction','partner',L,S]}
    out=dict(**cnt,levels=levels,company_share=f.interaction.eq(1).mean(),prompts=len(f),
             source_people=f.id.nunique(),source_days=f.groupby(['id','day']).ngroups,
             opens=cnt['entering_days']>=1000 and cnt['entering_people']>=300)
    ij.finish(d,unit,out,'binding filed')
