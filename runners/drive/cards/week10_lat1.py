"""Apply the registered PID1 estimand to the 0062 daily rating inventory.

DESIGN CHECK (2026-12-07). Lessons read: LESSONS §§2–5.
Under the null the past and future totals have similar held-out predictive
value. Under the alternative the past total gives a greater gain at the
registered margin. Aggregating two never-co-observed items to the same day
can create a false pair. Average only rows observed jointly for each pair.
Verdict bands are exhaustive: use the supplied operator's met, missed,
undecided and void states, including the shuffle and day-support checks.
"""
from pathlib import Path

import numpy as np
import pandas as pd

from runners.stage14.common import atomic,read,filehash
from . import week10_bundle as bundle,week8_diary_items as diary

MEMBER="0062"
UNIT="LAT1-"+MEMBER
INVENTORY=bundle.gear.ROOT.parent/"drive-week8-20261127/ADM3-diary-fields-and-runs-v2"


def binding():
    book=INVENTORY/"execute_INVENTORY.json"
    term=read(INVENTORY/"COMPLETE.json")
    if not term["verified"] or len(set(term["results"].values()))!=1 or term["results"][book.name]!=filehash(book):
        raise ValueError("Inventory or independent replay differs")
    entry=read(book)[MEMBER]
    if entry["clock"]!="day" or entry["unorderable_records"]!=0:
        raise ValueError("Unverified diary day order")
    all_fields={f["field"]:f for f in entry["fields"]}
    signs={k:sign for group in diary.NEEDS[MEMBER].values() for k,sign in group.items()}
    groups={role:sorted(f["field"] for f in entry["fields"] if any(v[0]==role for v in f["registered_roles"]))
            for role in ("need","feeling")}
    if set(signs)!=set(groups["need"]) or len(signs)!=7 or len(groups["feeling"])!=3:
        raise ValueError("Original family register differs")
    for k in groups["need"]+groups["feeling"]:
        if all_fields[k]["occasion"]!="Daily" or all_fields[k]["variable_type"]!="rating_scale":
            raise ValueError("Unverified daily rating")
    return entry,groups,signs


def design(unit):
    if unit!=UNIT:
        raise ValueError(unit)
    entry,groups,_=binding()
    table,_,inputs,pins=diary.binding(MEMBER,groups["need"]+groups["feeling"])
    if pins[table]!=entry["table_sha256"]:
        raise ValueError("Daily rating source changed")
    op=bundle.BASE/"ops/op_pid.py"
    pins[op]=bundle.materialize()[op]
    return dict(inputs=[*inputs,op,Path(bundle.__file__),INVENTORY/"COMPLETE.json",INVENTORY/"execute_INVENTORY.json"],
                expected=pins,operations=["execute"],cap=30000,peak=3.5,source="openESM 0062, ADM3 registered daily needs and feelings")


def pair_days(f,need,feeling):
    v=f[["id","ordinal",need,feeling]].copy()
    present=v[need].notna() & v[feeling].notna()
    v.loc[~present,[need,feeling]]=np.nan
    v=v.dropna(subset=["id","ordinal"])
    if (v.ordinal % 1 != 0).any():
        raise ValueError("Invalid study day")
    return v.groupby(["id","ordinal"],sort=True)[[need,feeling]].mean().reset_index(),int(present.sum())


def fixture():
    f=pd.DataFrame(dict(id=["a"]*4,ordinal=[1,1,2,4],need=[1,np.nan,5,4],feeling=[np.nan,4,3,1]))
    d,n=pair_days(f,"need","feeling")
    assert n==2 and d.ordinal.tolist()==[1,2,4] and d.loc[0,["need","feeling"]].isna().all()
    return dict(disjoint_items_unpaired=True,day_gap_retained=True,integer_day_order=True)


def run(unit,directory,mode):
    if unit!=UNIT or mode!="execute":
        raise ValueError(unit)
    entry,groups,signs=binding()
    f,clock=diary.load(MEMBER,groups["need"]+groups["feeling"])
    if clock!="original study day":
        raise ValueError("Calendar fallback outside this binding")
    span=f.groupby("id").ordinal.agg(["min","max"])
    median=float((span["max"]-span["min"]+1).median())
    window=2 if 8<=median<=10 else 7
    op=bundle.operator("pid")
    panels={}; support={}
    for need in groups["need"]:
        for feeling in groups["feeling"]:
            d,n=pair_days(f,need,feeling)
            k=need+"-"+feeling
            support[k]=dict(same_occasion_rows=n,complete_days=int(d[[need,feeling]].notna().all(axis=1).sum()))
            ids=pd.factorize(d.id,sort=True)[0]
            for target in ("same","next"):
                key=k+"-"+target
                path=directory/(key+".json")
                if not path.exists():
                    fit=op.run(ids,d.ordinal.to_numpy(int),signs[need]*d[need].to_numpy(float),d[feeling].to_numpy(float),
                               target=target,window=window,skip=int(target=="same"),m=.003,B=2000,n_shuffle=200,seed=41)
                    atomic(path,fit)
                panels[key]=read(path)
                atomic(directory/"PANELS_DONE.json",dict(panels_complete=len(panels),total=42))
    atomic(directory/"execute_SUMMARY.json",dict(unit=unit,registered_pairs=len(support),source_people=int(f.id.nunique()),
           window_days=window,median_calendar_span=median,support=support,panels=panels,inventory_sha256=filehash(INVENTORY/"execute_INVENTORY.json")))


def check(unit,directory):
    path=directory/"execute_SUMMARY.json";q=read(path)
    if q["unit"]!=unit or q["registered_pairs"]!=21 or len(q["panels"])!=42:
        raise ValueError("Incomplete same-occasion comparisons")
    for key,fit in q["panels"].items():
        if fit!=read(directory/(key+".json")) or fit["counts"]["B"]!=2000:
            raise ValueError("Unverified diary comparison")
    return {path.name:filehash(path)}
