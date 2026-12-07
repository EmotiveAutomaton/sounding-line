"""Ordered thermal fits on opposite sides of each building's shared neutral.

DESIGN CHECK (2026-12-07). Lessons read: LESSONS §§3–5; CONTROLS §1.
Under the null the far/near slope ratio is one on both sides. Under the
alternative a warm-side bend raises the warm ratio and leaves the cool ratio
near one. Mixing buildings or fitting a fresh neutral to each half could
increase apparent asymmetry. Estimate neutral from all usable votes in the
building before splitting and repeat this step on every shuffled copy.
Verdict bands are exhaustive: preserve the supplied within-building verdict
for steepening, dulling and equivalence, including invalid shuffle guards,
ambiguous intervals and the original 30-building floor.
"""
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.special import expit

from runners.stage14.common import atomic, filehash, read
from . import week10_thm1 as parent

SIDES = ("warm", "cool")
HINGE = 2.5


def design(unit):
    if unit not in {"THM1-sides", "NUL11-THM1-warm"}:
        raise ValueError(unit)
    info = parent.design("THM1-all")
    inputs = [*info["inputs"], Path(parent.__file__), parent.gear.AUTHORITY.with_name("THM1_SIDES_BINDING.md")]
    if unit == "NUL11-THM1-warm":
        folder = parent.gear.ROOT / "THM1-sides"
        result, terminal = folder / "execute_SUMMARY.json", folder / "COMPLETE.json"
        receipt = read(terminal)
        if not receipt["verified"] or receipt["results"][result.name] != filehash(result):
            raise ValueError("Parent thermal fit is unverified")
        if read(result)["arms"]["warm"]["decisions"]["duller_far"]["verdict"] != "met":
            raise ValueError("The warm-side control did not trigger")
        return dict(info, inputs=[*inputs, result, terminal], requires=["THM1-sides"])
    return dict(info, inputs=inputs, requires=["THM1-all"])


def fit_side(op, distance, vote, side):
    side_mask = distance > 0 if side == "warm" else distance < 0
    d, v = distance[side_mask], vote[side_mask]
    if len(d) < 50:
        return None, "under_50_votes"
    far = int((np.abs(d) > HINGE).sum())
    if min(far, len(d)-far) < 10:
        return None, "near_or_far_under_10"
    params = op._wfit_building(d, v, HINGE)
    if params is None or not np.isfinite(params).all():
        return None, "unidentified"
    if params[0] < .1:
        return None, "near_slope_below_floor"
    return (params[0],params[1],far,len(d)), "used"


def fits(op,groups,building,temp,vote,sides=SIDES):
    n=len(groups)
    neutral,_,use,low,outside=op._neutral(building,n,temp,vote)
    counts={s:dict(nonpositive_slope=int(low.sum()),neutral_outside_range=int(outside.sum()),
                   under_50_votes=0,near_or_far_under_10=0,unidentified=0,near_slope_below_floor=0,used=0)
            for s in sides}
    kept={s:[] for s in sides}
    for i in np.flatnonzero(use):
        idx=groups[i]
        distance=temp[idx]-neutral[i]
        for s in sides:
            params,reason=fit_side(op,distance,vote[idx],s)
            counts[s][reason]+=1
            if params is not None:
                kept[s].append(params)
    return {s:np.asarray(lst,dtype=float).reshape(-1,4) for s,lst in kept.items()},counts


def pool(op,rows):
    weights=op._capped(rows[:,2],.05)
    return float(weights@rows[:,1]/(weights@rows[:,0]))


def interval(op,rows,rng,B):
    dist=[pool(op,rows[rng.integers(0,len(rows),len(rows))]) for _ in range(B)]
    return np.percentile(dist,[2.5,97.5]).tolist()


def fixture():
    op=parent.bundle.operator("sensor_gap")
    d=np.repeat(np.r_[np.arange(-5,0,.25),np.arange(.25,5.01,.25)],600)
    eta=.48*d+.44*np.maximum(d-HINGE,0)
    cuts=np.linspace(-2.6,2.6,6)
    u=np.tile((np.arange(600)+.5)/600,len(d)//600)
    vote=(u[:,None]>expit(cuts[None,:]-eta[:,None])).sum(axis=1)-3
    c,reason=fit_side(op,d,vote,"cool")
    w,reason2=fit_side(op,d,vote,"warm")
    assert reason==reason2=="used"
    assert abs(c[1]/c[0])<.04 and w[1]/w[0]>.75
    assert fit_side(op,d[d>0],vote[d>0],"cool")[1]=="under_50_votes"
    assert np.isclose(pool(op,np.array([[.5,.2,20,50]]*40)),.4)
    return dict(planted_asymmetric_ordered_fit=True,no_support_excluded=True,pooled_ratio=True)


def run(unit,directory,mode):
    if unit not in {"THM1-sides","NUL11-THM1-warm"} or mode!="execute":
        raise ValueError(unit)
    df=parent.roster(pd.read_parquet(parent.SOURCE/"output/comfort.parquet",columns=["building_id","top","thermal_sensation"]))
    if (len(df),df.building_id.nunique()) != (38982,213):
        raise ValueError("Source roster differs")
    votes=np.round(df.thermal_sensation.to_numpy(float))
    temps=df.top.to_numpy(float)
    ok=np.isfinite(temps)&np.isfinite(votes)&(abs(votes)<=3)
    ids,bld=np.unique(df.building_id.to_numpy()[ok],return_inverse=True)
    keep=np.bincount(bld)[bld]>=50
    ids,bld=np.unique(bld[keep],return_inverse=True)
    temp,vote=temps[ok][keep],votes[ok][keep]
    groups=[np.flatnonzero(bld==i) for i in range(len(ids))]
    op=parent.bundle.operator("sensor_gap")
    extended = unit == "NUL11-THM1-warm"
    sides = ("warm",) if extended else SIDES
    copies = 2000 if extended else 200
    result,counts=fits(op,groups,bld,temp,vote,sides)
    rng=np.random.default_rng(41)
    sh={s:{"n_void":0,**{k:{"n":copies,"met":0} for k in op.KINDS}} for s in sides}
    arms={}
    for s,rows in result.items():
        fit={"pool":"within","m":.2,"counts":counts[s],"void":len(rows)<30}
        if fit["void"]:
            fit["void_reason"]="fewer than 30 buildings qualify on this side"
        else:
            est=pool(op,rows)
            lo,hi=interval(op,rows,rng,2000)
            fit.update(used_votes=int(rows[:,3].sum()),kappa_within=dict(est=est,lo=lo,hi=hi),
                       kappa_ratio_within=dict(est=1+est,lo=1+lo,hi=1+hi),kappa_within_median=float(np.median(rows[:,1]/rows[:,0])))
        arms[s]=fit
    for _ in range(copies):
        perm=vote.copy()
        for idx in groups:
            perm[idx]=rng.permutation(vote[idx])
        other,_=fits(op,groups,bld,temp,perm,sides)
        for s,rows in other.items():
            if len(rows)<30:
                sh[s]["n_void"]+=1
                continue
            val=pool(op,rows)
            boot=np.array([pool(op,rows[rng.integers(len(rows),size=len(rows))]) for _ in range(100)])
            if val>0 and (boot<=0).sum()<=2:
                sh[s]["steeper_far"]["met"]+=1
            if val<0 and (boot>=0).sum()<=2:
                sh[s]["duller_far"]["met"]+=1
    for s,fit in arms.items():
        fit["shuffles"]=sh[s]
        fit["decisions"]={k:op.verdict(fit,k,m=.2) for k in op.KINDS}
    atomic(directory/"execute_SUMMARY.json",dict(unit=unit,source_votes=len(df),source_buildings=int(df.building_id.nunique()),
           admitted_buildings=len(groups),admitted_votes=len(vote),hinge=HINGE,arms=arms))


def check(unit,directory):
    path=directory/"execute_SUMMARY.json"
    q=read(path)
    expected = {"warm"} if unit == "NUL11-THM1-warm" else set(SIDES)
    if q["unit"]!=unit or set(q["arms"])!=expected:
        raise ValueError("Missing side")
    for a in q["arms"].values():
        if sum(a["counts"].values())!=q["admitted_buildings"] or a["shuffles"]["steeper_far"]["n"]!=(2000 if unit == "NUL11-THM1-warm" else 200):
            raise ValueError("Side count differs from source support")
    return {path.name:filehash(path)}
