"""Within-person shuffle reference for the published daily INV2 panels.

DESIGN CHECK (2026-12-04). Lessons §§2–5. Under the null a person's daily
outcomes are exchangeable across her observed days. Under the alternative
the original ordering can give a different verdict. Mixing people or moving
missing outcomes would change support. Fixed tests catch both. Each shuffle
uses the four original decision rules, including an interval crossing zero.
A shuffle count is descriptive and does not replace the registered verdict.
"""
from collections import Counter
from pathlib import Path

import numpy as np
from runners.stage14.common import read
from . import week9_r40 as common, week9_r40_diaries as diary

PARENTS = {f'NUL10-INV2-{member}-days{days}': (member, days)
           for member in ('0039', '0064', '0072') for days in (21, 14)}
KEYS = ('total_beats_mirror_literal', 'adapting_beats_mirror_literal',
        'total_beats_mirror', 'total_beats_adapting')


def design(unit):
    member, days = PARENTS[unit]
    parent = f'INV2-{member}-days{days}'
    original = diary.design('INV2', parent)
    return common.design('Within-person daily outcome shuffles of original INV2 fits',
        [*original['inputs'], Path(__file__), common.gear.ROOT/parent/'execute_SUMMARY.json'],
        original['expected'], 6800, 2.8, ['diary_forms'], requires=[parent])


def shuffle_indices(ids, values):
    return [np.flatnonzero((ids == person) & np.isfinite(values)) for person in np.unique(ids)]


def permute(values, groups, rng):
    permuted = values.copy()
    for group in groups:
        permuted[group] = rng.permutation(values[group])
    return permuted


def fixture():
    ids = np.array([2, 1, 2, 1, 2, 1, 3])
    values = np.array([20., 1., np.nan, 2., 24., 3., 95.])
    groups = shuffle_indices(ids, values)
    draw = permute(values, groups, np.random.default_rng(40))
    assert np.array_equal(np.isnan(draw), np.isnan(values))
    for group in groups:
        assert np.array_equal(np.sort(draw[group]), np.sort(values[group]))
    assert np.any(draw[np.isfinite(draw)] != values[np.isfinite(values)])
    return dict(diary.fixture(), within_person_levels_preserved=True, missing_days_fixed=True)


def run(unit, directory, mode):
    member, days = PARENTS[unit]
    parent = f'INV2-{member}-days{days}'
    original = read(common.gear.ROOT/parent/'execute_SUMMARY.json')['readings']
    frame = diary.frame_for(member, diary.fields('INV2', member))
    kept = diary.eligible(frame, days, True)
    kept['z'] = diary.shortfall(kept, diary.needs(member))
    kept['y'] = kept[diary.items.SAD[member][0]]
    panel = kept.groupby(['id','ordinal'], as_index=False)[['z','y']].mean()
    ids, order, z, y = (panel[k].to_numpy() for k in ('id','ordinal','z','y'))
    counts = dict(people=panel.id.nunique(), days=len(panel), draws=0)
    controls = fixture()
    if not len(y) or not np.any(np.isfinite(y) & np.isfinite(z)):
        if 'decisions' in original:
            raise ValueError('Empty original panel disagrees with the published fit')
        common.finish(directory, counts, controls, dict(disposition='No eligible paired days'))
        return
    op = common.bundle.operator('diary_forms')

    def evaluate(outcomes):
        fit = op.run(ids, order, z, outcomes, heldout_share=1/3, B=2000, seed=40)
        return {k:op.verdict(fit,k) for k in KEYS}

    baseline = evaluate(y)
    if baseline != original['decisions']:
        raise ValueError('Unshuffled decisions or intervals differ from the registered parent')
    controls['unshuffled_parent_matches'] = True
    groups = shuffle_indices(ids, y)
    rng = np.random.default_rng(40)
    frequencies = {k:Counter() for k in KEYS}
    for _ in range(200):
        for k,v in evaluate(permute(y, groups, rng)).items():
            frequencies[k][v['verdict']] += 1
    counts['draws'] = 200
    records = {}
    for k,outcomes in frequencies.items():
        assert sum(outcomes.values()) == counts['draws']
        verdict = baseline[k]['verdict']
        records[k] = dict(parent=verdict, same_as_parent=outcomes[verdict], by_verdict=dict(outcomes))
    common.finish(directory, counts, controls, dict(comparisons=records))
