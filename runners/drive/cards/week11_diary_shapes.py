"""Source shapes for the optional edits to the three opening Week 11 diary simulations.

Only aggregate histograms leave these helpers. They never read a demographic column or estimate an empirical relationship. A histogram of answers retains the observed support of a composite, including half-points. The fixture checks that missing occasions contribute no zero and that the paired count respects gaps.
"""
import numpy as np
import pandas as pd
from . import week11_bindings as bind,week11_trc_tables as tables,week11_ang1 as anger,week7_answered_v1 as clocks
from runners.stage14.common import read
from . import week11_bundle as bundle

def hist(values):
    a=pd.Series(values).dropna()
    if a.empty:return dict(values=[],counts=[],cumulative_below_max=[])
    counts=a.value_counts().sort_index();x=counts.index.to_numpy(float)
    if not np.all(np.isfinite(x)):raise ValueError('Nonfinite response')
    n=counts.to_numpy(dtype=int)
    return dict(values=x.tolist(),counts=n.tolist(),cumulative_below_max=(n.cumsum()[:-1]/n.sum()).tolist())

def summarize_marks(frame,marks):
    use=frame.day.notna()
    out={};m=marks.loc[use]
    for name in m:
        v=m[name].dropna();ids=frame.loc[v.index,'id'];days=frame.loc[v.index,'day']
        pp=v.groupby(ids).size()
        out[name]=dict(answers=hist(v),people=int(len(pp)),prompt_counts_per_person=hist(pp),days_per_person=hist(days.groupby(ids).nunique()),four_or_more=int(pp.ge(4).sum()))
    return out

def cells():
    f=bind.get('0057',bind.trc_fields()).dropna(subset=['day'])
    # Only source administration and linked eligibility are relevant to a simulation.
    p,_,_=tables.base.sources()
    b=pd.read_csv(p,usecols=['id_for_merging',*tables.base.BASELINE],dtype={'id_for_merging':str}).set_index('id_for_merging')
    if not b.index.is_unique:raise ValueError('Duplicate baseline key')
    t=tables.base.traits(b);m=bind.marks(f);out={}
    for trait in sorted({q[0] for q in tables.PAIRS}):
        ok=f.id.isin(t[trait].dropna().index)
        names=list(dict.fromkeys(q for tr,ch,need in tables.PAIRS if tr==trait for q in (ch,need)))
        out[trait]=summarize_marks(f.loc[ok],m.loc[ok,names])
    respect=f.loc[f.interaction.eq(1),['status_admired','status_respected','status_criticised','status_ignored']].dropna()
    return dict(people=int(f.id.nunique()),marks=out,respect_component_answers={c:hist(respect[c]) for c in respect},items_per_mark={n:4 if n=='Respect' else 1 for n in tables.MARKS})

def closes():
    names=['int_angry','int_sad','status_admired','status_respected','status_criticised','comfort','int_excluded']
    f=bind.get('0057',[*clocks.CLOCKS,'interaction',*names]);order,audit=clocks.chronology(f[list(clocks.CLOCKS)],include_validity=True)
    f=f.loc[order.index[order.valid_clock]].copy()
    f['beep']=f.groupby(['id','day'],sort=False).cumcount()+1
    opportunities=f.groupby('id').size()
    prior=read(bundle.gear.ROOT/'RGE1-bind-answered-h1/execute_SUMMARY.json')['diaries']['0057']
    mark=f.loc[f.interaction.eq(1)].copy()
    mark['respect']=(mark.status_respected+mark.status_admired)/2
    mark['connection']=mark['comfort'] if prior['connection']=='comfort' else 7-mark['int_excluded']
    cols=['int_angry','int_sad','respect','connection']
    ordered,pairs,episodes=bind.pairs(mark,cols,mark.int_angry.gt(1)&mark.status_criticised.gt(1))
    if (int(pairs.sum()),int(episodes.sum()))!=(prior['pairs'],prior['episode_pairs']):raise ValueError('Measured pair support differs from filed binding')
    complete=ordered.dropna(subset=cols)
    return dict(people=int(f.id.nunique()),days=int(f.day.max()-f.day.min()+1),prompts=int(f.groupby(['id','day']).size().max()),valid_prompt_rows=len(f),valid_interaction_rows=len(complete),complete_interactions_per_answered_prompt=len(complete)/len(f),days_per_person=hist(f.groupby('id').day.nunique()),answered_prompts_per_person=hist(opportunities),answered_prompts_per_day=hist(f.groupby(['id','day']).size()),complete_pairs=int(pairs.sum()),episode_pairs=int(episodes.sum()),answers={k:hist(complete[k]) for k in cols+['status_criticised']},respect_input_answers={k:hist(complete[k]) for k in ('status_respected','status_admired')})

def split(diary):
    if diary not in ('0057','0056'):raise ValueError(diary)
    cfg=read(bundle.gear.ROOT/'ANG1-bind/execute_SUMMARY.json')['diaries'][diary]
    f=bind.get(diary,['id','day','interaction','type_interaction','int_angry'])
    xyz,labels,scope=anger.rated(f,cfg)
    _,pid,_,_=xyz
    n=np.bincount(pid)
    return dict(**scope,settings=labels,observations_per_person=hist(n),mean_interactions=float(n.mean()),cumulative_answer_cuts=hist(xyz[0])['cumulative_below_max'])

def fixture():
    x=hist(pd.Series([1,2,2.5,np.nan,2.5]));assert x==dict(values=[1.,2.,2.5],counts=[1,1,2],cumulative_below_max=[.25,.5])
    f=pd.DataFrame(dict(id=['A','A','B','B'],day=[1,2,1,np.nan])); y=pd.DataFrame(dict(A=[2.,np.nan,1.,3.]))
    out=summarize_marks(f,y)['A'];assert out['people']==2 and out['answers']['counts']==[1,1] and out['four_or_more']==0
    return dict(half_point_cut_preserved=True,missing_answer_and_day_excluded=True)
