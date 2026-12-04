"""Fit the supplied inverted model at one, two and four actual plays."""
import numpy as np
from . import week9_block2_game as game, week9_local as local
from .week9_local import checked as check


def design(unit):
    if unit not in ("SET3-game-actual-prefixes", "SET3-game-actual-prefixes-FM"):
        raise ValueError("Unknown SET3 unit")
    return game.design("SET3",145000,8.)


def prefixes(person, attempt, k):
    # A missing saved attempt cannot stand for an earlier play.
    match = (attempt >= 1) & (attempt <= k)
    n = np.bincount(person[match], minlength=int(person.max())+1)
    return match & (n[person] == k)


def fixture():
    q = game.fixture()
    np.testing.assert_array_equal(prefixes(np.array([0,0,1,1]),np.array([1,2,1,3]),2),[True,True,False,False])
    op = local.bundle.operator("settings_inv")
    if op.cannot_tell({"narrowing":{"dial":.8}}, "dial") or not op.cannot_tell({"narrowing":{"dial":.81}}, "dial"):
        raise ValueError("Narrowing boundary differs")
    return dict(q,complete_actual_prefix=True,narrowing_boundary=.8)


def run(unit, directory, mode):
    plays, who, attempts, counts = game.source()
    y, delta = game.increments(plays)
    scale = float(delta.std())
    if not scale > 0:
        raise ValueError("No surprise variation")
    controls = {"surprise_slope":game.control(y,delta),"pooled_surprise_sd":scale}
    op = local.bundle.operator("settings_inv")
    results = {}
    for k in (1,2,4):
        keep = prefixes(who,attempts,k)
        ratings = y[keep].ravel()
        people = np.repeat(who[keep],12)
        half = np.repeat(attempts[keep]%2,12)
        reset = np.tile(np.arange(12)==0,int(keep.sum()))
        floor = float((ratings==0).mean())
        kwargs = dict(half=half,reset=reset,scale=(0,100,1),B=2000,seed=39)
        counts[f"after_{k}"] = dict(people=len(np.unique(people)),plays=int(keep.sum()),
                                     ratings=ratings.size,roster_people_excluded=counts["people"]-len(np.unique(people)))
        for robust in ([False,True] if floor>.2 else [False]):
            fit = op.run(ratings,(delta[keep]/scale).reshape(-1,1),people,robust=robust,**kwargs)
            margins = {"dial":.5,"base":.7,"rho_bad":.7,"rho_good":.7}
            cannot = {}
            for setting in fit["settings"]:
                values = fit["per_person"][setting]["narrowing"]
                cannot[setting] = float(np.mean([op.cannot_tell({"narrowing":{setting:v}},setting) for v in values]))
            verdicts = {s:op.verdict(fit,s,bar=bar,narrow=.8) for s,bar in margins.items()}
            results[f"{k}_plays_{'censored' if robust else 'plain'}"] = dict(floor=floor,
                narrowing=fit["mean_narrowing"],cannot_tell_share=cannot,repeat=fit["repeat"],checks=verdicts,
                eligible_verdicts=[] if k==1 or (floor>.2 and not robust) else (["base","dial"] if k==4 else ["base"]),
                broadest_rate_scope="description",mean_ess=fit["mean_ess"])
    local.summary(directory,mode,counts,controls,results)
