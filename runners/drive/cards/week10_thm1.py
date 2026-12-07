"""Fit the registered within-building thermal sensitivity comparisons.

DESIGN CHECK (2026-12-06). Lessons read: LESSONS sections 3 to 5.
Under the null a constant slope should rarely pass the steeper or duller rule.
Under the alternative a real bend should have its interval away from zero in the planted direction.
Failure direction: an upper bound below zero could reflect compression of the raw seven-point scale.
Mixing different buildings can instead bias the estimate upward. Use the ordered within-building fit.
Verdict bands per arm, exhaustive: met, missed, undecided or void under the supplied operator.
"""
from pathlib import Path
import numpy as np
import pandas as pd
from runners.stage14.common import atomic, filehash, read
from . import week10_bundle as bundle, week10_gear as gear

GROUPS={"THM1-all":None, "THM1-conditioned":"air conditioned", "THM1-ventilated":"naturally ventilated"}
HINGES={"SEN2-THM1-hinge2":2., "SEN2-THM1-hinge3":3.}
SOURCE=gear.ROOT.parent/"drive-week5-20261107/SP-source"


def design(unit):
    if unit not in GROUPS and unit not in HINGES:
        raise ValueError(unit)
    receipt=SOURCE/"COMPLETE.json"
    data=SOURCE/"output/comfort.parquet"
    op=bundle.BASE/"ops/op_sensor_gap.py"
    pins={data:read(receipt)["outputs"]["output/comfort.parquet"],op:bundle.materialize()[op]}
    return dict(inputs=[*pins,receipt,Path(bundle.__file__)], expected=pins,operations=["execute"],
                requires=["THM1-all"] if unit in HINGES else [],cap=20000,peak=3.,
                source="ASHRAE Global Thermal Comfort Database II, SP3 building and vote projection")


def roster(frame):
    used=frame.dropna(subset=["building_id","top","thermal_sensation"])
    return used.loc[used.groupby("building_id").top.transform("size")>=30]


def fixture():
    f=pd.DataFrame({"building_id":[1]*30+[2]*29+[3]*30,"top":[21.]*88+[float("nan")],"thermal_sensation":0})
    keep=roster(f)
    assert len(keep)==30 and keep.building_id.unique().tolist()==[1]
    op=bundle.operator("sensor_gap")
    x=op.run(np.arange(80),np.zeros(80),np.zeros(80),pool="within",m=.2,B=2,n_shuffle=1)
    assert x["void"] and op.verdict(x,"steeper_far")["verdict"]=="void"
    return dict(minimum_source_roster=30,missing_temperature_dropped=True,small_operator_roster_void=True)


def run(unit,directory,mode):
    if mode!="execute":
        raise ValueError(mode)
    cols=["building_id","top","thermal_sensation","cooling_type"]
    frame=roster(pd.read_parquet(SOURCE/"output/comfort.parquet",columns=cols))
    if (len(frame),frame.building_id.nunique())!=(38982,213):
        raise ValueError("SP3 building or vote roster differs")
    group=GROUPS.get(unit)
    if group is not None:
        frame=frame.loc[frame.cooling_type.eq(group)]
    op=bundle.operator("sensor_gap")
    ids=pd.factorize(frame.building_id,sort=True)[0]
    hinge=HINGES.get(unit,2.5)
    fit=op.run(ids,frame.top.to_numpy(),frame.thermal_sensation.to_numpy(),pool="within",m=.2,
               hinge=hinge,B=2000,n_shuffle=200,seed=41)
    decisions={k:op.verdict(fit,k,m=.2) for k in ("steeper_far","duller_far")}
    fit.pop("tn",None)
    atomic(directory/"execute_SUMMARY.json",dict(unit=unit,group=group or "all",hinge=hinge,
           source_buildings=int(frame.building_id.nunique()),source_votes=len(frame),
           fractional_votes_rounded=int(frame.thermal_sensation.mod(1).ne(0).sum()),result=fit,decisions=decisions))


def check(unit,directory):
    path=directory/"execute_SUMMARY.json"
    q=read(path)
    if q["unit"]!=unit or q["hinge"]!=HINGES.get(unit,2.5) or "tn" in q["result"] or q["result"]["pool"]!="within":
        raise ValueError("Thermal result differs from its registered definition")
    if not q["result"]["void"] and q["result"]["shuffles"]["steeper_far"]["n"]!=200:
        raise ValueError("Incomplete within-building shuffle check")
    return {path.name:filehash(path)}
