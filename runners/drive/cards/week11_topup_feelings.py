"""List eligible feeling ratings, calibrate their piles, then fit them together."""
from pathlib import Path
import numpy as np
from runners.stage14.common import read,filehash,freeze
from . import week11_topup_diary as diary, week11_topup_worlds as worlds
from .week11_topup_gear import ROOT


def parts(u):
    fields=u.split('-')
    k=next((x for x in fields if x in ('0056','0057')),None)
    if k is None:raise ValueError(u)
    feeling='_'.join(fields[3:]) if fields[1]=='cal' else None
    return k,feeling


def selected(k):
    return read(ROOT/('T21-feelings-list-'+k)/'execute_SUMMARY.json')['eligible']


def design(u):
    k,feeling=parts(u)
    parents=['T21-bind-repair1','T91-bind-repair1']
    if u.startswith('T21-feelings-list-'):
        cap,peak=1000,.6
    elif feeling:
        if feeling not in selected(k):raise ValueError('Feeling fails the listed floor')
        parents.append('T21-feelings-list-'+k);cap,peak=65000,2.5
    elif u=='T21-feelings-'+k:
        parents+=['T21-cal-'+k,'T21-feelings-list-'+k]+['T21-cal-'+k+'-'+f.replace('_','-') for f in selected(k)]
        cap,peak=65000,2.6
    else:raise ValueError(u)
    pins=diary.pins('T21-bind')
    return dict(source=diary.SOURCE,operations=['execute'],peak=peak,cap=cap,
                inputs=[Path(__file__),*pins,Path(diary.__file__),*worlds.provenance('weights')],expected=pins,requires=parents)


def run(u,d):
    from .week11_topup_t21 import halves
    k,feeling=parts(u)
    bound=read(ROOT/'T21-bind-repair1/execute_SUMMARY.json')['cells'][k]
    floors=read(ROOT/'T91-bind-repair1/execute_SUMMARY.json')['cells'][k]['floors']
    if u.startswith('T21-feelings-list-'):
        eligible=[name for name in diary.FEELINGS if name in floors and floors[name]['at_one']<.5]
        worlds.summary(d,u,diary=k,floors=floors,eligible=eligible,excluded=[f for f in floors if f not in eligible])
        return
    eligible=selected(k)
    if feeling:
        if feeling not in eligible:raise ValueError('Not in frozen listing')
        n=np.loadtxt(ROOT/'T21-bind-repair1'/bound['count_file'],dtype=int,ndmin=1)
        if len(n)!=bound['people'] or n.sum()!=bound['complete_interactions']:raise ValueError('Count roster changed')
        settings=dict(PF_COUNTS=ROOT/'T21-bind-repair1'/bound['count_file'],
                      PF_SHAPES=f"{len(n)}:{round(n.mean())}:{round(bound['days_quartiles'][1])}",
                      PF_TOP=floors[feeling]['at_one'],PF_NEG_FLOOR=bound['negative_floor'])
        worlds.summary(d,u,feeling=feeling,**worlds.run_world('weights',d,settings));return
    names=bound['features'];outcomes=['int_pleasure',*eligible]
    f=diary.interactions(k,[*outcomes,*names]).dropna(subset=[*outcomes,*names])
    half,half2=halves(f)
    op=worlds.operator('weights')
    r=op.run(f[outcomes],f[names],f.id,half,half2=half2,B=2000,n_shuffle=200,seed=0,
             outcome_names=outcomes,feature_names=names,keep_people=True)
    local={}
    if 'people' in r:
        p=d/'local-weights.json';freeze(p,worlds.json_value(r.pop('people')));local[p.name]=filehash(p)
    readings={};margins={}
    for name in outcomes:
        cal='T21-cal-'+k+('-'+name.replace('_','-') if name!='int_pleasure' else '')
        m=read(ROOT/cal/'execute_SUMMARY.json')['margins'];margins[name]=m
        readings[name]={key:op.verdict(r,kind,m=m[bar],part=part,outcome=name) for key,kind,bar,part in
                        [('a','repeats','m_split','split'),('b','own_beats_common','m_gain','all')]}
    worlds.summary(d,u,joint=r,floors=floors,eligible=eligible,readings=readings,margins=margins,
                   local_files=local,shuffle_reference='SET5S-0057')
