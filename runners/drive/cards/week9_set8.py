"""Count-curve filler for the bound daily sadness/loneliness pair in openESM 0039.

DESIGN CHECK: exact day counts, without replacement per person, frozen random
draws and original calendar parity. A floor above one fifth makes plain fits
descriptive. Return only across-person summaries from the registered operator.
"""
from pathlib import Path

import numpy as np
import pandas as pd

from . import week9_atl4 as atlas, week9_local as local
from runners.stage14.common import read


COUNTS = (7, 14, 21, 30, 45, 60)
PREFIX = 'SET8-0039-days-'
PARENT = atlas.PREFIX + '0039'


def day_count(unit):
    allowed = {PREFIX + str(k): k for k in COUNTS}
    return allowed[unit]


def design(unit):
    day_count(unit)
    _, _, _, _, inventory, inputs, expected = atlas.source(PARENT)
    if inventory['clock'] != 'day' or inventory['median_days_per_observed_person'] < 14:
        raise ValueError('Registered day or duration no longer binds')
    return local.design('SET8', 'openESM 0039, class P', [*inputs, Path(atlas.__file__)],
                        expected, 18000, 1.8, [atlas.REPLAY, PARENT])


def choose_days(groups, k, rng):
    return np.concatenate([rng.choice(indices, k, replace=False) for indices in groups])


def fixture():
    groups = [np.arange(12), np.arange(12, 22)]
    picked = choose_days(groups, 7, np.random.default_rng(8))
    assert len(np.unique(picked)) == 14 and (picked < 12).sum() == 7
    assert np.array_equal(picked, choose_days(groups, 7, np.random.default_rng(8)))
    return {'day_sampling': True, 'slope_control': atlas.fixture()}


def run(unit, directory, mode):
    k = day_count(unit)
    _, fields, table, metadata, _, _, _ = atlas.source(PARENT)
    y, x = 'depressed', 'loneliness'
    if {r['provider_field_code'] for r in fields} != {y, x}:
        raise ValueError('The registered pair changed')
    dictionary = {r['name']: r for r in read(metadata)['features']}
    frame = pd.read_csv(table, sep='\t', usecols=['id', 'day', y, x], dtype='string')
    frame = frame[frame.id.notna() & frame.id.str.strip().ne('')].copy()
    for field in (y, x, 'day'):
        low, high = (0, 9999) if field == 'day' else atlas.limits('0039', dictionary[field])
        values = pd.to_numeric(frame[field], errors='coerce')
        frame[field] = values.where(values.between(low, high))
    frame = frame[frame.day.eq(frame.day.round())].dropna()
    days = frame.groupby(['id', 'day'], as_index=False, sort=True)[[y, x]].mean()
    groups = [g for g in days.groupby('id', sort=True).indices.values() if len(g) >= k]
    parent = read(local.bundle.gear.ROOT/PARENT/'execute_SUMMARY.json')
    cell = parent['readings']['cells'][y+' / '+x]
    counts = dict(k=k, total_people_with_pair=days.id.nunique(), people_with_k=len(groups),
                  valid_days=len(days), complete_prompts=len(frame))
    readings = {'full_diary_floor': cell['floor_share'], 'plain_description_only': cell['plain_description_only'],
                'draws': []}
    if len(groups) >= 3:
        op = local.bundle.operator('person_slopes')
        ids = pd.factorize(days.id)[0]
        half = days.day.to_numpy(dtype=int) % 2
        outcome = days[y].to_numpy(dtype=float)
        predictor = days[x].to_numpy(dtype=float) - np.mean(atlas.limits('0039', dictionary[x]))
        for draw in range(20):
            seed = 390000 + 100*k + draw
            ix = choose_days(groups, k, np.random.default_rng(seed))
            fit = op.run(outcome[ix], predictor[ix], ids[ix], half[ix], B=2000, seed=seed)
            repeat = fit['repeat']
            readings['draws'].append({name: repeat.get(name) for name in ('level','dial','slope_0')})
        for name in ('level','dial','slope_0'):
            supported = [v[name]['repeat_sb'] for v in readings['draws'] if v[name] and v[name]['repeat_sb'] is not None]
            readings[name] = {'supported_draws': len(supported),
                              'median_repeat_sb': float(np.median(supported)) if supported else None}
    local.summary(directory, mode, counts, fixture(), readings)


def check(unit, directory):
    return local.checked(unit, directory)
