"""Held-out comparison of three forward models; the development rate stays frozen."""
import numpy as np
from . import week9_block2_game as game, week9_local as local, week9_replay
from runners.stage14.common import atomic, read
from collections import Counter
from pathlib import Path
from . import week9_r40 as common, week9_phone_controls as shuffles

REPLAY = "SET4-model-compare-replay"
UNIT = "SET4-game-model-comparison"
NULL = "SET4-NUL10-within-player"


def design(unit):
    if unit == NULL:
        parent = UNIT+'-FM'
        info = design(parent)
        return common.design('Original repeat-play rating and reward histories',
            [*info['inputs'], Path(shuffles.__file__), common.gear.ROOT/parent/'execute_SUMMARY.json'],
            info['expected'], 27000, 7., requires=[parent,REPLAY])
    if unit == REPLAY:
        return game.replay_design("SET4",6000)
    if unit not in (UNIT, UNIT+"-FM"):
        raise ValueError("Unknown SET4 unit")
    return game.design("SET4",52000,5.,[REPLAY])


def differences(level):
    first = np.diff(level,axis=1,prepend=np.nan)
    second = np.diff(first,axis=1,prepend=np.nan)
    return np.stack([level,first,second],axis=2)


def fixture():
    proof = game.fixture()
    x = differences(np.array([[1.,3.,8.],[10.,10.,11.]]))
    np.testing.assert_array_equal(x[:,2,:],[[8.,5.,3.],[11.,1.,1.]])
    assert np.isnan(x[:,:2,2]).all()
    return dict(proof,shuffle_fixture=shuffles.fixture(),derivatives_reset_between_plays=True,common_heldout_rows=True)


def evaluate(yflat,blocks,people,half,names):
    op = local.bundle.operator("model_compare")
    result = op.run(yflat,blocks,people,half,names=names,B=2000,seed=39)
    comparison = {a+" over "+b:op.verdict(result,a,b) for a,b in [("standard","level"),("derivatives","standard")]}
    repeat = local.slopes(yflat,blocks[-1],people,half,[("second_difference","slope_2","repeats",.5)])
    return result,comparison,repeat


def run(unit,directory,mode):
    if unit == REPLAY:
        return game.replay("model_compare",directory,mode)
    plays,who,attempts,counts = game.source()
    rate = read(game.phone.RATE)["panels"]["all_players"]["development_rates"][0]
    std,y,_ = game.phone.history(plays,rate)
    level = std[:,:,2]
    derived = differences(level)
    half = np.repeat(attempts%2,12)
    people = np.repeat(who,12)
    yflat = y.ravel()
    names = ["level","standard","derivatives"]
    blocks = [level.reshape(-1,1),std.reshape(-1,3),derived.reshape(-1,3)]
    predictions = evaluate(yflat,blocks,people,half,names)
    result,comparison,repeat = predictions
    if unit == NULL:
        truth = read(common.gear.ROOT/(UNIT+'-FM')/'execute_SUMMARY.json')['readings']
        observed = dict(comparison, **repeat['decisions'])
        if observed != dict(truth['predictions'], **truth['personal_slopes']['decisions']):
            raise ValueError('Unshuffled model decisions or intervals differ')
        groups = shuffles.outcome_groups(people,yflat)
        tally = {name:Counter() for name in observed}
        rng = np.random.default_rng(40)
        for index in range(1,201):
            permuted = shuffles.permute(yflat,groups,rng)
            _,votes,settings = evaluate(permuted,blocks,people,half,names)
            votes = dict(votes, **settings['decisions'])
            for key in observed:
                tally[key][votes[key]['verdict']]+=1
            atomic(directory/'SHUFFLE_PROGRESS.json',dict(completed_shuffles=index,target=200))
        comparisons={}
        for key,v in tally.items():
            assert sum(v.values())==200
            decision=observed[key]['verdict']
            comparisons[key]=dict(parent=decision,by_verdict=dict(v),same_as_parent=v[decision])
        return common.finish(directory,dict(people=len(np.unique(who)),plays=len(plays),draws=200),
                  dict(fixture(),original_decisions_reproduced=True,group_surprise_slope=game.control(y,level)),
                  dict(comparisons=comparisons))
    counts.update(ratings=yflat.size,common_derivative_rows=int(np.isfinite(derived[:,:,2]).sum()))
    local.summary(directory,mode,counts,{"group_surprise_slope":game.control(y,level)},
                  dict(model_scores=result,predictions=comparison,personal_slopes=repeat))


def check(unit,directory):
    if unit==NULL:
        return common.check(unit,directory)
    return week9_replay.check(unit,directory) if unit==REPLAY else local.checked(unit,directory)
