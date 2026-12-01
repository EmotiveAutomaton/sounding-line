"""Week 9 NUL9. Within-person shuffle controls for the registered band and mix readings."""
from collections import Counter
from pathlib import Path
from zipfile import ZipFile

import numpy as np
import pandas as pd

from . import week9_anx1 as anxiety, week9_dating as dating, week9_local as local, week9_nul9_more as more
from .week9_local import checked as check
from . import week9_shuffle_continuation as continuation
from . import week9_shuffle_fading as fading


PARENTS={"NUL9-BND1-dating":"BND1-dating","NUL9-ANX1-diary-0070":"ANX1-diary-0070"}


def design(unit):
    if unit in fading.PARENTS:
        return fading.design(unit)
    if unit in continuation.PARENTS:
        return continuation.design(unit)
    if unit in more.PARENTS:
        return more.design(unit)
    parent=PARENTS[unit]
    if parent.startswith("BND1"):
        info=dating.design("BND1",parent)
        module=dating
    else:
        info=anxiety.design(parent)
        module=anxiety
    files=[*info["inputs"],Path(module.__file__)]
    return local.design("NUL9",info["source"],files,info["expected"],24000,info["peak"],[parent])


def within(y, people, rng):
    # Permute observed outcomes only. Keep missingness and each person's marginal unchanged.
    values=np.asarray(y).copy()
    valid=np.flatnonzero(pd.notna(values))
    for indices in pd.Series(valid,index=people[valid]).groupby(level=0,sort=False):
        ix=indices[1].to_numpy()
        values[ix]=rng.permutation(values[ix])
    return values


def fixture():
    a=np.array([1.,2.,np.nan,8.,9.])
    people=np.array([0,0,0,1,1])
    shuffled=within(a,people,np.random.default_rng(39))
    assert np.isnan(shuffled[2])
    assert sorted(shuffled[:2])==[1,2] and sorted(shuffled[-2:])==[8,9]
    return dict(checks=["within-person only","missing positions fixed","same original marginal", more.fixture(),
                        continuation.fixture(), fading.fixture()])


def run(unit,directory,mode):
    if unit in fading.PARENTS:
        return fading.run(unit,directory,mode)
    if unit in continuation.PARENTS:
        return continuation.run(unit,directory,mode)
    if unit in more.PARENTS:
        return more.run(unit,directory,mode)
    parent=PARENTS[unit]
    if parent.startswith("BND1"):
        _,path,rec=dating.earlier.source()
        fields=["iid","pid","dec","attr","intel","amb","amb3_1"]
        with ZipFile(path) as archive, archive.open(rec["csv_member"]) as stream:
            frame=pd.read_csv(stream,encoding="latin1",usecols=fields).apply(pd.to_numeric,errors="raise")
        base=dating.earlier.consensus(frame.dropna(subset=["iid","pid"]))
        base=base.loc[base.dec.isin([0,1]) & base.amb3_1.between(1,10)].dropna(subset=["c_intel","c_amb","c_attr"])
        args=[base[k].to_numpy() for k in ["dec","iid","pid","c_intel","c_amb","c_attr","amb3_1"]]
        people=args[1]
        op=local.bundle.operator("band")
        def evaluate(y):
            result=op.run(y,*args[1:],seed=39)
            return {k:op.verdict(result,k,m=.03)["verdict"] for k in ("int_draws","band","inside")}
    else:
        frame,_=anxiety.items.load("0070",anxiety.FIELDS)
        args=[frame[k].to_numpy() for k in anxiety.FIELDS]
        people=frame.id.to_numpy()
        op=local.bundle.operator("mix")
        def evaluate(y):
            result=op.run(y,*args[1:],people,B=2000,seed=39)
            return {"mix":op.verdict(result,"mix",m=.01)["verdict"],
                    "fear_only":op.verdict(result,"fear_only")["verdict"]}
    base=local.read(local.bundle.gear.ROOT/parent/"execute_SUMMARY.json")
    original=evaluate(args[0])
    readings=base["readings"]
    previous=readings["decisions"] if parent.startswith("BND1") else readings
    if any(original[k]!=previous[k]["verdict"] for k in original):
        raise ValueError("Unshuffled decisions differ from the parent")
    rng=np.random.default_rng(20261129)
    counts={k:Counter() for k in original}
    for _ in range(200):
        result=evaluate(within(args[0],people,rng))
        for key,value in result.items():
            counts[key][value]+=1
    shares={k:c["met"]/200 for k,c in counts.items()}
    local.summary(directory,mode,dict(people=len(np.unique(people)),occasions=len(people),shuffles=200),
                  dict(unshuffled=original),dict(verdict_counts=counts,met_share=shares,
                  flagged={k:v>.10 for k,v in shares.items()}))
