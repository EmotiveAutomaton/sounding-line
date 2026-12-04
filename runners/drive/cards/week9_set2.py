"""Week 9 SET2 entry; see the registered row design."""
from . import week9_phone as science
from . import week9_block2_game as next_game, week9_local as local
from .week9_local import checked as check
from pathlib import Path
import numpy as np


def design(unit):
    if unit in ("SET2-phone-recovered", "SET2-phone-recovered-FM"):
        info = science.design("SET2","SET2-phone")
        return info | {"requires":[],"inputs":[*info["inputs"],Path(next_game.__file__)]}
    return science.design("SET2", unit)


fixture = science.fixture


def run(unit, directory, mode):
    if unit not in ("SET2-phone-recovered", "SET2-phone-recovered-FM"):
        return science.run("SET2", unit, directory, mode)
    repeats,who,counter,counts = next_game.source()
    with np.load(science.game.SRC/"task.npz",allow_pickle=False) as data:
        eligible = data["first"]
        _,held = science.game.split(len(eligible))
        first = eligible[held]
    enough = np.bincount(who)[who]>=4
    panels = [("heldout_first",first,np.arange(len(first)),None),("repeat",repeats,who,counter),
              ("four_or_more",repeats[enough],who[enough],counter[enough])]
    rate = science.read(science.RATE)["panels"]["all_players"]["development_rates"][0]
    controls,values = {},{}
    for label,plays,people,attempts in panels:
        standard,y,signs = science.history(plays,rate)
        controls[label] = next_game.control(y,standard[:,:,2])
        counts[label] = dict(people=len(np.unique(people)),plays=len(plays),ratings=y.size)
        half = np.tile(np.arange(12)%2,len(plays)) if attempts is None else np.repeat(attempts%2,12)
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
    local.summary(directory,mode,counts,controls,values)
