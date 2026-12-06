"""CAL1. Apply the supplied set-point simulation at each diary's verified daily support.

DESIGN CHECK (2026-12-06). Lessons read: LESSONS sections 3-5. Under the null
there is no stable personal target. Under the alternative an increasing
personal share should improve prediction beyond a matched stranger. Failure
direction: frequent positive controls under a walk or a community-only world
qualify the real interpretation. Bands, exhaustive: take the first 4-in-5
crossing or record no margin. Inadequate daily support leaves the fit void.
"""
import csv
import os
from pathlib import Path
import shutil
import subprocess
import sys

import numpy as np
import pandas as pd
from runners.stage14.common import atomic, filehash, read
from . import week10_bundle as bundle, week9_set8_long as old

FIELDS={"0039":{"loneliness":(0,10),"left_out":(0,10),"depressed":(0,10),"covid_anxiety":(0,10)},
        "0040":{"affect":(1,16),"stressed":(1,5),"social_level":(1,5)}}


def source(member):
    root=old.atlas.week8_adm2.data_root()
    slug="openesm-"+member
    folder=root/"open"/slug
    source=folder/"SOURCE.json"
    registry=root/"_registry/REGISTRY.json"
    rights=root/"_registry/REPORTING_R48_INDEX.json"
    item,=[r for r in read(registry)["sources"] if r["slug"]==slug]
    terms,=[r for r in read(rights)["sources"] if r["slug"]==slug]
    if item["status"]!="held" or item["path"]!="open/"+slug or terms["r48_class"]!="P":
        raise ValueError("Unreviewed diary source")
    files={root/r["path"]:r["sha256"] for r in read(source)["local_files"]}
    table,=[p for p in files if p.name.endswith("_ts.tsv")]
    meta=folder/"DOCUMENTED_METADATA.json"
    if not {"id","day",*FIELDS[member]}<={r["name"] for r in read(meta)["features"]}:
        raise ValueError("Missing documented items")
    return table,files,[source,meta,registry,rights]


def member_of(unit):
    for member in FIELDS:
        if unit==f"SPM1-{member}-cal": return member
    raise ValueError(unit)


def design(unit):
    member=member_of(unit)
    table,pins,extra=source(member)
    bindings=bundle.materialize()
    for p in (bundle.BASE/"pf_setpoint.py",bundle.BASE/"ops/op_setpoint.py"):
        pins[p]=bindings[p]
    return dict(inputs=[*pins,*extra,Path(old.__file__)],expected=pins,operations=["execute"],
                cap=46000 if member=="0040" else 25000,peak=4.,source="Invented set-point calibration; count-only diary support "+member)


def shape(frame,member):
    frame=frame.dropna(subset=["id","day"]).copy()
    frame["day"]=pd.to_numeric(frame["day"],errors="coerce")
    frame=frame[frame["day"].notna() & (frame["day"]%1==0)]
    for field,(low,high) in FIELDS[member].items():
        x=pd.to_numeric(frame[field],errors="coerce")
        frame[field]=x.where(x.between(low,high))
    # The PAM images distinguish two valences. The within-quadrant image
    # numbers are not equally spaced affect intensities.
    if member=="0040":
        a=frame["affect"]
        frame["affect"]=(a>=9).astype(float).where(a.notna())
    days=frame.groupby(["id","day"])[list(FIELDS[member])].mean().dropna()
    n=days.groupby(level=0).size()
    eligible=n[n>=30]
    if len(eligible)<20: raise ValueError("Fewer than 20 people with three ten-day stretches")
    return int(len(eligible)),int(np.floor(eligible.median())),int(eligible.sum())


def adapt(text,w,days):
    replacements={"SHAPES = [(852, 150), (2000, 40)]":f"SHAPES = [({w}, {days})]",
        "enumerate([(852, 150), (300, 300)])":f"enumerate([({w}, {days})])",
        "blk != 10 or W != 2000":f"blk != 10 or W != {w}"}
    for before,after in replacements.items():
        if text.count(before)!=1: raise ValueError("Different registered shape selection")
        text=text.replace(before,after)
    return text


def fixture():
    from itertools import product
    frame=pd.DataFrame(product(range(22),range(40)),columns=["id","day"])
    for f in FIELDS["0040"]: frame[f]=2
    assert shape(frame,"0040")==(22,40,880)
    frame.loc[(frame["id"]==0)&(frame["day"]<20),"affect"]=99
    assert shape(frame,"0040")==(21,40,840)
    bundle.materialize()
    compile(adapt((bundle.BASE/"pf_setpoint.py").read_text("utf8"),21,40),"shape","exec")
    return dict(complete_day_support=True,three_stretch_floor=True,all_three_tables=True)


def run(unit,directory,mode):
    if mode!="execute": raise ValueError(mode)
    member=member_of(unit)
    table,_,_=source(member)
    frame=pd.read_csv(table,sep="\t",usecols=["id","day",*FIELDS[member]],low_memory=False)
    w,days,occasions=shape(frame,member)
    folder=directory/"calibration";(folder/"ops").mkdir(exist_ok=True,parents=True)
    program=folder/"pf_setpoint.py"
    source_program=bundle.BASE/"pf_setpoint.py"
    program.write_bytes(adapt(source_program.read_text("utf8"),w,days).encode())
    shutil.copyfile(bundle.BASE/"ops/op_setpoint.py",folder/"ops/op_setpoint.py")
    atomic(directory/"SOURCE_SHAPE.json",dict(writers=w,median_complete_days=days,complete_days=occasions,
          required_days=30,fields=list(FIELDS[member]),registered_sha256=filehash(source_program),adapted_sha256=filehash(program),
          condition="Self-esteem omitted: the released codebook names the EMA and does not establish daily administration." if member=="0040" else "All four registered items."))
    summary={}
    for part in ("main","match","drift"):
        outfile=folder/("pf_setpoint"+("" if part=="main" else "_"+part)+".txt")
        with (folder/(part+".log")).open("wb") as log:
            subprocess.run([sys.executable,"-B",str(program)],cwd=folder,check=True,stdout=log,stderr=log,
                          env={**os.environ,"PF_OUT":str(folder/"pf_setpoint.txt"),"PF_PART":part})
        with outfile.open(encoding="utf8") as f:
            rows=list(csv.DictReader((l for l in f if l.strip() and not l.startswith("#")),delimiter="\t"))
        if not rows or any(int(v["W"])!=w or int(v["n_i"])!=days for v in rows):
            raise ValueError("Output does not match actual roster")
        summary[part]=rows
    matched=summary["match"]
    margins={}
    for kind,metric in (("obs","med_oms"),("obc","med_omc")):
        accepted=[r for r in matched if r["world"]=="SETPOINT" and float(r[kind+"_met"])>=.8]
        first=min(accepted,key=lambda r:float(r["own_share"])) if accepted else None
        margins[kind]=None if first is None else dict(share=float(first["own_share"]),gain=float(first[metric]))
    atomic(directory/"execute_SUMMARY.json",dict(unit=unit,shape=read(directory/"SOURCE_SHAPE.json"),tables=summary,margins=margins))


def check(unit,directory):
    p=directory/"execute_SUMMARY.json"; s=read(p)
    if s["unit"]!=unit or set(s["tables"])!={"main","match","drift"}: raise ValueError("Incomplete calibration")
    return {p.name:filehash(p),"SOURCE_SHAPE.json":filehash(directory/"SOURCE_SHAPE.json")}
