"""Preference allocations, liking received and decisions in the keyed dating release.

DESIGN CHECK (2026-12-12). Lessons read: LESSONS sections 2, 3 and 5.
Gates, null/alternative/direction: under the null, liking received is inside
the dealt-share band. Under the alternative its rank correlation is negative
and below the band. Failure direction: including repeated ratings from the
same date partner can give that person's liking a higher weight than others'.
Verdict bands per arm, exhaustive: below the dealt band meets the registered
direction; wholly nonnegative misses it; overlapping uncertainty is
inconclusive. The difference in decision slopes is descriptive.
"""
from pathlib import Path

import numpy as np

from . import week11_topup_dating as dating, week11_topup_t73 as thirds
from . import week11_topup_worlds as worlds


def fixture():
    return thirds.fixture()


def design(unit):
    if unit != 'T74':
        raise ValueError(unit)
    inputs,pins = dating.pins()
    return dict(source='Keyed Columbia speed dates and the original preference allocation binding',
                cap=1800,peak=1.2,operations=['execute'],requires=['T71-bind'],
                inputs=[*inputs,Path(thirds.__file__),*worlds.provenance('held'),*worlds.provenance('weights')],expected=pins)


def slope(op, values, ids, detailed=False):
    choice,ambition,appeal = values.T
    fit = op.run(choice,ambition,ids,covars=[appeal],within=True,
                 B=1000 if detailed else 0,n_shuffle=200 if detailed else 0,x_names=['ambition'])
    if detailed:
        return fit
    if fit['void'] or not fit['held']:
        return None
    return fit['held']['ambition']['beta']['est']


def run(unit, directory, mode):
    frame = dating.panel()
    frame['third'], cuts = thirds.third_by_rater(frame)
    # Each rater's received liking is the mean over other people rating them.
    valid_liking = frame['like'].between(1,10)
    outside_scale = int((frame['like'].notna() & ~valid_liking).sum())
    valid = frame[valid_liking]
    received = valid.groupby(['pid','iid'])['like'].mean().groupby('pid').mean()
    shares = frame[['iid','amb1_1_share']].dropna().drop_duplicates().set_index('iid')
    if not shares.index.is_unique:
        raise ValueError('Multiple shares for a rater')
    pair = shares.join(received.rename('liked'),how='inner')
    link = worlds.operator('weights').link(pair.liked,pair.amb1_1_share,n_deal=200,B=2000,seed=0)
    if link.get('est') is None:
        reading = 'could not say'
    elif link['est'] < 0 and link['est'] < link['deal_lo']:
        reading = 'met'
    elif link['lo'] >= 0:
        reading = 'missed'
    else:
        reading = 'could not say'
    self_ratings = frame.loc[frame.amb3_1.between(1,10),['iid','amb3_1']].drop_duplicates()
    self_ratings = self_ratings[~self_ratings.iid.duplicated(keep=False)].set_index('iid').amb3_1
    self_ratings = self_ratings[self_ratings.index.isin(shares.index)]
    median = float(self_ratings.median())
    frame['self_ambition'] = frame.iid.map(self_ratings)
    f = frame[frame.dec.isin([0,1])].dropna(subset=['third','self_ambition','c_amb','c_attr']).copy()
    f = f[f.groupby('iid').iid.transform('size')>=2]
    top_low = (f.third=='upper') & (f.self_ambition<=median)
    op = worlds.operator('held')
    panels = {}
    groups = []
    for name,sub in [('high_share_low_own',f[top_low]),('other_raters',f[~top_low])]:
        groups.append([g[['dec','c_amb','c_attr']].to_numpy(float) for _,g in sub.groupby('iid')])
        panels[name] = slope(op,sub[['dec','c_amb','c_attr']].to_numpy(float),sub.iid.to_numpy(),True)
    observed = [p['held']['ambition']['beta']['est'] if not p['void'] and p['held'] else None for p in panels.values()]
    draws = []
    if all(x is not None for x in observed):
        rng = np.random.default_rng(43)
        for _ in range(1000):
            estimates = []
            for group in groups:
                sample = [group[i] for i in rng.integers(0,len(group),len(group))]
                ids = np.repeat(np.arange(len(sample)),[len(g) for g in sample])
                estimates.append(slope(op,np.concatenate(sample),ids))
            if all(x is not None for x in estimates):
                draws.append(estimates[0]-estimates[1])
    interval = np.quantile(draws,[.025,.975]) if len(draws)==1000 else [None,None]
    diff = observed[0]-observed[1] if all(x is not None for x in observed) else None
    worlds.summary(directory,unit,liked=link,reading=reading,out_of_scale_liking=outside_scale,
                   third_cutoffs=cuts,self_median=median,
                   slopes=panels,difference=dict(est=diff,lo=interval[0],hi=interval[1],valid_draws=len(draws)),
                   limit='Preferences and first-meeting choices are observational. The two-group slope comparison has no made-world calibration.')


check = worlds.check
