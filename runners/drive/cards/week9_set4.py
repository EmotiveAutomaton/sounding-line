"""Held-out comparison of three forward models; the development rate stays frozen."""
import numpy as np
from . import week9_block2_game as game, week9_local as local, week9_replay
from runners.stage14.common import read

REPLAY = "SET4-model-compare-replay"
UNIT = "SET4-game-model-comparison"


def design(unit):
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
    return dict(proof,derivatives_reset_between_plays=True,common_heldout_rows=True)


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
    op = local.bundle.operator("model_compare")
    result = op.run(yflat,blocks,people,half,names=names,B=2000,seed=39)
    comparison = {a+" over "+b:op.verdict(result,a,b) for a,b in [("standard","level"),("derivatives","standard")]}
    repeat = local.slopes(yflat,blocks[-1],people,half,[("second_difference","slope_2","repeats",.5)])
    counts.update(ratings=yflat.size,common_derivative_rows=int(np.isfinite(derived[:,:,2]).sum()))
    local.summary(directory,mode,counts,{"group_surprise_slope":game.control(y,level)},
                  dict(model_scores=result,predictions=comparison,personal_slopes=repeat))


def check(unit,directory):
    return week9_replay.check(unit,directory) if unit==REPLAY else local.checked(unit,directory)
