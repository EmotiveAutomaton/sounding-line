"""Within-player outcome shuffles for the registered individual-setting comparisons.

DESIGN CHECK (2026-12-04). Lessons read: LESSONS §§3–5.
Gates, null/alternative/direction: under the null the original settings need
not outperform a stranger's after mood ratings are shuffled. Under the alternative
their predictive advantage depends on their timing. Failure direction: mixing players would erase
differences in their average moods and inflate apparent timing evidence.
The constructed test rejects a cross-player shuffle. A positive advantage
above zero should disappear under a timing null, while a person-level offset
should survive. A failed original numerical comparison stops the run.
Verdict bands per arm, exhaustive: count met, missed and undecided with each
original bar and interval. Count an unsupported shuffle separately.
"""
from collections import Counter
from pathlib import Path

import numpy as np
from runners.stage14.common import atomic,read
from . import week9_inv1 as game, week9_phone_controls as controls

UNITS={f'NUL10-INV1-{kind}-within-player':'INV1-'+kind for kind in ('own','repeat')}


def design(unit):
    parent=UNITS[unit]
    info=game.design(parent)
    return game.common.design('Rutledge repeat plays, 200 within-player rating shuffles',
        [*info['inputs'],Path(__file__),Path(game.__file__),Path(controls.__file__),
         Path(game.__file__).with_name('week9_inv1_variants.py'),game.common.gear.ROOT/parent/'execute_SUMMARY.json'],
        info['expected'],28000,12.,['carry_forms'],requires=[parent])


def decisions(readings):
    result={}
    for cohort,arms in readings.items():
        for arm in ('with_base','without_base'):
            entry=arms.get(arm,{})
            for form,tests in entry.get('comparisons',{}).items():
                for test,v in tests.items():
                    result[' / '.join([cohort,arm,form,test])]=v
            for setting,v in entry.get('repeats',{}).items():
                result[' / '.join([cohort,arm,setting])]=v['decision']
    return result


def fixture():
    example={'2':{'with_base':{'comparisons':{'b':{'own':{'verdict':'met'}}}}}}
    assert decisions(example)=={'2 / with_base / b / own':{'verdict':'met'}}
    return dict(controls.fixture(), original_band_and_arm_preserved=True)


def run(unit,directory,mode):
    parent=UNITS[unit]
    plays,ids,attempts,counts=game.source()
    original=decisions(read(game.common.gear.ROOT/parent/'execute_SUMMARY.json')['readings'])
    checks,baseline=game.personal_readings(parent,plays,ids,attempts)
    if not original or decisions(baseline)!=original:
        raise ValueError('Original settings or intervals differ before shuffling')
    times=plays.shape[1]
    values=plays[:,:,9].copy().ravel()
    groups=controls.outcome_groups(np.repeat(ids,times),values)
    tallies={k:Counter() for k in original}
    rng=np.random.default_rng(40)
    for index in range(1,201):
        plays[:,:,9]=controls.permute(values,groups,rng).reshape(-1,times)
        _,draw=game.personal_readings(parent,plays,ids,attempts)
        votes=decisions(draw)
        for k in original:
            tallies[k][votes.get(k,{}).get('verdict','unsupported')]+=1
        atomic(directory/'SHUFFLE_PROGRESS.json',dict(completed_shuffles=index,target=200))
    outcomes={}
    for k,tally in tallies.items():
        assert sum(tally.values())==200
        decision=original[k]['verdict']
        outcomes[k]=dict(parent=decision,by_verdict=dict(tally),same_as_parent=tally[decision])
    game.common.finish(directory,dict(people=counts['people'],plays=len(plays),draws=200),
                       dict(fixture(),original_intervals_reproduced=True),dict(comparisons=outcomes))
