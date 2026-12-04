"""Round 40 phone-game split and shuffled-outcome controls.

DESIGN CHECK (2026-12-04). Lessons read: LESSONS §§3–5 on statistics, models and infrastructure.
Gates, null/alternative/direction: under the null, shuffling observed
ratings within each player leaves her response levels intact and breaks their
timing. Under a carry alternative the original ordering can change the verdict.
Moving a missing rating or splitting a player's attempts changes the test.
Mixing people would bias the test against persistent personal levels.
Verdict bands per arm, exhaustive: three lower bounds above zero meet the joint
claim, any upper bound below zero misses it, and the other combinations are undecided.
Missing support and failed controls are filed separately.
"""
from collections import Counter
from hashlib import sha256
from pathlib import Path

import numpy as np
from runners.stage14.common import atomic, read
from . import week9_inv1 as game

SPLITS = {f'HLF1-INV1-{arm}-half{half}':(arm,half)
          for arm in ('forms','own') for half in (0,1)}
NULL = 'NUL10-INV1-forms-within-player'


def split_mask(ids,half):
    keys,inverse=np.unique(ids,return_inverse=True)
    sides=np.array([sha256(str(k).encode('utf8')).digest()[0]%2 for k in keys])
    return sides[inverse]==half


def outcome_groups(ids,ratings):
    # Trial arrays are grouped by player. Only observed rating positions may move.
    if np.any(ids[1:]<ids[:-1]):
        raise ValueError('Expected the registered player ordering')
    observed=np.flatnonzero(np.isfinite(ratings))
    return np.split(observed,1+np.flatnonzero(np.diff(ids[observed])!=0))


def permute(ratings,groups,rng):
    result=ratings.copy()
    for group in groups:
        result[group]=rng.permutation(ratings[group])
    return result


def fixture():
    ids=np.array([1,1,1,3,3,4,4]); values=np.array([3.,np.nan,7.,30.,50.,4.,6.])
    a,b=split_mask(ids,0),split_mask(ids,1)
    assert np.all(a^b) and not set(ids[a])&set(ids[b])
    assert set(ids[a])=={i for i in ids if int(sha256(str(i).encode()).hexdigest()[:2],16)%2==0}
    groups=outcome_groups(ids,values)
    y=permute(values,groups,np.random.default_rng(40))
    assert np.array_equal(np.isfinite(values),np.isfinite(y))
    assert all(np.array_equal(np.sort(values[g]),np.sort(y[g])) for g in groups)
    return dict(game.fixture(),source_id_partition=True,within_player_histogram_preserved=True,missing_ratings_fixed=True)


def design(unit):
    arm=SPLITS[unit][0] if unit in SPLITS else 'forms'
    if unit not in SPLITS and unit!=NULL:
        raise ValueError('Unregistered phone control')
    parent='INV1-'+arm
    info=game.design(parent)
    return game.common.design('Rutledge repeat plays, original player ID and registered trial clock',
        [*info['inputs'],Path(game.__file__),Path(game.__file__).with_name('week9_inv1_variants.py'),
         Path(__file__),game.common.gear.ROOT/parent/'execute_SUMMARY.json'],info['expected'],
        40000 if unit==NULL else 9000,12.,['carry_forms'],requires=[parent])


def decisions(op,arrays,gamble,plays,arm):
    fit=op.run(*arrays,kappa=True,base='print' if arm=='with_base' else None,
               gamble=gamble,B=2000,seed=40,return_people=False)
    if fit.get('void'):
        raise ValueError('Group fit unsupported: '+fit['void_reason'])
    compared={k:op.verdict(fit,k) for k in game.COMPARISONS}
    compared.update({f+'_beats_level':op.verdict(fit,'form_beats_level',form=f) for f in game.FORMS})
    if arm=='with_base':
        proof=game.base_check(op,plays[:256],fit['base']['g0'])
        if not proof['passed']:
            raise ValueError('Independent reward histories failed')
        compared.update({k:op.verdict(fit,k) for k in ('base_beats_level','r_beats_level')})
    return compared


def joint(d):
    votes=[d[k]['verdict'] for k in ('d_beats_b','d_beats_c','d_beats_e')]
    return 'met' if votes==['met']*3 else ('missed' if 'missed' in votes else 'undecided')


def run(unit,directory,mode):
    plays,people,attempts,_=game.source()
    op=game.common.bundle.operator('carry_forms')
    if unit in SPLITS:
        arm,half=SPLITS[unit]
        with np.load(game.phone.game.SRC/'task.npz',allow_pickle=False) as source:
            ix,compact,_=game.phone.tr1.roster(source)
            if not np.array_equal(compact,people):
                raise ValueError('Source-to-analysis roster differs')
            keep=split_mask(source['person'][ix],half)
        plays,people,attempts=plays[keep],people[keep],attempts[keep]
        counts=dict(people=len(np.unique(people)),plays=len(plays))
        if arm=='own':
            return game.personal('INV1-own',directory,plays,people,attempts,counts,with_base_only=True)
        arrays,gamble=game.long_trials(plays,people,attempts)
        d=decisions(op,arrays,gamble,plays,'with_base')
        return game.common.finish(directory,counts,fixture(),dict(decisions=d,registered_joint=joint(d)))
    if unit!=NULL:
        raise ValueError('Unknown phone control')
    arrays,gamble=game.long_trials(plays,people,attempts)
    parent=read(game.common.gear.ROOT/'INV1-forms/execute_SUMMARY.json')['readings']
    arms=('without_base','with_base')
    baseline={}
    for arm in arms:
        d=decisions(op,arrays,gamble,plays,arm)
        if d!=parent[arm]['decisions']:
            raise ValueError('Original intervals or verdicts differ before shuffle')
        baseline[arm]={k:v['verdict'] for k,v in d.items()}
    baseline['with_base']['registered_joint']=parent['registered_joint']
    groups=outcome_groups(arrays[0],arrays[-1])
    rng=np.random.default_rng(40)
    tallies={arm:{k:Counter() for k in baseline[arm]} for arm in arms}
    for draw in range(1,201):
        changed=(*arrays[:-1],permute(arrays[-1],groups,rng))
        for arm in arms:
            d=decisions(op,changed,gamble,plays,arm)
            for key,value in d.items():
                tallies[arm][key][value['verdict']]+=1
            if arm=='with_base':
                tallies[arm]['registered_joint'][joint(d)]+=1
        atomic(directory/'SHUFFLE_PROGRESS.json',dict(completed_shuffles=draw,target=200))
    results={arm:{k:dict(parent=baseline[arm][k],by_verdict=dict(counter),
                  same_as_parent=counter[baseline[arm][k]]) for k,counter in rows.items()}
             for arm,rows in tallies.items()}
    if any(sum(v.values())!=200 for arm in tallies.values() for v in arm.values()):
        raise ValueError('Incomplete shuffle accounting')
    game.common.finish(directory,dict(people=len(np.unique(people)),plays=len(plays),draws=200),
                       dict(fixture(),original_intervals_reproduced=True),results)
