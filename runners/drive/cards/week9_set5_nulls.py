"""Within-person outcome shuffles for the registered SET5 diary fits.

DESIGN CHECK (2026-12-04). Lessons §§3–5. Under the null a person's
distribution of feelings and their same-prompt association can persist while
prediction from needs disappears. Between-person mixing would lower the
apparent repeatability of personal levels. Keep the original day parity,
item availability, scale floor and simulation gate. Score the same repeat
intervals and held-out decisions as the parent. Missing intervals remain
unavailable. An unsupported original comparison supplies no shuffle verdict.
"""
from collections import Counter
from pathlib import Path

import numpy as np
import pandas as pd

from runners.stage14.common import atomic, filehash, read
from . import week9_set5_fits as fits

CAPS = {'0039':12000,'0056':85000,'0062':100,'0063':9500,'0064':1500,
        '0070':7500,'0072':20000,'ewhvs':9000}
UNITS = {'SET5-NUL10-diary-'+m:m for m in CAPS}


def design(unit):
    m = UNITS[unit]
    parent = 'SET5-fits-'+m
    info = fits.design(parent)
    summary = fits.common.gear.ROOT/parent/'execute_SUMMARY.json'
    return fits.common.design(info['source'], [*info['inputs'],Path(__file__),summary],
                              info['expected'], CAPS[m], info['peak'], requires=[parent])


def strata(frame,feelings,blocks):
    keys = frame[feelings].notna().copy()
    for name,columns in blocks.items():
        keys['observed_'+name] = frame[columns].notna().all(axis=1)
    keys['person'] = frame.id
    return list(keys.groupby(list(keys),sort=False).indices.values())


def shuffle(values,groups,rng):
    draw = values.copy()
    for ix in groups:
        if len(ix)>1:
            draw[ix] = values[rng.permutation(ix)]
    return draw


def decisions(readings):
    scores = {}
    for label,entry in readings.items():
        if 'plain' not in entry:
            continue
        censored = entry.get('censored')
        repeat = (censored or entry['plain'])['repeat']
        for setting in entry['scored_settings']:
            names = ([k for k in repeat if k.startswith('share_')] if setting=='share' else
                     ['base' if setting=='level' and censored else setting])
            for name in names:
                r = repeat.get(name,{})
                lo,hi = r.get('sb_lo'),r.get('sb_hi')
                for bar in ([.5,.7] if setting=='dial' else [.5]):
                    key = f'{label} / {setting} / {name} / {bar}'
                    if bar==.7 and (lo is None or not np.isfinite(lo) or lo<.5):
                        scores[key] = 'secondary threshold not reached'
                        continue
                    if lo is None or hi is None or not np.isfinite([lo,hi]).all():
                        scores[key] = 'unavailable'
                    else:
                        scores[key] = 'met' if lo>=bar else 'missed' if hi<bar else 'undecided'
        if not entry['plain_descriptive']:
            scores[label+' / personal prediction over group'] = entry['plain']['decisions']['own_group']['verdict']
    return scores


def fixture():
    data = pd.DataFrame({'id':[1,1,1,1,2,2],'need':[1,3,np.nan,4,2,3],
                         'a':[1,2,3,4,5,6],'b':[11,12,13,np.nan,15,16]})
    groups = strata(data,['a','b'],{'needs':['need']})
    assert sorted(sorted(i) for i in groups)==[[0,1],[2],[3],[4,5]]
    data['other'] = [np.nan,1,1,1,2,3]
    assert sorted(sorted(i) for i in strata(data,['a','b'],{'needs':['need'],'events':['other']}))==[[0],[1],[2],[3],[4,5]]
    raw = data[['a','b']].to_numpy(float)
    moved = shuffle(raw,groups,np.random.default_rng(40))
    assert np.array_equal(np.isnan(raw),np.isnan(moved))
    assert np.array_equal(moved[:,1]-moved[:,0],raw[:,1]-raw[:,0],equal_nan=True)
    for group in groups:
        assert np.array_equal(np.sort(moved[group,0]),np.sort(raw[group,0]))
    plain = dict(repeat={'level':dict(sb_lo=-.7,sb_hi=.1)},decisions={'own_group':dict(verdict='undecided')})
    item = dict(plain=plain,plain_descriptive=False,scored_settings=['level'])
    assert set(decisions({'item':item}).values())=={'missed','undecided'}
    item.update(plain_descriptive=True,censored={'repeat':{'base':dict(sb_lo=.5,sb_hi=.8)}})
    assert list(decisions({'item':item}).values())==['met']
    return dict(shuffle_person_and_complete_rows_preserved=True, original_floor_scoring_checked=True)


def run(unit,directory):
    m = UNITS[unit]
    parent = fits.common.gear.ROOT/('SET5-fits-'+m)/'execute_SUMMARY.json'
    truth = read(parent)
    frame,blocks,span,need = fits.load(m)
    counts,proof,eligible = fits.original_support(m,frame,need)
    if counts!=truth['counts'] or proof!=truth['control']:
        raise ValueError('Original SET5 roster or directional control changed')
    proof.update(fixture())
    baseline = decisions(truth['readings'])
    if not eligible:
        if truth['readings'].get('disposition')!='could not say' or baseline:
            raise ValueError('Original selection differs')
        return fits.common.finish(directory,counts|{'draws':0},proof,
                                  dict(disposition='Original clock or directional gate prevented a fit',comparisons={}))
    if decisions(fits.fit(m,frame,blocks,span))!=baseline:
        raise ValueError('Original verdicts differ before the first shuffle')
    baseline = {k:v for k,v in baseline.items() if v!='secondary threshold not reached'}
    if not baseline:
        return fits.common.finish(directory,counts|{'draws':0},proof,
                                  dict(disposition='No admitted original comparison',comparisons={}))
    feelings = fits.FEELINGS[m]
    values = frame[feelings].to_numpy(float,copy=True)
    positions = strata(frame,feelings,blocks)
    tallies = {key:Counter() for key in baseline}
    checkpoint = directory/'SHUFFLE_PROGRESS.json'
    binding = filehash(directory/'LOCAL_REVIEW.json')
    completed = 0
    if checkpoint.exists():
        saved = read(checkpoint)
        completed = saved['completed_shuffles']
        if not (saved['review']==binding and set(saved['tallies'])==set(tallies)
                and 0<=completed<=200 and all(sum(v.values())==completed for v in saved['tallies'].values())):
            raise ValueError('SET5 shuffle checkpoint failed its review or count check')
        tallies = {key:Counter(v) for key,v in saved['tallies'].items()}
    for draw in range(completed+1,201):
        rng = np.random.default_rng([40,draw])
        frame[feelings] = shuffle(values,positions,rng)
        votes = decisions(fits.fit(m,frame,blocks,span))
        votes = {k:v for k,v in votes.items() if k in baseline or not k.endswith(' / 0.7')}
        if set(votes)!=set(baseline):
            raise ValueError('Shuffle changed the registered comparison roster')
        for key,value in votes.items():
            tallies[key][value]+=1
        atomic(checkpoint,dict(review=binding,completed_shuffles=draw,target=200,tallies=tallies))
    comparisons = {k:dict(parent=v,by_verdict=dict(tallies[k]),same_as_parent=tallies[k][v])
                   for k,v in baseline.items()}
    return fits.common.finish(directory,counts|{'draws':200},proof,dict(comparisons=comparisons))
