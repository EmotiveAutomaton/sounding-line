"""The three registered play-order and frequency readings after an eligible group fit.

DESIGN CHECK (2026-12-04). Lessons read: LESSONS §§3–5, inherited from INV1.
Under the null, none of the forms has a positive expected held-out gain
over level. Under the alternative, at least one carry improves prediction
and its interval clears zero. If no carry beats the level in either
parent fit, the packet drops these variants. At least one positive gain opens
them. A swapped first and last play would test recency in the wrong direction.
Disjoint whole-player bands and the original independent reward histories are
checked before interpreting a variant. Verdict bands per arm, exhaustive:
all three lower bounds above zero meet, any upper bound below zero misses,
all other cases are undecided. A failed control or empty band is unscored.
"""
from pathlib import Path

import numpy as np

from runners.stage14.common import read
from . import week9_inv1 as game

UNITS = ('INV1-first', 'INV1-four', 'INV1-bands')


def panels(unit, who, attempts):
    people, inv, sizes = np.unique(who, return_inverse=True, return_counts=True)
    count = sizes[inv]
    if unit == 'INV1-first':
        return [('first held out', np.ones(len(who), dtype=bool), -np.asarray(attempts, dtype=float))]
    if unit == 'INV1-four':
        return [('4+ plays', count >= 4, attempts)]
    if unit == 'INV1-bands':
        return [(label, (count >= low) & (count <= high), attempts)
                for label, low, high in [('2', 2, 2), ('3', 3, 3), ('4-5', 4, 5), ('6-7', 6, 7), ('8+', 8, np.inf)]]
    raise ValueError('Unknown play-order or count variant')


def design(unit):
    if unit not in UNITS:
        raise ValueError('Unregistered phone variant')
    parent = game.common.gear.ROOT / 'INV1-forms' / 'execute_SUMMARY.json'
    result = read(parent)['readings']
    if not any(result[arm].get('decisions', {}).get(form+'_beats_level', {}).get('verdict') == 'met'
               for arm in ('with_base', 'without_base') for form in game.FORMS):
        raise ValueError('The registered branch dropped the phone variants')
    info = game.phone.design('SET2', 'SET2-phone')
    return game.common.design('Rutledge whole repeat plays, fixed order or frequency bands',
                              [*info['inputs'], Path(game.phone.__file__), Path(__file__), parent],
                              info['expected'], 35000, 12., ['carry_forms'], requires=['INV1-forms'])


def panel_fixture():
    who = np.repeat(np.arange(5), [2, 3, 5, 7, 9])
    tries = np.concatenate([np.arange(n) for n in (2, 3, 5, 7, 9)])
    assert [m.sum() for _, m, _ in panels('INV1-bands', who, tries)] == [2, 3, 5, 7, 9]
    assert np.argmax(panels('INV1-first', who, tries)[0][2][:2]) == 0
    assert panels('INV1-four', who, tries)[0][1].sum() == 21
    return dict(whole_players_partitioned=True, first_play_held_out_by_reversal=True)


def run(unit, directory):
    op = game.common.bundle.operator('carry_forms')
    plays, who, attempts, counts = game.source()
    out = {}
    checks = game.fixture()
    for label, mask, order in panels(unit, who, attempts):
        cohort = {}
        out[label] = cohort
        subset = plays[mask]
        if not len(subset):
            cohort['disposition'] = 'No eligible players'
            continue
        arrays, gamble = game.long_trials(subset, who[mask], order[mask])
        for name, base in [('with_base', 'print'), ('without_base', None)]:
            r = op.run(*arrays, kappa=True, base=base, gamble=gamble, B=2000, seed=40, return_people=False)
            if r.get('void'):
                cohort[name] = dict(counts=r['counts'], disposition=r['void_reason'])
                continue
            if base:
                test = game.base_check(op, subset[:256], r['base']['g0'])
                checks[label+' / reward histories'] = test
                if not test['passed']:
                    cohort[name] = dict(counts=r['counts'], disposition='Reward-history control failed')
                    continue
            decisions = {f+'_beats_level':op.verdict(r,'form_beats_level',form=f) for f in game.FORMS}
            decisions.update({k:op.verdict(r,k) for k in game.COMPARISONS})
            if base:
                decisions.update({k:op.verdict(r,k) for k in ('base_beats_level','r_beats_level')})
            cohort[name] = dict(counts=r['counts'], decisions=decisions, base=r.get('base'))
    game.common.finish(directory, counts, checks, out)
