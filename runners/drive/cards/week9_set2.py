"""Week 9 person-specific slopes in the game and its registered player halves.

DESIGN CHECK (2026-12-04). Lessons §§3–5. Use the same source player for
every play and every panel in a half. Using a filtered row number would mix
the player halves and could yield higher apparent agreement. The original
setting bars and whole-player intervals determine met, missed or undecided.
Report unsupported comparisons separately and retain the minutes-long scope.
"""
from . import week9_phone as science
from . import week9_block2_game as next_game, week9_local as local
from . import week9_set2_null as null
from pathlib import Path
import numpy as np
from . import week9_phone_controls as split_controls

PARENT = 'SET2-phone-recovered-FM'
HALVES = {f'SET2-HLF1-player-half{i}':i for i in (0,1)}



def design(unit):
    if unit==null.UNIT:
        return null.design(design(PARENT),PARENT)

    if unit in HALVES:
        info = design(PARENT)
        record = local.bundle.gear.ROOT/PARENT/'execute_SUMMARY.json'
        return info|dict(requires=[PARENT],inputs=[*info['inputs'],Path(split_controls.__file__),record],
                         cap=1800)

    if unit in ("SET2-phone-recovered", "SET2-phone-recovered-FM"):
        info = science.design("SET2","SET2-phone")
        return info | {"requires":[],"inputs":[*info["inputs"],Path(next_game.__file__)]}
    return science.design("SET2", unit)


def selected(source_ids, half, compact):
    unique, expected = np.unique(source_ids,return_inverse=True)
    if not np.array_equal(expected,compact):
        raise ValueError('Original first-play or repeat-play player binding differs')
    return split_controls.split_mask(source_ids,half)


def fixture():
    proof = science.fixture()
    original = np.array([12,12,17,19,19])
    compact = np.array([0,0,1,2,2])
    keep = selected(original,0,compact)
    assert np.all(keep ^ selected(original,1,compact))
    # A different order and a subset in the first-play panel must retain assignment.
    first = np.array([19,12])
    np.testing.assert_array_equal(selected(first,0,np.array([1,0])),keep[[3,0]])
    try:
        selected(original,0,compact[::-1])
    except ValueError:
        pass
    else:
        raise AssertionError('Incorrect player binding accepted')
    return dict(proof,same_player_half_across_panels=True,shuffle=null.fixture())



def panels_for(unit):
    repeats,who,counter,counts = next_game.source()
    with np.load(science.game.SRC/"task.npz",allow_pickle=False) as data:
        eligible = data["first"]
        _,held = science.game.split(len(eligible))
        first = eligible[held]
        if unit in HALVES:
            side = HALVES[unit]
            first_ids = data['first_person'][held]
            if len(np.unique(first_ids))!=len(first):
                raise ValueError('Held first plays repeat a source player')
            first = first[split_controls.split_mask(first_ids,side)]
            roster_ix,compact,_ = science.tr1.roster(data)
            if not np.array_equal(who,compact):
                raise ValueError('Repeat-play roster differs')
            keep = selected(data['person'][roster_ix],side,who)
            repeats,who,counter = repeats[keep],who[keep],counter[keep]
            counts = dict(source_half=side,people=len(np.unique(who)),plays=len(repeats))

    enough = np.bincount(who)[who]>=4
    panels = [("heldout_first",first,np.arange(len(first)),None),("repeat",repeats,who,counter),
              ("four_or_more",repeats[enough],who[enough],counter[enough])]
    return counts,panels


def fit_panel(label,people,attempts,y,standard,signs):
    values={}
    half = np.tile(np.arange(12)%2,len(people)) if attempts is None else np.repeat(attempts%2,12)
    for name,x in [("surprise",standard[:,:,2:3]),("standard",standard),("gains_losses",signs)]:
        tests=[("pooled_vs_group",None,"pooled_slopes_beat_group",.5),("own_vs_stranger",None,"own_beats_stranger",.5)]
        if attempts is not None:
            tests.append(("level","level","repeats",.7))
        if label=="four_or_more":
            tests.append(("dial","dial","repeats",.5))
        if name=="gains_losses":
            tests.append(("gain_share_description","share_0","repeats",.5))
        out=local.slopes(y.ravel(),x.reshape(y.size,-1),np.repeat(people,12),half,tests)
        rep=out["repeat"].get("dial") or {}
        sb=rep.get("sb")
        out["sqrt_repeat_description"]=float(np.sqrt(sb)) if sb is not None and sb>=0 else None
        values[label+"_"+name]=out
    return values


def run(unit,directory,mode):
    if unit not in HALVES and unit not in (PARENT,"SET2-phone-recovered",null.UNIT):
        return science.run("SET2",unit,directory,mode)
    counts,panels=panels_for(unit)
    rate = science.read(science.RATE)["panels"]["all_players"]["development_rates"][0]
    if unit==null.UNIT:
        return null.run(directory,counts,panels,rate,fit_panel,PARENT)
    controls,values={},{}
    for label,plays,people,attempts in panels:
        standard,y,signs=science.history(plays,rate)
        controls[label]=next_game.control(y,standard[:,:,2])
        counts[label]=dict(people=len(np.unique(people)),plays=len(plays),ratings=y.size)
        values.update(fit_panel(label,people,attempts,y,standard,signs))
    local.summary(directory,mode,counts,controls,values)


def check(unit,directory):
    return null.common.check(unit,directory) if unit==null.UNIT else local.checked(unit,directory)
