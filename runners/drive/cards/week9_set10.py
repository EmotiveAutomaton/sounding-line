"""Descriptive, out-of-person level/change comparisons on the ADM3 rating pairs.

DESIGN CHECK (2026-11-29). Lessons read: LESSONS §§2–5 on support, direction and scope.
Gates, null/alternative/direction: under the null of a level-only relation,
adding a difference need not improve held-out skill. Under the alternative
that changes carry information, it can improve.
Day parity and held-out people prevent training on the target's fitted slopes.
Missing or ambiguous order cannot supply a difference. The constructed check
requires differences to stop at each person's boundary.
Verdict bands per arm, exhaustive: every finite skill and difference is
descriptive, including zero and either sign. Too few occasions, unbound fields,
unsupported ordering and a void operator have distinct recorded dispositions.
"""
from pathlib import Path
import re
import numpy as np
import pandas as pd
from . import week8_diary_items as items, week9_local as local
from .week9_local import checked as check
from .week9_diaries import clocks

FIELDS=local.bundle.gear.REPO/"results/phase_2_4_stage_15/WEEK8/ADM3_FIELDS.csv"
NAMES=["level","level_change","level_change_acceleration"]


def binding(unit):
    member=unit.rsplit("-",1)[-1]
    prefix = "SET10-valid-clock-" if member in ("0056", "0057") else "SET10-clock-reviewed-"
    if unit!=prefix+member or member not in items.NEEDS or member=="0060":
        raise ValueError("Outside the registered diary shelf")
    inventory=pd.read_csv(FIELDS,dtype=str).fillna("")
    inventory=inventory[inventory.diary==member]
    feelings=[];unbound=[]
    for row in inventory.itertuples():
        if not re.search(r"(?:^|, )feeling \(",row.registered_roles):continue
        try:items.binding(member,[row.provider_field_code])
        except ValueError as e:
            if "Assessment or item type differs" not in str(e):raise
            unbound.append(row.provider_field_code)
        else:feelings.append(row.provider_field_code)
    needs=sorted({k for group in items.NEEDS[member].values() for k in group})
    if not feelings:raise ValueError("No bound rated feeling")
    return member,feelings,needs,unbound


def design(unit):
    member,feelings,needs,_=binding(unit)
    _,_,inputs,pins=items.binding(member,feelings+needs)
    return local.design("SET10","openESM "+member+", class P",[*inputs,FIELDS,Path(clocks.__file__)],
                        pins,18000,1.2,["SET4-model-compare-replay"])


def models(level,people):
    groups=level.groupby(people)
    delta=groups.diff()
    acceleration=delta.groupby(people).diff()
    all_terms=pd.concat([level,delta,acceleration],axis=1)
    centered=all_terms-all_terms.groupby(people).transform("mean")
    return [centered.iloc[:,:k].to_numpy() for k in (1,2,3)]


def fixture():
    p=pd.Series([1,1,1,2,2,2])
    levels=pd.Series([1.,2.,4.,9.,7.,6.])
    sets=models(levels,p)
    assert sets[-1].shape==(6,3)
    assert np.isnan(sets[1][3,1]) and np.isnan(sets[2][4,2])
    assert np.isclose(sets[1][1,1],-.5)
    dates = ["2026-01-01T09:00:00Z", "2026-01-01T10:00:00Z"]
    sample = pd.DataFrame({"id":["a","a","b","b"],"day":[1,1,1,1],
                           "created_esm":dates+dates, "ended_esm":dates+[dates[0],dates[0]]})
    tested,_ = clocks.chronology(sample, include_validity=True)
    assert tested.loc[tested.valid_clock,"id"].tolist()==["a","a"]
    assert "valid_clock" not in clocks.chronology(sample)[0]
    return dict(checks=["differences stay within person","second difference requires three observations","person-centered terms"])


def run(unit,directory,mode):
    m,feelings,needs,unbound=binding(unit)
    path,_,_,_=items.binding(m,feelings+needs)
    f,_=items.load(m,feelings+needs)
    median=float(f.groupby("id").size().median())
    counts=dict(people=f.id.nunique(),occasions=len(f),median_occasions=median,unbound_rating_fields=unbound,
                missing=f[feelings+needs].isna().sum().to_dict())
    control=fixture()
    if median<7:
        local.summary(directory,mode,counts,control,dict(status="below seven occasions"));return
    if m in ("0056","0057"):
        raw=pd.read_csv(path,sep="\t",usecols=list(clocks.CLOCKS),dtype={"id":str})
        clock,_=clocks.chronology(raw,include_validity=True)
        clock=clock.loc[clock.valid_clock]
        f=f.loc[f.index.intersection(clock.index)].copy()
        # chronology returns rows in verified temporal order, indexed by source row.
        f=f.reindex(clock.index[clock.index.isin(f.index)])
    else:
        if m in items.DAILY:
            order=f.ordinal
        else:
            raw=pd.read_csv(path,sep="\t",usecols=["beep"])
            beep=pd.to_numeric(raw.beep,errors="coerce").reindex(f.index)
            order=beep.where(beep.ge(0)&beep.eq(beep.round()))
        f=f.assign(order=order)
        invalid=f.ordinal.isna()|f.order.isna()|f.duplicated(["id","ordinal","order"],keep=False)
        f=f.loc[~f.id.isin(f.loc[invalid,"id"])].sort_values(["id","ordinal","order"])
    counts.update(ordered_people=f.id.nunique(),ordered_occasions=len(f))
    output={}
    op=local.bundle.operator("model_compare")
    for need in needs:
        xs=models(f[need],f.id)
        for feeling in feelings:
            if feeling==need:continue
            key=feeling+" / "+need
            if not len(f) or np.isfinite(xs[-1]).all(axis=1).sum()<6:
                output[key]={"void":True,"reason":"insufficient ordered ratings"};continue
            output[key]=op.run(f[feeling],xs,pd.factorize(f.id)[0],f.ordinal.to_numpy(int)%2,NAMES,B=2000,seed=39)
    local.summary(directory,mode,counts,control,dict(comparisons=output,status="descriptive"))
