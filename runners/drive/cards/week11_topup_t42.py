"""Anger frequency, discrimination, and differentiation across actual study days.

DESIGN CHECK (2026-12-12). Lessons read: LESSONS sections 2 and 3.
Gates, null/alternative/direction: under the null, a moved bar alone can
look like improved discrimination. Compare the cross-day difference with the
bar-only envelope. Under the alternative, the planted slope should clear
that envelope in at least 16 of 20 replicates of both noise cells. Failure
direction: a floor may manufacture a negative relation with the bar. Verdict
bands per arm, exhaustive: above, below, inside the band or insufficient
support. An undetectable direction cannot establish a miss. Grain describes.
"""
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.stats import spearmanr
from runners.stage14.common import read
from . import week11_topup_diary as diary, week11_topup_worlds as worlds
from .week11_topup_gear import ROOT

BIND='T42-bind-repair1'


def design(u):
    if u not in ('T42-cal','T42-grain','T42-0057'):raise ValueError(u)
    p=diary.pins('T42-bind')
    return dict(source=diary.SOURCE,operations=['execute'],peak=1.8,cap=38000,
                inputs=[*p,Path(diary.__file__),*worlds.provenance('sort')],expected=p,
                requires=[BIND]+(['T42-cal'] if u=='T42-0057' else []))


def directions(table):
    checks={}
    for direction,side in [('UP','above'),('DOWN','below')]:
        prefix='# link_dp\tread '+side+' at the margins\t'
        line,=[l for l in table.splitlines() if l.startswith(prefix)]
        pairs=line.removeprefix(prefix).split('\t')
        values=dict(zip(pairs[::2],map(float,pairs[1::2])))
        checks[direction]=all(values[direction+'_0.5_'+noise]>=.8 for noise in ('L','N'))
    return checks


def fixture():
    t='# link_dp\tread above at the margins\tUP_0.5_L\t0.8\tUP_0.5_N\t0.75\n# link_dp\tread below at the margins\tDOWN_0.5_L\t1.0\tDOWN_0.5_N\t0.8'
    assert directions(t)=={'UP':False,'DOWN':True}
    return dict(both_noise_cells_required=True)


def grain():
    names=['int_'+k for k in ('angry','sad','ashamed','anxious','resentful')]
    f=diary.interactions('0057',names)
    even=f[f.day.mod(2).eq(0)].dropna(subset=['int_angry'])
    bar=even.int_angry.gt(1).groupby(even.id).mean()
    rows=[]
    for pid,g in f[f.day.mod(2).eq(1)].groupby('id'):
        # All ten correlations must be identifiable, on the same observed occasions.
        g=g[names].dropna()
        if len(g)<3 or pid not in bar.index:continue
        triangle=g.corr().to_numpy()[np.triu_indices(len(names),1)]
        if np.isfinite(triangle).all():rows.append([triangle.mean(),bar[pid]])
    a=np.asarray(rows);rng=np.random.default_rng(0)
    if len(a)<3:return dict(people=len(a),reading='Insufficient support')
    est=float(spearmanr(a[:,0],a[:,1]).statistic)
    draws=[]
    for _ in range(2000):
        sample=a[rng.integers(len(a),size=len(a))]
        draws.append(spearmanr(sample[:,0],sample[:,1]).statistic)
    return dict(people=len(a),estimate=est,interval=np.nanquantile(draws,[.025,.975]),whole_person_draws=2000)


def run(u,d,mode):
    b=read(ROOT/BIND/'execute_SUMMARY.json')['cells']['0057']
    if u=='T42-cal':
        params=dict(PF_P=b['people'],PF_T=b['mean_interactions'],PF_U=b['unpleasant_share'],
                    PF_PROV=b['provocation_among_kept'],PF_FLOOR=b['floor'])
        r=worlds.run_world('sort',d,params)
        r['detectable']=directions((d/r['table']).read_text('utf8'))
        worlds.summary(d,u,**r);return
    if u=='T42-grain':
        worlds.summary(d,u,description=grain(),limit='The two halves use distinct days. Sparse responses limit the number of identifiable correlations.');return
    cal=read(ROOT/'T42-cal/execute_SUMMARY.json')
    if not any(cal['detectable'].values()):raise ValueError('Registered calibration branch closed')
    fields=['int_angry','int_pleasure','status_criticised','status_sidelined']
    f=diary.interactions('0057',fields).dropna(subset=fields);op=worlds.operator('sort')
    r=op.run(f.int_angry.gt(1),f.status_criticised.gt(1)|f.status_sidelined.gt(1),
             f.int_pleasure.lt(50),f.id,f.day.mod(2),n_strata=3,B=1000)
    word=op.verdict(r,cal['margins']['m_lo'],cal['margins']['m_hi'])
    worlds.summary(d,u,result=r,reading=word,detectable=cal['detectable'],margins=cal['margins'])


check=worlds.check
