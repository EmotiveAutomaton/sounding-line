"""Apply the Round 41 mirror comparison to the complete registered INV5 shelf.

DESIGN CHECK (2026-12-06). Lessons read: LESSONS sections 3-5. Under the null,
past and future can both smooth a noisy rating. Under the alternative the earlier
total gains more held-out skill. Failure direction: a lower interval bound above zero on the wrong
day clock or after removing unsupported pairs overstates evidence. Verdict bands
per arm, exhaustive: met, missed, undecided or void under the registered operator.
Keep missing daily ratings on their original clock. A next-day fit is descriptive.
"""
from pathlib import Path
import numpy as np
import pandas as pd
from runners.stage14.common import atomic, read, filehash
from . import week9_inv5 as shelf, week10_bundle as bundle


def binding(unit):
    member,_,_,pairs=shelf.roster("INV5-shelf-"+unit.removeprefix("PID1-"))
    if unit!="PID1-"+member or member not in ("0056","0057","0063","0064","0070","0072"):
        raise ValueError(unit)
    prior=shelf.common.gear.ROOT/("INV5-shelf-"+member+"-registry2")
    summary=prior/"execute_SUMMARY.json"; terminal=prior/"COMPLETE.json"; t=read(terminal)
    if not t["verified"] or t["results"].get(summary.name)!=filehash(summary):
        raise ValueError("Unverified INV5 roster")
    if {" / ".join(p) for p in pairs}!=set(read(summary)["readings"]["pairs"]):
        raise ValueError("Registered pairs differ from INV5")
    return member,pairs,summary,terminal


def design(unit):
    member,pairs,summary,terminal=binding(unit)
    names=sorted({k for pair in pairs for k in pair})
    _,_,inputs,expected=shelf.diary.items.binding(member,names)
    op=bundle.BASE/"ops/op_pid.py";expected[op]=bundle.materialize()[op]
    return dict(inputs=[*inputs,op,summary,terminal,*[Path(m.__file__) for m in
                      (shelf,shelf.diary,shelf.clock,shelf.diary.clocks,bundle)]],
                expected=expected,operations=["execute"],cap=36000,peak=3.5,
                source="Round 40 verified INV5 pairs and original openESM ratings "+member)


def daily(frame,names):
    good=frame.dropna(subset=["id","ordinal"])
    if (good.ordinal % 1 != 0).any():
        raise ValueError("Fractional diary day")
    return good.groupby(["id","ordinal"],sort=True)[names].mean().reset_index()


def fixture():
    frame=pd.DataFrame(dict(id=[1,1,1],ordinal=[1,1,4],joy=[2.,6.,np.nan],need=[np.nan,1.,3.]))
    v=daily(frame,["joy","need"])
    assert v.ordinal.tolist()==[1,4] and v.need.tolist()==[1.,3.] and v.joy.iloc[0]==4
    assert np.isnan(v.joy.iloc[1])
    return dict(**shelf.clock.fixture(),full_registered_roster=True,calendar_holes_retained=True,
                unavailable_item_keeps_other_ratings=True)


def run(unit,directory,mode):
    if mode!="execute": raise ValueError(mode)
    member,pairs,source,_=binding(unit)
    names=sorted({k for pair in pairs for k in pair})
    if member in ("0056","0057"):
        table=shelf.diary.items.binding(member,names)[0]
        raw=pd.read_csv(table,sep="\t",usecols=[*shelf.diary.clocks.CLOCKS,*names],dtype={"id":str})
        frame=shelf.clock.prepare(raw,names,shelf.diary.items.BOUNDS[member])
    else:
        frame=shelf.diary.frame_for(member,names)
    frame=daily(frame,names)
    spans=frame.groupby("id").ordinal.agg(["min","max"])
    median_span=float((spans["max"]-spans["min"]+1).median())
    # The status diary durations are explicitly registered. For other sources
    # use the median recorded calendar span before inspecting any fit.
    window=(2 if member=="0057" or (member!="0056" and 8<=median_span<=10) else 7)
    pid=pd.factorize(frame.id,sort=True)[0];order=frame.ordinal.to_numpy(int)
    signs=shelf.diary.needs(member)
    op=bundle.operator("pid")
    panels={}
    for j,(y,z) in enumerate(pairs):
        for target in ("same","next"):
            key=f"{z}-{y}-{target}"
            dest=directory/(key+".json")
            if not dest.exists():
                fit=op.run(pid,order,frame[z].to_numpy(float,na_value=np.nan)*signs[z],
                           frame[y].to_numpy(float,na_value=np.nan),target=target,window=window,
                           skip=int(target=="same"),m=.003,B=2000,n_shuffle=200,seed=41)
                atomic(dest,fit)
                atomic(directory/"PANELS_DONE.json",dict(pair=j+1,total_pairs=len(pairs),target=target))
            panels[key]=read(dest)
    atomic(directory/"execute_SUMMARY.json",dict(unit=unit,panels=panels,registered_pairs=len(pairs),
          window_days=window,median_calendar_span=median_span,source_shelf_sha256=filehash(source)))


def check(unit,directory):
    path=directory/"execute_SUMMARY.json"; result=read(path)
    _,pairs,source,_=binding(unit)
    expected={f"{z}-{y}-{t}" for y,z in pairs for t in ("same","next")}
    if result["unit"]!=unit or set(result["panels"])!=expected or result["source_shelf_sha256"]!=filehash(source):
        raise ValueError("Incomplete diary shelf")
    for key,record in result["panels"].items():
        if record!=read(directory/(key+".json")) or record["counts"]["B"]!=2000:
            raise ValueError("Incomplete pair")
    return {path.name:filehash(path)}
