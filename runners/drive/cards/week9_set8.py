"""Count-curve filler for reviewed daily feeling and event pairs.

DESIGN CHECK (2026-12-03). Lessons read: LESSONS sections 2-5 on calibration,
dependence, direction and support, also used by the parent diary atlas.
Gates, null/alternative/direction: under the null, without stable person
differences the two halves need not preserve ranks. Under the alternative,
planted personal slopes should repeat positively.
The positive control must recover them. Under either hypothesis, repeated days
from one person are dependent; half assignment stays tied to actual study day.
Verdict bands per arm, exhaustive: report supported repeats descriptively,
mark an undefined correction or insufficient data unavailable, and preserve
a failed control as a failed execution. The one-fifth floor restricts plain
fits to description. This curve alone supplies no directional verdict.
Sampling: exact day counts, without replacement per person, frozen random
draws and original calendar parity. A floor above one fifth makes plain fits
descriptive. Return only across-person summaries from the registered operator.
"""
from pathlib import Path

import numpy as np
import pandas as pd

from . import week9_atl4 as atlas, week9_local as local
from runners.stage14.common import read


COUNTS = (7, 14, 21, 30, 45, 60)
FEELINGS_0064 = ('afraid', 'angry', 'enthusiastic', 'inspired', 'interested', 'nervous', 'sad')
PARENT_FEELINGS_0072 = ('afraid', 'angry', 'balanced', 'cheerful', 'exhausted', 'happy', 'lively', 'relaxed', 'worried')
RETRY_UNIT = 'SET8-0064-interested-repair1-days-30'
PAIRS = {'0039': ('depressed', 'loneliness'), '0072': ('parent_sad', 'parenting_disagreements')}


def binding(unit):
    # A new review identity preserves the earlier admission stop after the archive registry changed.
    unit = unit.removesuffix('-registry2')
    source, count = unit.removeprefix('SET8-').rsplit('-days-', 1)
    k = int(count)
    if unit != f'SET8-{source}-days-{k}' or k not in COUNTS:
        raise ValueError('Unregistered day count')
    if source in PAIRS:
        return source, k, PAIRS[source]
    if unit == RETRY_UNIT:
        return '0064', k, ('interested', 'lonely')
    if source.startswith('0072-parent-'):
        feeling = source.removeprefix('0072-parent-')
        if feeling in PARENT_FEELINGS_0072 and k <= 21:
            return '0072', k, ('parent_'+feeling, 'parenting_disagreements')
        raise ValueError('Unregistered parent feeling or count')
    member, feeling = source.split('-')
    if member != '0064' or feeling not in FEELINGS_0064 or k > 33:
        raise ValueError('Unregistered diary, field or unsupported day count')
    return member, k, (feeling, 'lonely')


GROUP_DAYS = {'0056': (7, 14, 21, 30), '0072': (7, 14, 21)}


def group_fields(unit):
    _, _, member, token = unit.split('-', 3)
    counts = GROUP_DAYS[member]
    feeling = token.replace('-', '_')
    parent = local.bundle.gear.ROOT / (atlas.PREFIX + member)
    source_file = parent / 'execute_SUMMARY.json'
    cells = read(source_file)['readings']['cells']
    pairs = {}
    for key, result in sorted(cells.items()):
        y, x = key.split(' / ')
        if y != feeling or 'void' in result:
            continue
        if member == '0072' and y.startswith('parent_') and x == 'parenting_disagreements':
            continue  # Already assigned at every supported count.
        pairs[x] = result
    if not pairs:
        raise ValueError('No remaining bound pair for '+unit)
    return member, feeling, counts, pairs, source_file


def design(unit):
    from . import week9_set8_long
    if unit.startswith(week9_set8_long.PREFIX):
        return week9_set8_long.design(unit)
    if unit.startswith('SET8-grid-'):
        member, _, _, _, _ = group_fields(unit)
    else:
        member, _, _ = binding(unit)
    parent = atlas.PREFIX + member
    _, _, _, _, inventory, inputs, expected = atlas.source(parent)
    if inventory['clock'] != 'day' or inventory['median_days_per_observed_person'] < 14:
        raise ValueError('Registered day or duration no longer binds')
    if unit.startswith('SET8-grid-'):
        receipt = local.bundle.gear.ROOT / parent / 'COMPLETE.json'
        summary = receipt.with_name('execute_SUMMARY.json')
        inputs = [*inputs, summary, receipt]
        expected = {**expected, summary: read(receipt)['results'][summary.name]}
    return local.design('SET8', f'openESM {member}, class P', [*inputs, Path(atlas.__file__), Path(week9_set8_long.__file__)],
                        expected, 18000, 1.8, [atlas.REPLAY, parent])


def choose_days(groups, k, rng):
    return np.concatenate([rng.choice(indices, k, replace=False) for indices in groups])


def repeat_or_unavailable(operator, outcome, predictor, people, half, seed):
    try:
        return operator.run(outcome, predictor, people, half, B=2000, seed=seed)['repeat']
    except ZeroDivisionError as exc:
        frame = exc.__traceback__
        while frame.tb_next is not None:
            frame = frame.tb_next
        if frame.tb_frame.f_code is not operator._sb.__code__ or frame.tb_frame.f_locals.get('r') != -1:
            raise
        # The registered operator returned no estimates for this draw.
        return None


def fixture():
    from . import week9_set8_long
    binding_proof = week9_set8_long.fixture()
    groups = [np.arange(12), np.arange(12, 22)]
    picked = choose_days(groups, 7, np.random.default_rng(8))
    assert len(np.unique(picked)) == 14 and (picked < 12).sum() == 7
    assert np.array_equal(picked, choose_days(groups, 7, np.random.default_rng(8)))
    op = local.bundle.operator('person_slopes')
    people = np.repeat(np.arange(4), 8)
    half = np.tile(np.repeat([0, 1], 4), 4)
    predictor = np.tile([-1., 0., 1., 2.], 8)
    outcome = np.where(half == 0, people, -people) + predictor
    assert repeat_or_unavailable(op, outcome, predictor, people, half, 8) is None
    return {'long_diary_binding': binding_proof, 'day_sampling': True, 'singular_repeat_unavailable': True, 'slope_control': atlas.fixture()}


def sample_count(member, y, x, k, days, n_prompts, bounds, cell):
    groups = [g for g in days.groupby('id', sort=True).indices.values() if len(g) >= k]
    counts = dict(k=k, total_people_with_pair=days.id.nunique(), people_with_k=len(groups),
                  valid_days=len(days), complete_prompts=n_prompts)
    readings = {'full_diary_floor': cell['floor_share'], 'plain_description_only': cell['plain_description_only'],
                'draws': []}
    if len(groups) >= 3:
        op = local.bundle.operator('person_slopes')
        ids = pd.factorize(days.id)[0]
        half = days.day.to_numpy(dtype=int) % 2
        outcome = days[y].to_numpy(dtype=float)
        predictor = days[x].to_numpy(dtype=float) - np.mean(bounds)
        for draw in range(20):
            seed = int(member)*10000 + 100*k + draw
            ix = choose_days(groups, k, np.random.default_rng(seed))
            repeat = repeat_or_unavailable(op, outcome[ix], predictor[ix], ids[ix], half[ix], seed)
            if repeat is None:
                readings.setdefault('undefined_correction_draws', []).append(draw+1)
                repeat = {}
            readings['draws'].append({name: repeat.get(name) for name in ('level','dial','slope_0')})
        for name in ('level','dial','slope_0'):
            supported = [v[name]['repeat_sb'] for v in readings['draws'] if v[name] and v[name]['repeat_sb'] is not None]
            readings[name] = {'supported_draws': len(supported),
                              'median_repeat_sb': float(np.median(supported)) if supported else None}
    return counts, readings


def run(unit, directory, mode):
    from . import week9_set8_long
    if unit.startswith(week9_set8_long.PREFIX):
        return week9_set8_long.run(unit, directory, mode)
    grouped = unit.startswith('SET8-grid-')
    if grouped:
        member, y, ks, cells, _ = group_fields(unit)
    else:
        member, k, (y, x) = binding(unit)
        parent = local.bundle.gear.ROOT / (atlas.PREFIX + member)
        cells = {x: read(parent/'execute_SUMMARY.json')['readings']['cells'][y+' / '+x]}
        ks = (k,)
    _, fields, table, metadata, _, _, _ = atlas.source(atlas.PREFIX + member)
    selected = [y, *cells]
    if not set(selected).issubset(r['provider_field_code'] for r in fields):
        raise ValueError('Unregistered field')
    dictionary = {r['name']: r for r in read(metadata)['features']}
    frame = pd.read_csv(table, sep='\t', usecols=['id', 'day', *selected], dtype='string')
    frame = frame[frame.id.notna() & frame.id.str.strip().ne('')].copy()
    for field in [*selected, 'day']:
        low, high = (0, 9999) if field == 'day' else atlas.limits(member, dictionary[field])
        values = pd.to_numeric(frame[field], errors='coerce')
        frame[field] = values.where(values.between(low, high))
    frame = frame[frame.day.eq(frame.day.round()) & frame.day.notna()]
    grid = {}
    for x, cell in cells.items():
        paired = frame[['id','day',y,x]].dropna()
        days = paired.groupby(['id','day'], as_index=False, sort=True)[[y,x]].mean()
        grid[x] = {}
        for k in ks:
            counts, readings = sample_count(member, y, x, k, days, len(paired), atlas.limits(member,dictionary[x]), cell)
            grid[x][str(k)] = dict(counts=counts, readings=readings)
    if grouped:
        local.summary(directory, mode, dict(predictors=len(cells), day_counts=len(ks)), fixture(),
                      dict(member=member, feeling=y, pairs=grid))
    else:
        local.summary(directory, mode, counts, fixture(), readings)



def check(unit, directory):
    return local.checked(unit, directory)
