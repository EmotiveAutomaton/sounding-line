"""Run the supplied within-building simulation for each thermal survey roster.

DESIGN CHECK (2026-12-06). Lessons read: LESSONS sections 3 to 5.
Under the null, flat and composition worlds should rarely meet the bend rule.
Under the alternative, steeper and duller planted slopes should be recovered.
Failure direction: a lower interval bound above zero in a composition world would falsely imply that sensitivity increases within buildings.
Recovery can also be low in small buildings. Keep each building's own vote count.
Verdict bands per arm, exhaustive: retain all supplied positive, missed, undecided and void rates.
"""
import csv
import importlib
import os
from pathlib import Path
import numpy as np
import pandas as pd
from runners.stage14.common import read,filehash,atomic
from . import week10_thm1 as parent


def design(unit):
    real=unit.removeprefix("CAL1-")
    if real not in parent.GROUPS or unit!="CAL1-"+real:
        raise ValueError(unit)
    spec=parent.design(real)
    pf=parent.bundle.BASE/"pf_sensor_gap.py"
    spec["expected"][pf]=parent.bundle.materialize()[pf]
    spec["inputs"].extend([pf,Path(parent.__file__)])
    spec.update(cap=30000,requires=[real],source="Invented votes with source building and response counts")
    return spec


def shape(frame,group):
    kept=frame.loc[frame.cooling_type.eq(group)] if group else frame
    return np.sort(kept.groupby("building_id").size().to_numpy(dtype=int))


def fixture():
    frame=pd.DataFrame(dict(building_id=[2,1,2,3,2],cooling_type=["A","N","A","A","A"]))
    assert shape(frame,"A").tolist()==[1,3] and shape(frame,None).tolist()==[1,1,3]
    return dict(building_counts_not_average=True,subset_reproduced=True)


def run(unit,directory,mode):
    if mode!="execute":
        raise ValueError(mode)
    real=unit.removeprefix("CAL1-")
    source=read(parent.gear.ROOT/real/"execute_SUMMARY.json")
    frame=parent.roster(pd.read_parquet(parent.SOURCE/"output/comfort.parquet",columns=["building_id","top","thermal_sensation","cooling_type"]))
    counts=shape(frame,parent.GROUPS[real])
    if (len(counts),int(counts.sum()))!=(source["source_buildings"],source["source_votes"]):
        raise ValueError("Constructed shape differs from the verified roster")
    parent.bundle.operator("sensor_gap")
    pf=importlib.import_module("pf_sensor_gap")
    out=directory/"calibration.tsv"
    fn,nb,n,env=pf.real_counts,pf.NB_R,pf.N_TOTAL,os.environ.get("PF_OUT")
    try:
        pf.real_counts=lambda:counts.copy()
        pf.NB_R,pf.N_TOTAL=len(counts),int(counts.sum())
        tmp=out.with_suffix(".tmp")
        os.environ["PF_OUT"]=str(tmp)
        pf.main_within()
        tmp.replace(out)
    finally:
        pf.real_counts,pf.NB_R,pf.N_TOTAL=fn,nb,n
        if env is None:
            os.environ.pop("PF_OUT",None)
        else:
            os.environ["PF_OUT"]=env
    with out.open(encoding="ascii",newline="") as stream:
        rows=list(csv.DictReader((s for s in stream if not s.startswith("#")),delimiter="\t"))
    if [r["world"] for r in rows]!=[k for k,_ in pf.W_WORLDS] or any(int(r["N_REP"])!=pf.N_REP_W for r in rows):
        raise ValueError("Incomplete made-world table")
    atomic(directory/"execute_SUMMARY.json",dict(unit=unit,source_buildings=len(counts),source_votes=int(counts.sum()),rows=rows))


def check(unit,directory):
    p=directory/"execute_SUMMARY.json"
    if read(p)["unit"]!=unit or len(read(p)["rows"])!=9:
        raise ValueError("Wrong thermal calibration")
    return {f.name:filehash(f) for f in (p,directory/"calibration.tsv")}
