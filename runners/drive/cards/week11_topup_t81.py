"""Link shrinkage-estimated personal shares to source-keyed baseline traits.

DESIGN CHECK (2026-12-12). Lessons read: LESSONS sections 2, 3 and 5.
Gates, null/alternative/direction: under the null the rank link stays inside
the dealt-trait band. Under the alternative it lies outside in the registered
direction. Failure direction: correcting a noisy share with low repeat can
inflate the absolute correlation above the source value. A wrongly aligned
trait lowers the correlation toward zero and biases an audit toward a false miss. Verdict bands per arm, exhaustive: flag a missing
link only at demonstrated power, otherwise could not say; report other links
and disattenuated estimates as descriptions. Never divide by nonpositive repeat.
"""
import csv
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.stats import spearmanr
from runners.stage14.common import read
from . import week11_topup_diary as diary, week11_topup_worlds as worlds
from . import week10_trd1 as traits
from .week11_topup_gear import ROOT

GROUPS={'status':['status_respected','status_criticised'],'belonging':['comfort','status_ignored']}


def design(u):
    if u not in ('T81-cal-0057','T81-0057','T81-feelings-0057-order1'):raise ValueError(u)
    parent=read(ROOT/'T21-0057/execute_SUMMARY.json')['panels']['all-features']
    if parent['readings']['a']['verdict']!='met':raise ValueError('0057 gate is closed')
    p=diary.pins('T23-facets-bind')
    parents=['T21-0057','T21-bind-repair1','T23-facets-bind']
    if u!='T81-cal-0057':parents.append('T81-cal-0057')
    if 'feelings' in u:parents.append('T21-feelings-0057')
    return dict(source=diary.SOURCE,operations=['execute'],peak=2.5 if '-cal-' in u else 1.3,
                cap=65000 if '-cal-' in u else 5000,inputs=[*p,Path(diary.__file__),*worlds.provenance('weights')],
                expected=p,requires=parents)


def fixture():
    a=pd.Series([1.,4.],index=['a','b'])
    assert a.reindex(['b','a']).tolist()==[4.,1.]
    sample={'outcomes':{'a':{'w':[1.]},'b':{'w':[9.]}}}
    assert list(fitted_order(sample,['b','a'],[[9.],[1.]]))==['b','a']
    try:fitted_order(sample,['a','b'],[[9.],[1.]])
    except ValueError:pass
    else:raise ValueError('An exchanged outcome axis survived the fixture')
    return {'keyed_reordering':True,'standardizes_within_analytic_roster':True,'outcome_axis_checked':True}


def fitted_order(result,names,stored):
    if len(names)!=len(set(names)) or set(names)!=set(result['outcomes']) or len(stored)!=len(names):
        raise ValueError('Outcome roster differs from fitted array dimensions')
    for name,weights in zip(names,stored):
        if not np.array_equal(weights,result['outcomes'][name]['w']):
            raise ValueError('Private feature weights differ from their named aggregate')
    return {name:result['outcomes'][name] for name in names}


def baseline():
    f=pd.read_csv(diary.static('0057'),sep='\t',usecols=['id',*traits.BASELINE],dtype={'id':str})
    return traits.traits(f.set_index('id'))


def links(op,r,out,t):
    shares=op.shares(r,out,GROUPS);pe=r['people'];k=list(r['outcomes']).index(out)
    z=t[['Extraversion','Agreeableness']].dropna()
    z=(z-z.mean())/z.std(ddof=0);z=z.reindex(t.index)
    dial=pe['dial'][k].mean(axis=0)
    values={'status vs extraversion minus agreeableness':(shares['mean'][0],z.Extraversion-z.Agreeableness,shares['repeat'][0]),
            'belonging vs extraversion plus agreeableness':(shares['mean'][1],z.Extraversion+z.Agreeableness,shares['repeat'][1]),
            'status vs neuroticism':(shares['mean'][0],t.Neuroticism,shares['repeat'][0]),
            'belonging vs neuroticism':(shares['mean'][1],t.Neuroticism,shares['repeat'][1]),
            'dial vs neuroticism':(dial,t.Neuroticism,float(spearmanr(*pe['dial'][k]).statistic))}
    result={}
    for name,(x,y,repeat) in values.items():
        v=op.link(x,y,n_deal=200,B=2000,seed=0)
        v['repeat']=float(repeat)
        v['corrected']=v['est']/np.sqrt(repeat) if repeat>0 and v['n']>=20 else None
        result[name]=v
    return result


def run(u,d,mode):
    b=read(ROOT/'T21-bind-repair1/execute_SUMMARY.json')['cells']['0057'];t=baseline()
    if '-cal-' in u:
        f=diary.interactions('0057',['int_pleasure',*b['features']]).dropna(subset=['int_pleasure',*b['features']])
        ids=t[['Extraversion','Agreeableness']].dropna().index
        f=f[f.id.astype(str).isin(ids)]
        n=f.groupby('id').size();days=f.groupby('id').day.nunique()
        p=d/'trait-counts.txt';np.savetxt(p,n.to_numpy(),fmt='%d')
        w=worlds.run_world('weights',d,dict(PF_COUNTS=p,PF_SHAPES=f"{len(n)}:{round(n.mean())}:{round(days.median())}",
              PF_TOP=max(b['slider_zero'],b['slider_hundred']),PF_NEG_FLOOR=b['negative_floor']))
        worlds.summary(d,u,**w,trait_roster=len(n),count_basis='Complete Extraversion and Agreeableness on the same roster for both axes.');return
    multi='feelings' in u;parent='T21-feelings-0057' if multi else 'T21-0057'
    raw=read(ROOT/parent/'execute_SUMMARY.json');r=raw['joint'] if multi else raw['panels']['all-features']
    private=read(ROOT/parent/'local-weights.json')
    names=['int_pleasure',*raw['eligible']] if multi else ['int_pleasure']
    r['outcomes']=fitted_order(r,names,private['w'])
    r['people']={k:np.asarray(v) for k,v in private.items()}
    roster=t.reindex([str(x) for x in private['id']]);op=worlds.operator('weights')
    with (ROOT/'T81-cal-0057/pf_weights.txt').open(encoding='utf8') as f:
        cells=list(csv.DictReader((l for l in f if not l.startswith('#')),delimiter='\t'))
    rows={}
    for out in list(r['outcomes']):
        if multi and out=='int_pleasure':continue
        v=links(op,r,out,roster);observed=r['outcomes'][out]['repeat_split']['est']
        valid=[c for c in cells if c.get('link_seen_0.3') and c.get('split_med')]
        near=min(valid,key=lambda a:abs(float(a['split_med'])-observed))
        a,b1=list(v.values())[:2]; either=a['seen'] or b1['seen']
        reading='axis outside dealt band' if either else 'missed' if float(near['link_seen_0.3'])>=.8 else 'could not say'
        rows[out]=dict(links=v,reading=reading,calibration_cell=near['cell'],power_at_point_three=float(near['link_seen_0.3']),
                       point_three_worlds=20,neuroticism_inside_both=not any(t1['seen'] for t1 in list(v.values())[2:4]))
    worlds.summary(d,u,panels=rows,limit='Shares are fitted on reported interaction features. The reliability adjustment is descriptive and unstable when repeat is small.')


check=worlds.check
