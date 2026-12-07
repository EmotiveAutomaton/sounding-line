"""Use registered need and feeling items from diary 0060 on joint answered prompts.

DESIGN CHECK (2026-12-07). Lessons read: LESSONS §§2,3,5.
Under the null the earlier window has no greater predictive value. Under the
alternative its held-out gain exceeds its mirror at the registered margin.
Using a binary zero as missing would increase the estimated frequency of
loneliness. Distinguish the provider's binary and five-step scales, require
both items at the same prompt and exclude the outcome identical to the need.
Verdict bands are exhaustive under the supplied PID operator, including a
void fit with no matched windows and descriptive results under 100 people.
"""
from pathlib import Path

import numpy as np
import pandas as pd
from runners.stage14.common import atomic, read, filehash
from . import week10_lat1 as other

UNIT="LAT1-0060"


def source():
    table,_,inputs,pins=other.diary.binding("0060",["sad","lonely"])
    book=other.INVENTORY/"execute_INVENTORY.json"
    t=read(other.INVENTORY/"COMPLETE.json")
    if not t["verified"] or set(t["results"].values())!={filehash(book)}:
        raise ValueError("Inventory mismatch")
    entry=read(book)["0060"]
    meta=next(path for path in inputs if path.name=="DOCUMENTED_METADATA.json")
    if filehash(meta)!=entry["dictionary_sha256"] or pins[table]!=entry["table_sha256"] or entry["clock"]!="day" or entry["unorderable_records"]!=0:
        raise ValueError("Source, day or dictionary differs")
    need=[f["field"] for f in entry["fields"] if any(role=="need" for role,_ in f["registered_roles"])]
    labels=sorted(f["field"] for f in entry["fields"] if any(role=="feeling" for role,_ in f["registered_roles"]) and f["field"] not in need)
    if need!=["lonely"] or len(labels)!=15:
        raise ValueError("Registered role census differs")
    columns={f["name"]:f for f in read(meta)["features"]}
    bounds={}
    for name in [*need,*labels]:
        field=columns[name]
        if field["assessment_type"]!="ESM":
            raise ValueError("Unsupported assessment type")
        coding=field["coding"].lower()
        if field["variable_type"]=="rating_scale" and "1 to 5" in coding:
            bounds[name]=(1,5)
        elif field["variable_type"]=="binary" and "0 = did not occur" in coding and "1 = occurred" in coding:
            bounds[name]=(0,1)
        else:
            raise ValueError("Undocumented coding for "+name)
    return table,labels,bounds,inputs,pins


def design(unit):
    if unit!=UNIT: raise ValueError(unit)
    _,_,_,inputs,pins=source()
    op=other.bundle.BASE/"ops/op_pid.py"
    pins[op]=other.bundle.materialize()[op]
    return dict(inputs=[*inputs,op,Path(other.__file__),Path(other.bundle.__file__),other.INVENTORY/"COMPLETE.json",other.INVENTORY/"execute_INVENTORY.json"],
                expected=pins,operations=["execute"],cap=30000,peak=4,source="openESM 0060, codebook-bound loneliness and 15 distinct same-prompt feeling items")


def scale(s,bounds):
    v=pd.to_numeric(s,errors="raise")
    if not v.dropna().isin(range(bounds[0],bounds[1]+1)).all(): raise ValueError("Value outside provider coding")
    return v.astype(float)


def fixture():
    assert scale(pd.Series([0,1,None]),(0,1)).iloc[:2].tolist()==[0.,1.]
    try:
        scale(pd.Series([0]),(1,5))
    except ValueError:
        pass
    else:
        raise ValueError("Rating zero admitted")
    return dict(other.fixture(),binary_zero_preserved=True)


def run(unit,directory,mode):
    if unit!=UNIT or mode!="execute": raise ValueError(unit)
    table,labels,bounds,_,_=source()
    f=pd.read_csv(table,sep="\t",usecols=["id","day",*bounds],dtype={"id":str})
    f=f.dropna(subset=["id"]).copy()
    f["ordinal"]=pd.to_numeric(f.day,errors="raise")
    if f.ordinal.isna().any() or (f.ordinal%1!=0).any(): raise ValueError("Missing or fractional study day")
    for k,bound in bounds.items():
        f[k]=scale(f[k],bound)
    span=f.groupby("id").ordinal.agg(["min","max"])
    median=float((span["max"]-span["min"]+1).median())
    window=2 if 8<=median<=10 else 7
    op=other.bundle.operator("pid")
    panels={};support={}
    for y in labels:
        d,n=other.pair_days(f,"lonely",y)
        support["lonely-"+y]=dict(same_occasion_rows=n,complete_days=int(d[["lonely",y]].notna().all(axis=1).sum()))
        ids=pd.factorize(d.id,sort=True)[0]
        for target in ("same","next"):
            key="lonely-"+y+"-"+target; path=directory/(key+".json")
            if not path.exists():
                fit=op.run(ids,d.ordinal.to_numpy(int),d.lonely.to_numpy(float),d[y].to_numpy(float),target=target,window=window,
                           skip=int(target=="same"),m=.003,B=2000,n_shuffle=200,seed=41)
                atomic(path,fit)
            panels[key]=read(path)
            atomic(directory/"PANELS_DONE.json",dict(panels_complete=len(panels),total=30))
    atomic(directory/"execute_SUMMARY.json",dict(unit=unit,registered_pairs=15,source_people=int(f.id.nunique()),
           window_days=window,median_calendar_span=median,support=support,panels=panels,inventory_sha256=filehash(other.INVENTORY/"execute_INVENTORY.json")))


def check(unit,directory):
    path=directory/"execute_SUMMARY.json";q=read(path)
    if q["unit"]!=unit or len(q["panels"])!=30 or q["registered_pairs"]!=15:
        raise ValueError("Incomplete diary")
    for key,fit in q["panels"].items():
        if fit!=read(directory/(key+".json")) or fit["counts"]["B"]!=2000:
            raise ValueError("Unverified diary comparison")
    return {path.name:filehash(path)}
