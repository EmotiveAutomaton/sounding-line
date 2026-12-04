"""Registered within-person shuffles of paired pleasant ratings and overnight feelings.

DESIGN CHECK (2026-12-04). Lessons read: LESSONS §§2–5.
Gates, null/alternative/direction: under the null, exchanging outcomes within
a person cuts their timing link to sadness or the original clock. Under the
alternative the verdict may depend on the original pairing. Independently
shuffling two positively correlated pleasant ratings increases the variance
of their difference. Preserve their joint rows and missing positions. Each
overnight reading uses a single feeling with its own observed clock.
Verdict bands per arm, exhaustive: keep the parent's met, missed or undecided
decision. Record missing support separately. No frequency sets a new cutoff.
"""
from collections import Counter
from pathlib import Path

import numpy as np
import pandas as pd

from runners.stage14.common import atomic, read
from . import week9_r40 as common, week9_r40_diaries as diary, week9_r40_status_clock as clock

PARENTS = {f'NUL10-INV3-{m}': f'INV3-{m}' for m in diary.ITEMS}
PARENTS.update({f'NUL10-INV4-{m}-all-prompts': f'INV4-{m}-all-prompts' for m in ('0056','0057')})


REPAIRS={f'NUL10-INV3-{m}-support-replay': f'INV3-{m}' for m in ('0056','0057')}
PARENTS.update(REPAIRS)


def design(unit):
    parent = PARENTS[unit]
    card = parent.split('-')[0]
    info = (clock if card=='INV4' else diary).design(card, parent)
    summary = common.gear.ROOT / parent / 'execute_SUMMARY.json'
    return common.design('Original diary occasions, within-person outcome shuffles',
                         [*info['inputs'], Path(__file__), summary, Path(diary.__file__)],
                         info['expected'], 6500, 2.8, [diary.OPERATORS[card]], requires=[parent])


def groups(ids, values):
    patterns = np.isfinite(values)
    keys = pd.DataFrame(patterns)
    keys['person'] = np.asarray(ids)
    return [ix for ix in keys.groupby(list(keys),sort=False).indices.values()
            if len(ix)>1 and np.any(patterns[ix[0]])]


def shuffled(values, positions, rng):
    draw = values.copy()
    for ix in positions:
        draw[ix] = values[rng.permutation(ix)]
    return draw


def fixture():
    values = np.array([[2.,3.],[5.,8.],[6.,9.],[np.nan,4.],[30.,40.],[50.,60.]])
    ids = np.array([1,1,1,1,2,2])
    draw = shuffled(values, groups(ids, values), np.random.default_rng(40))
    np.testing.assert_array_equal(np.isnan(values), np.isnan(draw))
    for person in (1,2):
        before, after = (np.nan_to_num(a[ids==person]) for a in (values,draw))
        assert sorted(map(tuple,before))==sorted(map(tuple,after))
    assert not np.array_equal(values[:3],draw[:3])
    return dict(clock.fixture(), jointly_shuffled_pairs=True, missing_patterns_fixed=True)


def decisions(readings):
    return {item+' / '+k:v for item,entry in readings.items()
            for k,v in entry.get('decisions',{}).items()}


def run(unit, directory, mode):
    parent = PARENTS[unit]
    card,member = parent.split('-')[:2]
    fields = diary.fields(card,member)
    if card=='INV4':
        table = diary.items.binding(member,fields)[0]
        raw = pd.read_csv(table,sep='\t',usecols=[*diary.clocks.CLOCKS,*fields],dtype={'id':str})
        frame = clock.prepare(raw,fields,diary.items.BOUNDS[member])
    else:
        frame = diary.frame_for(member,fields)
    stored = read(common.gear.ROOT/parent/'execute_SUMMARY.json')
    original = stored['readings']
    def evaluate():
        return diary.readings(card,card+'-'+member,member,frame)
    current=evaluate()
    if unit in REPAIRS:
        expected_raters=stored['counts']['people']
        if len(frame)!=stored['counts']['occasions'] or frame.id.nunique()!=expected_raters:
            raise ValueError('Archived participant or occasion count differs')
        if set(current)!=set(original):
            raise ValueError('Original item roster differs')
        for key,old in original.items():
            if old!={'disposition':'could not say','reason':'no five-occasion roster'}:
                raise ValueError('Unrecognized archived disposition')
            paired=frame.dropna(subset=[fields[0],fields[1],key])
            if not diary.eligible(paired,5,False).empty:
                raise ValueError('At least one person meets the five-occasion rule')
            if current[key]!={'disposition':'could not say','reason':'no roster with 5 complete occasions'}:
                raise ValueError('Five-occasion calculation differs')
    elif current!=original:
        raise ValueError('Original diary readings differ before shuffling')
    observed = decisions(original)
    counts = dict(people=frame.id.nunique(),days=len(frame[['id','ordinal']].drop_duplicates()),
                  prompts=len(frame), draws=0)
    checks = dict(fixture(), original_reproduced=True)
    if not observed:
        common.finish(directory,counts,checks,dict(disposition='No original supported comparison',
                      original_support={k:v.get('reason') for k,v in original.items()}))
        return
    # INV3 conditions on sadness and preserves the pairing of its pleasant outcomes.
    # INV4 tests each single feeling against its own clock.
    columns = [fields[1:]] if card=='INV3' else [[field] for field in fields]
    inputs=[]
    for names in columns:
        values=frame[names].to_numpy(copy=True)
        inputs.append((names,values,groups(frame.id,values)))
    tallies={k:Counter() for k in observed}
    rng=np.random.default_rng(40)
    for index in range(1,201):
        for names,values,positions in inputs:
            frame[names]=shuffled(values,positions,rng)
        votes=decisions(evaluate())
        for k in observed:
            tallies[k][votes.get(k,{}).get('verdict','unsupported')]+=1
        atomic(directory/'SHUFFLE_PROGRESS.json',dict(completed_shuffles=index,target=200))
    counts['draws']=200
    results={}
    for k,v in tallies.items():
        if sum(v.values())!=200:
            raise ValueError('Incomplete shuffle tally')
        parent_vote=observed[k]['verdict']
        results[k]=dict(parent=parent_vote,by_verdict=dict(v),same_as_parent=v[parent_vote])
    common.finish(directory,counts,checks,dict(comparisons=results))
