"""Measure held-out gains from pleasure after the reported interaction features.

DESIGN CHECK (2026-12-12). Lessons read: LESSONS sections 2, 3 and 5.
Gates, null/alternative/direction: under the null, shuffling pleasure within
a person produces gains like the real gain. Under the alternative, a gain
from the observed pleasure rating can exceed the shuffled gains.
Failure direction: reading the models in reverse order makes a true improvement
look like higher prediction error. A positive planted gain checks the sign.
Verdict bands per arm, exhaustive: descriptive interval or unestimable panel.
"""
from pathlib import Path

import numpy as np

from runners.stage14.common import read
from . import week11_topup_diary as diary, week11_topup_worlds as worlds
from .week11_topup_gear import ROOT

BIND='T91-bind-repair1'
FEATURE_BIND='T21-bind-repair1'


def columns(source):
    f=read(ROOT/FEATURE_BIND/'execute_SUMMARY.json')['cells'][source]['features']
    bound=read(ROOT/BIND/'execute_SUMMARY.json')['cells'][source]['floors']
    return f,[name for name in diary.FEELINGS if name in bound]


def compare(op,y,small,large,person,half,names,draws):
    fit=op.run(y,[small,large],person,half,names=names,B=draws,seed=0)
    cell=dict(people=fit['n_people'],observations=fit['n_obs_used'])
    if fit['void']:return dict(**cell,void=True)
    raw=fit['diff']['|'.join(names)]
    return dict(**cell,est=-raw['diff'],lo=-raw['hi'],hi=-raw['lo'])


def deal(x,people,rng):
    order=np.argsort(people,kind='stable')
    shuffled=np.empty_like(x)
    shuffled[order]=x[np.lexsort((rng.random(len(x)),people))]
    return shuffled


def fixture():
    p=np.repeat(np.arange(24),8);half=np.tile(np.arange(8)%2,24)
    x=np.random.default_rng(41).normal(size=(len(p),2))
    r=compare(worlds.operator('model_compare'),x[:,1],x[:,:1],x,p,half,['features','features_pleasure'],80)
    if r.get('void') or r['lo']<=0:raise ValueError('Planted gain has wrong orientation')
    order=np.random.default_rng(91).permutation(len(p));idx=p[order]
    if not np.array_equal(deal(idx,idx,np.random.default_rng(2)),idx):raise ValueError('Deal crossed people')
    return dict(positive_heldout_gain=True,shuffles_preserve_each_person=True)


def design(unit):
    if unit not in ('T22-0057','T22-0056'):raise ValueError(unit)
    pins=diary.pins('T91-bind')
    operator=worlds.verified_operator('model_compare')/'ops/op_model_compare.py'
    return dict(source=diary.SOURCE,operations=['execute'],peak=1.7,cap=12000,
                inputs=[*pins,Path(diary.__file__),Path(worlds.__file__),operator],expected=pins,requires=[FEATURE_BIND,BIND])


def run(unit,directory,mode):
    source=unit[-4:]
    features,feelings=columns(source)
    frame=diary.interactions(source,[*features,*feelings,'int_pleasure'])
    op=worlds.operator('model_compare');panels={}
    for j,name in enumerate(feelings):
        f=frame.dropna(subset=[*features,'int_pleasure',name])
        y=f[name].to_numpy();x=f[features].to_numpy();p=f.id.to_numpy()
        half=f.day.to_numpy(int)%2;slider=f.int_pleasure.to_numpy()
        names=['features','features_pleasure']
        panel=compare(op,y,x,np.column_stack((x,slider)),p,half,names,2000)
        if not panel.get('void'):
            rng=np.random.default_rng([43,j])
            controls=[compare(op,y,x,np.column_stack((x,deal(slider,p,rng))),p,half,names,200) for _ in range(20)]
            if any(c.get('void') or c['people']!=panel['people'] for c in controls):raise ValueError('Shuffled roster changed')
            panel.update(shuffles=20,reach_real=sum(c['est']>=panel['est'] for c in controls))
        panels[name]=panel
    worlds.summary(directory,unit,panels=panels,features=features,
        limit='Pleasure and feelings were reported at one prompt. Unmeasured features can account for a gain in either account.')


check=worlds.check
