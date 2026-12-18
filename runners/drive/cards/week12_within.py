"""Exploratory Week 12 diary contrasts. Paired respondent draws throughout.

Design check. LESSONS 2, 3 and 5 and CONTROLS 1. The original estimate or
support must agree first. No silent change of population and no dropped draws.
"""
from math import comb
from itertools import combinations
from pathlib import Path

import numpy as np
import pandas as pd
from . import week12 as w, week12_diary as diary, week12_fits as fits
from .week11_r44_common import check, result, summary

PARENTS = {'EXPO-extra-days': ['EXPO-one'], 'EXPO-extra-roles': ['EXPO-table'],
           'X21-extra-within': ['X21-bind','X21-table','X21-0056']}


def design(u):
    key = w.name(u)
    base = w.PREFIX + key.split('-')[0] + '-bind'
    pins = diary.design(base)['expected']
    return w.plan('Wave 1 OpenESM, original answered clock and first role only', pins,
                  ['U10-clock'] + [w.PREFIX+k for k in PARENTS[key]], 600, 3,
                  [Path(diary.__file__), Path(fits.__file__), w.SHEET.with_name('FOLLOWUPS_2026-12-18.md')])


def rare(counts, size=10):
    n = sum(counts)
    if n < size:
        return np.nan
    den = comb(n,size)
    return sum(1 - comb(n-c,size)/den for c in counts if c)


def daily(f):
    reports = f.loc[f.interaction.isin([1,2])]
    if reports.day.isna().any():
        raise ValueError('An answered form lacks a day')
    return reports.interaction.eq(1).groupby([reports.id,reports.day]).mean().groupby(level=0).mean()


def paired(samples, fn, seed):
    """One resampling bank for all outcomes, including paired differences."""
    n = len(samples)
    rng = np.random.default_rng(seed)
    point = fn(samples)
    draws = np.array([fn(samples[rng.integers(n,size=n)]) for _ in range(2000)])
    if not np.isfinite(draws).all() or not np.isfinite(point).all():
        raise ValueError('Undefined paired estimate or draw')
    return point, np.quantile(draws,[.025,.975],axis=0).T


def exposure_coef(a):
    # First column is Extraversion. Last two are outcomes in original units.
    x = fits.z(a[:,0])
    controls = a[:,1:-2]
    residual = x - controls @ np.linalg.lstsq(controls,x,rcond=None)[0]
    if residual@residual < 1e-10 or a[:,-2].std()==0:
        raise ValueError('Undefined exposure regression')
    raw = residual @ a[:,-2:] / (residual@residual)
    both = np.r_[raw,raw[1]-raw[0]]
    return np.r_[both,both/a[:,-2].std()]


def daily_or_roles(key):
    roles = key=='EXPO-extra-roles'
    f = diary.di.sequence('0057',[diary.ROLE,diary.CRIT])
    f['id'] = f.id.astype(str)
    roster = diary.measures(f,diary.trait.scores('0057')).dropna(subset=list(fits.TRAITS))
    prior = result(w.PREFIX+PARENTS[key][0])['rows']
    if roles:
        obs = f.loc[f.interaction.eq(1)&f[diary.ROLE].notna()]
        counts = obs.groupby(['id',diary.ROLE]).size().unstack(fill_value=0)
        fixed = counts.apply(lambda r:rare([int(c) for c in r]),axis=1)
        title = ['Observed roles','Expected roles in ten reports']
    else:
        fixed = daily(f)
        title = ['All reports, percentage points','Equally weighted days, percentage points']
    q = []
    for j,m in enumerate(('e3',) if roles else ('e1','e1all')):
        mask, y, control = fits.layout(roster,m)
        g = roster.loc[mask]
        x = g.Extraversion.to_numpy(float)
        parent, = [s for s in prior if s['trait']=='Extraversion' and s['measure']==m]
        ref = fits.slopes(x,y,control)
        if len(g)!=parent['people'] or not np.isclose(ref,parent['slope'],rtol=0,atol=1e-10):
            raise ValueError('Original exposure roster or slope changed')
        new = fixed.reindex(g.index).to_numpy(float)
        valid = np.isfinite(new)
        if not roles and not valid.all():
            raise ValueError('Missing daily measure')
        if roles and not np.array_equal(valid,counts.sum(axis=1).reindex(g.index,fill_value=0).ge(10).to_numpy()):
            raise ValueError('Incorrect role denominator')
        label = ('Roles' if roles else ['Both forms','All reporters'][j])+' / '
        sample = np.column_stack((x,control,y,new))[valid]
        if not roles:
            sample[:,-2:] *= 100
        estimates, intervals = paired(sample,exposure_coef,[451218,15,j,int(roles)])
        labels = title + ['Second less first'] + ['Original SD scale, '+s for s in ('first','second','second less first')]
        for name,point,iv in zip(labels,estimates,intervals,strict=True):
            q.append(dict(label=label+name,val=point,n=len(sample),unit='people',iv=iv))
        q.append(dict(label=label+'Parent standardized slope',val=ref,n=len(g),unit='people'))
        q.append(dict(label=label+'People excluded for missing support',val=int((~valid).sum()),n=len(g),unit='people'))
    if roles:
        method='Count distinct first-slot roles and their expected count in ten reports sampled without replacement. Hold log answered and log interaction counts fixed.'
        sample='Respondents with complete trait scores and at least ten interactions. Paired estimates require ten recorded first-slot roles.'
        limit='A role is a category. The same role may represent several people. A fixed number of reports does not remove selective reporting.'
        basis='The first two slopes are in roles per standard deviation of Extraversion. Their paired difference measures the effect of equalizing opportunities to record distinct roles.'
    else:
        method='Compare the fraction of all answers reporting an interaction with the mean of daily fractions. Include observed days without interactions. Hold log answered count fixed.'
        sample='Respondents with complete trait scores and ten or more answers. Show the original group excluding interaction-only reporters and the full group.'
        limit='The diary contains no independent record of encounters or of contact on unanswered days. Equal day weighting cannot separate encounter choice from reporting choice.'
        basis='The first two slopes give percentage points per standard deviation of Extraversion. Their paired difference measures how much days with more reports influence the slope.'
    return dict(quantities=q,source='OpenESM diary 0057, Wave 1, answered forms.',sample=sample,method=method+
                ' Both standardized slopes use the first outcome’s scale. Intervals use 2,000 paired draws of people.',
                seen='Exploratory. The original trait and exposure slopes were visible before this comparison.',limit=limit,basis=basis)

def diffs(p):
    cols = ['next_'+diary.ANGER, diary.ANGER, 'next_'+diary.RESPECT]
    g = p.dropna(subset=['same','minutes',*cols]).copy()
    g['log_gap'] = np.log(g.minutes)
    means = g.groupby(['id','same'])[cols+['log_gap']].mean()
    if g.same.nunique()<2:
        return np.empty((0,4)),0
    a,b = (means.xs(k,level='same') for k in (True,False))
    joined = a.index.intersection(b.index)
    return (a.loc[joined]-b.loc[joined]).to_numpy(float),int(g.id.isin(joined).sum())


def intercept(a):
    X = np.column_stack([np.ones(len(a)),a[:,1:]])
    coef,_,rank,_ = np.linalg.lstsq(X,a[:,0],rcond=None)
    if rank != X.shape[1]:
        raise ValueError('Within-person adjustment is unidentified')
    raw = a[:,0].mean()
    return np.array([raw,coef[0],coef[0]-raw])


def anger():
    bind = result(w.PREFIX+'X21-bind')['diaries']
    q = []
    held = []
    for k in ('0057','0056'):
        _, p = diary.x21(k)
        for cue in ([diary.RESPECT,'comfort'] if k=='0057' else [diary.RESPECT]):
            g = diary.warm(p,cue)
            if diary.support(g)!=bind[k]['warmth'][cue]:
                raise ValueError('Original role support changed')
            a,n = diffs(g)
            name = k+' '+cue.replace('status_','')
            q.append(dict(label=name+' / people with both conditions',val=len(a),n=int(g.id.nunique()),unit='people',obs=n))
            if len(a)<80:
                held.append(name)
                continue
            point,intervals = paired(a,intercept,[451218,int(k),int(cue=='comfort')])
            for label,v,iv in zip(('Raw difference','Adjusted difference','Adjusted less raw'),point,intervals,strict=True):
                q.append(dict(label=name+' / '+label,val=v,n=len(a),unit='people',obs=n,iv=iv))
    low = 'Below the 80-person floor, counts only for '+', '.join(held)+'.' if held else 'All comparisons cleared the 80-person floor.'
    return dict(quantities=q,source='OpenESM Wave 1 diaries 0057 and 0056. First role slot, adjacent answered interactions within 24 hours.',
                sample='People who reported warm returns to the same role and switches to a different role after anger and criticism. The support denominator counts people with at least one eligible warm pair. Observations count complete pairs among people with both kinds.',
                method='Within each person subtract the different-role mean from the same-role mean. Regress the next-anger difference on differences in earlier anger, next respect and log minutes. The adjusted contrast is the intercept. Intervals resample people 2,000 times.',
                seen='Exploratory. The three original pooled intervals spanned zero. These contrasts give each eligible person one vote.',
                basis=low+' Negative differences mean less anger with the same role. Warmth requires minimum criticism and at least four on the named cue.',
                limit='A role can include several people. Requiring both kinds of pair selects repeat reporters. This comparison cannot identify repair by the same individual.')

def fixture():
    tiny = pd.DataFrame(dict(id=['a']*4+['b'],day=[1,1,1,2,1],interaction=[1,1,1,2,2]))
    assert daily(tiny).to_dict()=={'a':.5,'b':0.}
    roles = [1]*8+[2]*3+[3]
    exact = np.mean([len(set(subset)) for subset in combinations(roles,10)])
    assert np.isclose(rare([8,3,1,0]),exact) and rare([9,1])==2 and np.isnan(rare([9]))
    rng = np.random.default_rng(130)
    f = rng.normal(size=(200,3))
    levels = rng.normal(size=200)
    base = -.32 + f@np.array([.2,.45,.1])
    x = pd.DataFrame(dict(id=np.repeat(np.arange(200),2), same=np.tile([False,True],200),
                          minutes=np.column_stack([np.ones(len(f)),np.exp(f[:,2])]).ravel()))
    for name,v in [('next_'+diary.ANGER,base),(diary.ANGER,f[:,0]),('next_'+diary.RESPECT,f[:,1])]:
        x[name]=np.column_stack([levels,levels+v]).ravel()
    a,n = diffs(x)
    assert n==400 and np.isclose(intercept(a)[1],-.32)
    assert diffs(x.iloc[1:])[1]==398
    exposure = np.column_stack([f[:,0],np.ones(len(f)),f[:,1],f[:,0],-f[:,0]])
    assert np.allclose(exposure_coef(exposure)[3:],[1,-1,-2])
    exposure[:,-1]=exposure[:,-2]
    assert exposure_coef(exposure)[2]==0
    return dict(equal_days=True, enumeration=True, fixed_offsets=True, missing_arm=True, paired_zero=True)


def run(u,d,mode):
    key = w.name(u)
    if key not in PARENTS:
        raise ValueError(key)
    payload = anger() if key=='X21-extra-within' else daily_or_roles(key)
    summary(d,u,decision='description',**payload)
