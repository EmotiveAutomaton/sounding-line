"""CAL1. Calibrate the shortfall interaction at the two reviewed diary sizes.

DESIGN CHECK (2026-12-06). Lessons read: LESSONS sections 3–5 and CONTROLS.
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
