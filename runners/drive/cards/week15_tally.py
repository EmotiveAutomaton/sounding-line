"""Recount all original interaction intervals under joint trait permutations.
DESIGN CHECK (2026-12-21)
Lessons read: LESSONS sections 2 to 5 and CONTROLS section 1.
Gates, null/alternative/direction: under the null shuffled traits give similar counts.
Under the alternative the observed count may exceed most shuffles.
The failure direction of ignoring trait covariance is a distorted null.
Verdict bands per arm, exhaustive: stop on broken pins, withhold cells
below eleven contributors, otherwise descriptions only.
"""
from pathlib import Path
from collections import Counter, defaultdict
import numpy as np
from .week15 import require, report, rng, result, completed, DESIGN
from . import week15_bind as b

import time
from runners.stage14.common import atomic, freeze, now, read, filehash
from . import week11_r44_u11 as orig

FEELINGS=orig.diary.diary.FEELINGS
def parent(name):
    return orig.result.__globals__['ROOT']/('U11-table-'+name.replace('_','-'))/'execute_SUMMARY.json'

def inputs(u):
    return {**b.inputs(b.A),Path(orig.__file__):None,orig.bundle_file('ops/op_pairs.py'):None,
            DESIGN/'TALLY.md':None,**{parent(n):None for n in FEELINGS}}

def count(fit):
    require(not fit['void'],'Void fit')
    selected=[z for k,z in fit['coef'].items() if k.endswith(':mod')]
    require(len(selected)==6,'Cue inventory')
    return sum(int(z['lo']>0 or z['hi']<0) for z in selected)

def fixture(u):
    fit=dict(void=False,coef={str(j)+':mod':dict(lo=v,hi=v+1) for j,v in enumerate([-2,-1,0,1,-.1,-.9])})
    require(count(fit)==2,'Boundary')
    op=orig.op('pairs')
    n=120
    g=np.repeat(np.arange(n),8)
    t=rng('joint').normal(size=n)[g]
    x=rng('fixture').normal(size=len(g))
    null=rng('noise').normal(size=len(g))
    for v in [0,1]:
        z=op.run(null+x+v*x*t,x,g,cluster=g,mod=t,x_names=['x'],linear=False)
        require(not z['void'] and (z['coef']['x:mod']['lo']>0)==bool(v),'Known moderation')
    return dict(boundaries=True,null=True,planted=True)

def run(u,d):
    op=orig.op('pairs')
    f=orig.diary.interactions('0057')
    features=orig.diary.diary.FEATURES
    f=f.dropna(subset=features)
    scores=orig.diary.scores('0057')
    scores=scores.loc[scores.index.isin(f.id)]
    require(scores.notna().all(axis=1).equals(scores.notna().any(axis=1)),'Partial trait questionnaires')
    scores=scores.dropna()
    f=f[f.id.isin(scores.index)].copy()
    standardized=((scores-scores.mean())/scores.std()).to_numpy()
    prep={}
    observed=[]
    for name in FEELINGS:
        frame=f.dropna(subset=[name])
        people,group=np.unique(frame.id,return_inverse=True)
        original=read(parent(name))['cells']
        y=frame[name].to_numpy(float)
        x=frame[features].to_numpy(float)
        who=scores.index.get_indexer(frame.id)
        require(who.min()>=0,'Bad linkage')
        prep[name]=(y,x,group,who)
        n=0
        for j,col in enumerate(scores.columns):
            a=original[col]
            require(a['rows']==len(y) and a['people']==len(people) and len(people)>=11,'Different support')
            n+=count(a['fit'])
        observed.append(n)
    def panel(shuffle):
        order=np.arange(len(scores)) if shuffle<0 else rng('W15-ARROW-tally',shuffle).permutation(len(scores))
        counts=[]
        for name,(y,x,group,who) in prep.items():
            n=0
            for j,col in enumerate(scores.columns):
                fit=op.run(y,x,group,cluster=group,mod=standardized[order[who],j],x_names=features,linear=False)
                n+=count(fit)
                if shuffle<0:
                    prior=read(parent(name))['cells'][col]['fit']
                    for k,v in fit['coef'].items():
                        for q in ('lo','hi','est'):
                            require(abs(v[q]-prior['coef'][k][q])<1e-6,'Original fit mismatch')
            counts.append(n)
        return counts
    times=[]
    bank=[]
    review=read(d/'RESERVATION.json')['review']['hash']
    for i in range(200):
        start=time.process_time()
        counts=panel(i)
        times.append(time.process_time()-start)
        bank.append(sum(counts))
        freeze(d/f'panel-{i:03}.json',dict(index=i,counts=counts,cpu=times[-1],review=review))
        atomic(d/'PANELS.json',dict(at=now(),done=i+1,total=200,first_seconds=times[0],projected=times[0]*200))
        if i==0:
            require(times[0]*200<=40000,'Split by feeling required')
            require(panel(-1)==observed,'Reconstruction')
    rows=[['Terms',len(FEELINGS)*len(scores.columns)*len(features),'coefficients'],
          ['Observed outside zero',sum(observed),'intervals'],['First full shuffle',times[0],'CPU seconds'],
          ['Null mean',float(np.mean(bank)),'intervals'],['Null 95th percentile',float(np.percentile(bank,95)),'intervals'],
          ['At least observed',sum(z>=sum(observed) for z in bank),'of 200']]
    rows.extend([[label,n,'intervals'] for label,n in zip(FEELINGS,observed)])
    return report('How many simultaneous trait and cue terms have intervals excluding zero?',b.diary.di.SOURCE+' · 0057. All fourteen Week 11 tables.',
        'Reconcile every original ordinal pair coefficient and bound. In each of 200 shuffles, move a whole five-trait record between participants once and refit all seventy ordinal models. Count only cue by trait intervals. Omit auxiliary linear and split diagnostics that do not enter these intervals.',
        rows,'This count describes the set of simultaneous associations. It does not establish a particular pathway or direction.')
