"""Participant halves and extended trait-link shuffles for the met TRD1 verdicts.

DESIGN CHECK (2026-12-07). Lessons read: LESSONS sections 2 and 3.
Under the null a paired advantage should vanish when person-level trait scores
are permuted. Under the alternative it should survive the longer shuffle and
recur in both person halves. Failure direction: splitting prompts can give
one person to both halves. This can increase apparent replication because both
estimates share the same person. A hash of the original key precedes fitting.
For a positive directional claim, a contrast below the upper shuffle boundary
fails to separate the planned pairing from chance.
Verdict bands per arm, exhaustive: use the parent's supported direct-route
met, undecided or void decision and describe a half with fewer than 100 people.
"""
import hashlib
from pathlib import Path

import numpy as np
import pandas as pd

from runners.stage14.common import atomic, filehash, read
from . import week10_trd1 as base

PARENT = "TRD1-levels-routing1"
NAMES = {"diagonal":"diagonal", "extraversion":"pair_1", "neuroticism":"pair_3"}


def parts(unit):
    kind, row, contrast = unit.split("-")
    if kind not in ("HLF2", "NUL11") or row != "TRD1" or contrast not in NAMES:
        raise ValueError("Unregistered TRD1 check")
    return kind, contrast


def design(unit):
    kind, contrast = parts(unit)
    raw = base.GEAR.ROOT / PARENT
    summary, terminal = raw/"execute_SUMMARY.json", raw/"COMPLETE.json"
    receipt = read(terminal)
    if not receipt["verified"] or filehash(summary) != receipt["results"][summary.name]:
        raise ValueError("Unverified parent fit")
    met = {k for k,v in read(summary)["decisions"].items() if v["verdict"] == "met"}
    if met != set(NAMES.values()):
        raise ValueError("The commissioned checks differ from the parent decisions")
    if contrast == "diagonal":
        spec = base.design(PARENT)
        spec["inputs"] += [Path(base.__file__), summary, terminal]
        spec.update(cap=12000 if kind=="HLF2" else 24000, requires=[PARENT])
        return spec
    main = kind+"-TRD1-diagonal"
    review = base.GEAR.REPO/".agent-state/drive-20261205/week10/reviews"/(main+".json")
    return dict(inputs=[summary,terminal,review],expected={summary:receipt["results"][summary.name]},
                operations=["execute"],peak=.5,cap=180,requires=[main],
                source="Verified comparison from the shared TRD1 fit")


def half(key):
    return hashlib.sha256(str(key).encode("utf-8")).digest()[0] % 2


def fixture():
    mixed = ["a-1","001","sample:3","4","001","a-1"]
    buckets = [half(k) for k in mixed]
    assert set(buckets)=={0,1} and buckets[0]==buckets[-1] and buckets[1]==buckets[4]
    assert len(set(NAMES.values())) == 3
    return dict(whole_original_keys=True, selected_parent_verdicts=3)


def fit(frame, scores, n_shuffle):
    codes, ids = pd.factorize(frame.id, sort=True)
    x=frame[list(base.NEEDS)].to_numpy(float)
    op=base.bundle.operator("trait_need")
    result=op.run(x,codes,scores.loc[ids,base.PAIRED].to_numpy(),marks=x,pairing=(0,1,2,3),
                  k=8,direct=True,B=2000,n_perm=200,n_shuffle=n_shuffle,seed=41,
                  trait_names=base.PAIRED,need_names=base.NEEDS)
    direct=result["direct"]
    if direct is None or min(direct["n"])!=len(ids):
        raise ValueError("Incomplete direct-route population")
    direct_input=dict(result,void=len(ids)<10)
    out={}
    for label,key in NAMES.items():
        if key=="diagonal":
            quantities=[direct["contrast_all"+s] for s in ("","_lo","_hi","_band_lo","_band_hi")]
        else:
            i=int(key.split("_")[1])
            quantities=[direct["contrast"+s][i] for s in ("","_lo","_hi","_band_lo","_band_hi")]
        decision=op.verdict(direct_input,key,route="direct")["verdict"]
        if len(ids)<100 and decision!="void":
            decision="descriptive"
        out[label]=dict(estimate=quantities[0],lower=quantities[1],upper=quantities[2],
                        band=quantities[3:],shuffle=direct["shuffles"][key],verdict=decision,
                        people=len(ids),prompts=len(frame))
    return out


def run(unit,directory,mode):
    if mode!="execute":
        raise ValueError(mode)
    kind,contrast=parts(unit)
    if contrast!="diagonal":
        parent=base.GEAR.ROOT/(kind+"-TRD1-diagonal")
        path=parent/"execute_SUMMARY.json"
        terminal=read(parent/"COMPLETE.json")
        if not terminal["verified"] or filehash(path)!=terminal["results"][path.name]:
            raise ValueError("Shared fit has no verified result")
        shared=read(path)["all_contrasts"]
        result={arm:rows[contrast] for arm,rows in shared.items()}
        atomic(directory/"execute_SUMMARY.json",dict(unit=unit,arms=result,shared_sha256=filehash(path)))
        return
    b,d,_=base.sources()
    static=pd.read_csv(b,usecols=["id_for_merging",*base.BASELINE],dtype={"id_for_merging":str})
    scores=base.traits(static.set_index("id_for_merging"))
    prompts=pd.read_csv(d,sep="\t",usecols=["id","interaction",*base.RATINGS],dtype={"id":str},low_memory=False)
    ratings=base.marks(prompts).assign(id=prompts.id).dropna()
    ratings=ratings.loc[ratings.id.isin(scores[base.PAIRED].dropna().index)]
    original=read(base.GEAR.ROOT/PARENT/"execute_SUMMARY.json")
    if (ratings.id.nunique(),len(ratings))!=(original["people"],original["complete_prompts"]):
        raise ValueError("The input roster differs from the original")
    if kind=="HLF2":
        codes=ratings.id.map({key:half(key) for key in ratings.id.unique()})
        shared={str(k):fit(ratings.loc[codes.eq(k)],scores,200) for k in (0,1)}
    else:
        shared={"all":fit(ratings,scores,2000)}
    atomic(directory/"execute_SUMMARY.json",dict(unit=unit,arms={k:v[contrast] for k,v in shared.items()},all_contrasts=shared))


def check(unit,directory):
    path=directory/"execute_SUMMARY.json"
    result=read(path)
    kind,_=parts(unit)
    if result["unit"]!=unit or set(result["arms"])!=({"0","1"} if kind=="HLF2" else {"all"}):
        raise ValueError("Missing check arms")
    for arm in result["arms"].values():
        if arm["shuffle"]["n"]!=(200 if kind=="HLF2" else 2000) or arm["people"]<=0:
            raise ValueError("Unverified shuffle population")
    return {path.name:filehash(path)}
