"""Shuffle the multineed FAD2 comparison without imposing a predicted direction.

DESIGN CHECK (2026-11-30). Lessons read: LESSONS §§2–5 on support and controls.
Gates, null/alternative/direction: under the null of equal fading rates the two-sided
difference should rarely clear zero. Under the alternative either sign can
clear zero. The failure direction is a false rate difference produced by
mixing people or days or accepting a rate whose current-day weight is undefined.
Keep the original current-day support gate and person-day clocks.
Verdict bands per arm, exhaustive: unsupported sides are void, an interval
crossing or touching zero is undecided, and either clear sign meets the
registered different-rates comparison. The shuffle frequency is descriptive.
"""
from collections import Counter
from pathlib import Path
import numpy as np
import pandas as pd
from . import week9_diaries as diary, week9_local as local

PARENTS = {"NUL9-FAD2-days-"+m:"FAD2-diary-"+m for m in ("0062","0063","0072")}


def design(unit):
    parent = PARENTS[unit]
    info = diary.design("FAD2",parent)
    return local.design("NUL9",info["source"],[*info["inputs"],Path(__file__),Path(diary.__file__)],
                        info["expected"],24000,info["peak"],[parent])


def decision(table):
    lo,hi = table["diff_rho_lo"], table["diff_rho_hi"]
    if table["void_a"] or table["void_b"] or not np.isfinite([lo,hi]).all():
        return "void"
    return "met" if lo > 0 or hi < 0 else "undecided"


def fixture():
    probe = dict(void_a=False,void_b=False,diff_rho_lo=-2.,diff_rho_hi=-1.)
    assert decision(probe) == decision(probe | dict(diff_rho_lo=1.,diff_rho_hi=2.)) == "met"
    assert decision(probe | dict(void_b=True)) == "void"
    assert decision(probe | dict(diff_rho_hi=0.)) == "undecided"
    return "both directions, exact boundary and missing support checked"


def run(unit,directory,mode):
    parent = PARENTS[unit]
    member = parent[-4:]
    previous = local.read(local.bundle.gear.ROOT/parent/"execute_SUMMARY.json")
    fields = diary.fields("FAD2",member)
    f,_ = diary.items.load(member,fields)
    daily = f.dropna(subset=["ordinal"]).groupby(["id","ordinal"])[fields].mean().reset_index()
    people = pd.factorize(daily.id)[0]
    days = daily.ordinal.to_numpy(int)
    needs = {}
    for family,items in diary.items.NEEDS[member].items():
        oriented = pd.concat([daily[k]*v for k,v in items.items()],axis=1).mean(axis=1,skipna=False)
        needs[family] = diary.shortfall(oriented,daily.id)
    y = daily[diary.items.SAD[member]].mean(axis=1,skipna=False).to_numpy()
    ref = diary.binding_control(y,needs["belonging"],people)
    np.testing.assert_allclose(ref,previous["control"]["concurrent_belonging_shortfall_sadness"])
    valid = pd.Series(np.flatnonzero(np.isfinite(y)))
    groups = [v.to_numpy() for _,v in valid.groupby(people[valid.to_numpy()],sort=False)]
    op = local.bundle.operator("tworates")
    want = previous["readings"]
    assert len(daily) == previous["counts"]["days"] and daily.id.nunique() == previous["counts"]["daily_people"]
    def evaluate(values,verify=False):
        decisions = {}
        for family in want:
            t = op.run(values,needs["belonging"],values,needs[family],people,days,
                       scale_min=diary.items.BOUNDS[member][0],seed=39)
            if verify:
                for field in ("diff_rho","diff_rho_lo","diff_rho_hi","void_a","void_b"):
                    np.testing.assert_allclose(t[field],want[family][field],rtol=1e-10,atol=1e-12)
            decisions[family] = decision(t)
        return decisions
    original = evaluate(y,True)
    tally = {k:Counter() for k in want}
    rng = np.random.default_rng(20261129)
    for _ in range(200):
        shuffled = y.copy()
        for ix in groups:
            shuffled[ix] = y[rng.permutation(ix)]
        for key,value in evaluate(shuffled).items():
            tally[key][value] += 1
    shares = {key:c["met"]/200 for key,c in tally.items()}
    local.summary(directory,mode,dict(previous["counts"],shuffles=200),dict(unshuffled=original),
                  dict(verdict_counts=tally,met_share=shares,flagged={k:v>.10 for k,v in shares.items()}))
