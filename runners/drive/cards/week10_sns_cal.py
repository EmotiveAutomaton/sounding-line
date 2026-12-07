"""CAL1. Calibrate the shortfall interaction at the two reviewed diary sizes.

DESIGN CHECK (2026-12-06). Lessons read: LESSONS sections 3â€“5 and CONTROLS.
Under the null, additive or unrelated terms rarely pass the product rule.
Under the alternative, the planted interaction clears the registered controls.
Failure direction: a lower bound above zero can arise from curved single terms.
Verdict bands per arm, exhaustive: retain met, missed, undecided and void
outcomes and distinguish an unreached four-in-five crossing.
"""
import csv
import importlib
import os
from pathlib import Path
from unittest.mock import patch

from runners.stage14.common import atomic, filehash, read
from . import week10_bundle as bundle


SHELF = ("0056","0057","0063","0064","0070","0072","support")


def shelf_member(unit):
    return unit.removeprefix("CAL1-SNS1-")


def shelf_source(member):
    from . import week10_pid1 as diary, week10_pid_shelf as shelf
    card = diary if member == "support" else shelf
    parent = "PID1-" + member
    spec = card.design(parent)
    root = bundle.gear.ROOT / parent
    terminal = root / "COMPLETE.json"
    review = bundle.gear.REPO / ".agent-state/drive-20261205/week10/reviews" / (parent + ".json")
    receipt = read(terminal)
    if not receipt["verified"] or receipt["review_sha256"] != filehash(review):
        raise ValueError("Prior diary source is unverified")
    spec["inputs"] += [Path(card.__file__), terminal, review]
    return spec


def shelf_shape(member):
    import pandas as pd
    from . import week10_pid_shelf as shelf
    if member == "support":
        from .week9_set5_fits import ratings
        table = ratings.folder(ratings.DIARY) / "raw/data study 2.dat"
        frame = pd.read_csv(table, sep="\t", usecols=["id","day"]).rename(columns={"day":"ordinal"})
    elif member in ("0056","0057"):
        clocks = list(shelf.shelf.diary.clocks.CLOCKS)
        table = shelf.shelf.diary.items.binding(member, [])[0]
        raw = pd.read_csv(table, sep="\t", usecols=clocks, dtype={"id":str})
        frame = shelf.shelf.clock.prepare(raw, [], shelf.shelf.diary.items.BOUNDS[member])
    else:
        frame = shelf.shelf.diary.frame_for(member, [])
    counts = frame.dropna(subset=["id","ordinal"]).groupby("id").ordinal.nunique()
    if len(counts) < 20 or counts.median() < 2:
        raise ValueError("No qualifying repeated diary roster")
    return len(counts), int(counts.median())


def source(unit):
    member = unit.removeprefix("CAL1-SNS1-")
    if member not in ("0039","0040") or unit != "CAL1-SNS1-"+member:
        raise ValueError(unit)
    path = bundle.gear.ROOT/("CAL1-PID1-"+member)/"execute_SUMMARY.json"
    terminal = path.with_name("COMPLETE.json")
    if not read(terminal)["verified"] or read(terminal)["results"][path.name] != filehash(path):
        raise ValueError("Unverified diary size")
    return path, terminal


def design(unit):
    member = shelf_member(unit)
    if member in SHELF and unit == "CAL1-SNS1-" + member:
        spec = shelf_source(member)
        manifest = bundle.materialize()
        files = [bundle.BASE/"pf_product.py",bundle.BASE/"ops/op_product.py"]
        spec["inputs"] += files
        spec["expected"].update({p:manifest[p] for p in files})
        spec.update(cap=10000, peak=4.0, source="Invented diaries matching the PID1 respondent and study-day counts for "+member)
        return spec
    path, terminal = source(unit)
    manifest = bundle.materialize()
    files = [bundle.BASE/"pf_product.py",bundle.BASE/"ops/op_product.py"]
    return dict(inputs=[path,terminal,Path(bundle.__file__),*files],expected={p:manifest[p] for p in files},
                operations=["execute"],peak=6.,cap=80000,
                source="Invented diary, registered roster and median day count from "+unit[-4:])


def fixture():
    bundle.operator("product")
    pf = importlib.import_module("pf_product")
    template, = [s for s in pf.SHAPES if s[0]=="c"]
    assert template==("c",400,30,True,False)
    assert len(pf.worlds(template))==9 and set(pf.resps(template))=={"CONT","SCALE7"}
    return dict(within_person_shape=True, registered_response_scales=True)


def run(unit,directory,mode):
    if mode!="execute":
        raise ValueError(mode)
    member = shelf_member(unit)
    if member in SHELF:
        people,days = shelf_shape(member)
    else:
        size=read(source(unit)[0])
        people,days=size["people"],size["median_observed_days"]
    op=bundle.operator("product")
    pf=importlib.import_module("pf_product")
    template, = [s for s in pf.SHAPES if s[0]=="c"]
    actual=(template[0], people, days, *template[3:])
    output=directory/"pf_product.tsv"
    # Preserve completed replicates. The supplied simulator still controls the
    # draws, function arguments, decision rules and summaries.
    original=op.run
    index=0
    def checkpointed(*args, **kwargs):
        nonlocal index
        index+=1
        checkpoint=directory/f"world-{index:04d}-{kwargs['seed']}.json"
        if not checkpoint.exists():
            atomic(checkpoint,original(*args,**kwargs))
        return read(checkpoint)
    with patch.object(pf,"SHAPES",[actual]), patch.dict(os.environ,PF_OUT=str(output)), patch.object(op,"run",checkpointed):
        pf.main()
    with output.open(encoding="ascii",newline="") as f:
        rows=list(csv.DictReader((x for x in f if not x.startswith("#")),delimiter="\t"))
    if len(rows)!=17 or index!=len(rows)*pf.N_REP:
        raise ValueError("Incomplete replicate or condition count")
    atomic(directory/"execute_SUMMARY.json",dict(unit=unit,people=people,days=days,original=template,actual=actual,
           complete_replicates=index,cells=rows))


def check(unit,directory):
    p=directory/"execute_SUMMARY.json"
    q=read(p)
    if q["unit"]!=unit or q["complete_replicates"]!=425:
        raise ValueError("Incomplete product calibration")
    return {k.name:filehash(k) for k in (p,directory/"pf_product.tsv")}
