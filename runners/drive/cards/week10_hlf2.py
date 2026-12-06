"""Repeat each qualifying phone-game contrast in hash halves or with longer shuffles.

DESIGN CHECK (2026-12-06). Lessons read: LESSONS sections 3-5.
Under the null, within-play shuffled derivatives reproduce gains by chance.
Under the alternative, the registered gain clears the margin on all three bases.
Failure direction: a positive gain after breaking the pairing can falsely support the alternative. More than one tenth of shuffled fits meeting the rule voids the contrast.
A control count above one tenth indicates bias high. A gain with an upper bound below .002 misses the positive margin.
Verdict bands per arm, exhaustive: eligible gains use the parent met, missed or undecided rule;
unsupported halves are descriptive and excess shuffle successes are void.
"""
import hashlib
from pathlib import Path

import numpy as np

from . import week10_gen1 as base, week10_gen_rate as rate, week10_gear as gear
from runners.stage14.common import atomic, filehash, read


def parts(unit):
    family, parent, pair = unit.split("-")
    if family not in ("HLF2","NUL11") or parent!="GEN1" or pair not in ("combined","direct"):
        raise ValueError("Unregistered repeat")
    return family, pair


def design(unit):
    family, pair = parts(unit)
    spec = rate.design("GEN1-rate")
    spec["inputs"] += [Path(__file__), Path(rate.__file__)]
    spec.update(cap=38000 if family=="HLF2" else 65000,
                requires=["GEN1-"+("nested" if pair=="combined" else "direct"),"GEN1-rate"])
    return spec


def person_half(key):
    return hashlib.sha256(str(int(key)).encode("ascii")).digest()[0] % 2


def columns(arrays, other, pair, perm):
    core, first, second = arrays
    if pair=="direct":
        core, first, second = core[:,:,2:3], first[:,:,2:3], second[:,:,2:3]
        if other is not None:
            other = other[:,:,2:3]
    if other is not None:
        core = np.concatenate([core,other],axis=2)
    if perm is not None:
        first = np.take_along_axis(first,perm,axis=1)
        second = np.take_along_axis(second,perm,axis=1)
    full = np.concatenate([core,first,second],axis=2)
    return full.reshape(-1,full.shape[-1]), core.reshape(-1,core.shape[-1])


def fixture():
    evidence = rate.fixture()
    assert {person_half(i) for i in range(25)}=={0,1}
    a = np.arange(2*5*3).reshape(2,5,3)
    perm = np.array([list(reversed(range(5)))]*2)[:,:,None]
    for pair,k in (("direct",1),("combined",3)):
        full, main = columns((a,a+1,a+2),a+3,pair,perm)
        assert main.shape==(10,2*k) and full.shape==(10,4*k)
        assert np.array_equal(full[:,:2*k],main)
        assert np.array_equal(full[:,-k:],(a[:,::-1,-k:]+2).reshape(10,k))
    return dict(**evidence,paired_columns=True,hash_split=True)


def panel(directory, label, pair, plays, who, attempt, copies, fixed, parent_rate, parent_fixed):
    op = base.bundle.operator("model_compare")
    flatten = lambda x:x.reshape(-1,x.shape[-1])
    grid = [i/10 for i in range(1,10)]
    candidates = {}
    for value in grid:
        standard, y, _ = base.game.phone.history(plays,value)
        candidates[value] = flatten(standard[:,2:])
    y = y[:,2:]
    person, half = np.repeat(who,y.shape[1]), np.repeat(attempt%2,y.shape[1])
    pid, eligible, split, rng = rate.folds(person,half)
    draws = rng.integers(0,len(eligible),size=(2000,len(eligible)))
    selected = rate.choose_rate(candidates,y.ravel(),pid,half,split)
    del candidates
    rates = set(selected.values())
    features = {}
    for value in rates | {round(r/2,2) for r in rates} | {fixed}:
        series, _, _ = base.game.phone.history(plays,value)
        features[value] = base.features(series)
    pairkey = "both|standard" if pair=="combined" else "derivatives|level"
    pkey = "standard_plus_both|standard" if pair=="combined" else pairkey
    results = {}
    for model in ("fixed","selected_rate","two_rates"):
        def make(r, perm):
            extra = features[round(r/2,2)][0] if model=="two_rates" else None
            return columns(features[r],extra,pair,perm)
        def score(perm):
            if model=="fixed" or len(rates)==1:
                matrices = make(fixed if model=="fixed" else next(iter(rates)),perm)
                r = op.run(y.ravel(),matrices,person,half,names=["full","base"],B=2000,seed=39)
                if r["void"]:
                    raise ValueError("Unsupported resampled comparison")
                return r["diff"]["full|base"]
            def by_fold(h,f):
                full, core = make(selected[h,f],perm)
                return dict(both=full,standard=core,slope=core,derivatives=full,level=core)
            return rate.evaluate(y.ravel(),pid,half,split,eligible,draws,by_fold)["both|standard"]
        observed = score(None)
        if label=="all":
            old = (parent_fixed["panels"]["all"]["observed"]["diff"][pkey] if model=="fixed"
                   else parent_rate["panels"][model]["observed"]["diff"][pairkey])
            if not all(np.isclose(old[k],observed[k],rtol=1e-8,atol=1e-10) for k in ("diff","lo","hi")):
                raise ValueError("Parent estimate or interval did not reproduce")
        checkpoint = directory/(label+"-"+model+"-shuffles.json")
        c = read(checkpoint) if checkpoint.exists() else dict(done=0,met=0)
        for i in range(c["done"],copies):
            order = np.random.default_rng([41,1,i]).random(y.shape).argsort(axis=1)[:,:,None]
            c["met"] += int(base.decision(score(order))=="met")
            c["done"] = i+1
            atomic(checkpoint,c)
            if label=="all" and i==199:
                old = (parent_fixed["panels"]["all"]["shuffles"]["met"][pkey] if model=="fixed"
                       else parent_rate["panels"][model]["shuffles"]["met"][pairkey])
                if c["met"]!=old:
                    raise ValueError("Parent shuffled outcomes did not reproduce")
        reading = "void" if c["met"]>copies//10 else "descriptive" if len(eligible)<100 else base.decision(observed)
        results[model] = dict(observed=observed,reading=reading,shuffles=c)
    return dict(n_people=len(eligible),selected={f"{h}-{f}":v for (h,f),v in selected.items()},bases=results)


def run(unit, directory, mode):
    family,pair = parts(unit)
    if mode!="execute":
        raise ValueError(mode)
    base.bundle.operator("model_compare")
    plays, who, attempts, _ = base.game.source()
    parent_rate=read(gear.ROOT/"GEN1-rate/execute_SUMMARY.json")
    parent_fixed=read(gear.ROOT/("GEN1-nested" if pair=="combined" else "GEN1-direct")/"execute_SUMMARY.json")
    pkey="both|standard" if pair=="combined" else "derivatives|level"
    fixedkey="standard_plus_both|standard" if pair=="combined" else pkey
    if (parent_fixed["panels"]["all"]["readings"][fixedkey]!="met" or
        any(p["readings"][pkey]!="met" for p in parent_rate["panels"].values())):
        raise ValueError("Parent did not meet all three registered bases")
    groups = {"all": np.ones(len(who),dtype=bool)}
    if family=="HLF2":
        with np.load(base.game.phone.game.SRC/"task.npz",allow_pickle=False) as raw:
            keep, canonical, _ = base.game.phone.tr1.roster(raw)
            if not np.array_equal(who,canonical):
                raise ValueError("Raw player key does not bind")
            halves = np.array([person_half(i) for i in raw["person"][keep]])
        groups = {str(i):halves==i for i in (0,1)}
    summary={}
    for label,mask in groups.items():
        summary[label] = panel(directory,label,pair,plays[mask],who[mask],attempts[mask],
                               200 if family=="HLF2" else 2000,parent_fixed["rate"],parent_rate,parent_fixed)
    atomic(directory/"execute_SUMMARY.json",dict(unit=unit,groups=summary))


def check(unit,directory):
    path = directory/"execute_SUMMARY.json"
    s = read(path)
    family,_ = parts(unit)
    if s["unit"]!=unit or set(s["groups"])!=({"0","1"} if family=="HLF2" else {"all"}):
        raise ValueError("Group missing")
    for p in s["groups"].values():
        if set(p["bases"])!={"fixed","selected_rate","two_rates"} or any(
                x["shuffles"]["done"]!=(200 if family=="HLF2" else 2000) for x in p["bases"].values()):
            raise ValueError("Incomplete comparison")
    return {path.name:filehash(path)}
