"""Round 40 SEN1 sensitivity of the registered phone-game carry forms.

DESIGN CHECK (2026-12-04). Lessons read: LESSONS §§2–5, inherited from INV1.
Gates, null/alternative/direction: under the null, the distance form has no
gain above the alternative carries. Under the alternative its held-out gain
exceeds each competitor. Including later training plays can inflate a
positive gain. The constructed order check rejects that failure direction.
Verdict bands per arm, exhaustive: all three lower limits above zero meet,
any upper limit below zero misses, otherwise undecided. A failed control
or unsupported panel cannot score. The published base is fitted in every reading.
Train on earlier plays and predict the kth retained play, or refine the
registered grids. A constructed out-of-order history checks the cutoff.
Use the original joint bar. A missed, met or undecided variant describes
sensitivity and never replaces the parent. Respect the resource and cost floor.
"""
from pathlib import Path

import numpy as np

from . import week9_inv1 as game

UNITS = {f'SEN1-INV1-play{k}': k for k in range(2, 6)}
UNITS['SEN1-INV1-fine'] = None


def mask_for_play(who, attempts, k):
    if k is None:
        return np.ones(len(who), dtype=bool)
    _, inverse, counts = np.unique(who, return_inverse=True, return_counts=True)
    order = np.lexsort((attempts, inverse))
    if np.any((np.diff(inverse[order]) == 0) & (np.diff(attempts[order]) == 0)):
        raise ValueError('Ambiguous within-player play order')
    starts = np.cumsum(counts) - counts
    rank = np.empty(len(who), dtype=int)
    rank[order] = np.arange(len(who)) - starts[inverse[order]] + 1
    return (counts[inverse] >= k) & (rank <= k)


def refine(grids):
    return {key: sorted([*values, *((a+b)/2 for a,b in zip(values, values[1:]))])
            for key,values in grids.items()}


def fixture():
    mask = mask_for_play(np.array([2,1,1,2,1,3]),np.array([8,13,3,2,4,1]),2)
    assert mask.tolist() == [True,False,True,True,True,False]
    assert refine({'rho': [0.,.5,1.]}) == {'rho': [0.,.25,.5,.75,1.]}
    return dict(game.fixture(), ordinal_play_on_unsorted_histories=True, midpoint_grid=True)


def design(unit):
    if unit not in UNITS:
        raise ValueError('Unknown SEN1 phone reading')
    parent = game.design('INV1-forms')
    return game.common.design('Registered INV1 forms with the published base and one changed setting',
        [*parent['inputs'],Path(__file__),Path(game.__file__),Path(game.__file__).with_name('week9_inv1_variants.py')],
        parent['expected'],35000,12.,['carry_forms'],requires=['INV1-forms'])


def run(unit,directory,mode):
    plays,who,attempts,_ = game.source()
    k=UNITS[unit]
    keep=mask_for_play(who,attempts,k)
    selected=plays[keep]
    arrays,gamble=game.long_trials(selected,who[keep],attempts[keep])
    op=game.common.bundle.operator('carry_forms')
    result=op.run(*arrays,kappa=True,base='print',gamble=gamble,
                  grids=refine(op.GRIDS) if k is None else None,B=2000,seed=40,return_people=False)
    checks=fixture()
    counts=result['counts']
    if result.get('void'):
        reading={'disposition':result['void_reason']}
    else:
        checks['reward_histories']=game.base_check(op,selected[:256],result['base']['g0'])
        if not checks['reward_histories']['passed']:
            raise ValueError('Independent reward-history check failed')
        decisions={v:op.verdict(result,v) for v in game.COMPARISONS}
        decisions.update({f+'_beats_level':op.verdict(result,'form_beats_level',form=f) for f in game.FORMS})
        reading=dict(decisions=decisions,base=result['base'])
    game.common.finish(directory,counts,checks,reading)
