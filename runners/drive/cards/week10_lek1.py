"""Read the fitted leak from the registered time-mirror fits.

DESIGN CHECK (2026-12-06). Lessons read: LESSONS sections 3-5.
Under the null, smoothing alone can select an interior decay. Under the alternative,
the forward total beats its mirror and the fitted leak lies inside the endpoints.
Failure direction: a positive verdict when the lower gain bound is below zero
would misclassify ordinary smoothing. Verdict bands per arm, exhaustive: void
without a valid forward gain, otherwise interior if the whole interval is inside
the registered band, or at an end. Print the yesterday-based verdict separately.
"""
from pathlib import Path
from runners.stage14.common import atomic, filehash, read
from . import week10_bundle as bundle, week10_gear as gear


PAIR_COUNTS = {"LEK1-0039": 2, "LEK1-0040": 2, "LEK1-0056": 54, "LEK1-0057": 64}


def parent(unit):
    if unit not in PAIR_COUNTS:
        raise ValueError(unit)
    return unit.replace("LEK1", "PID1")


def design(unit):
    operator = bundle.BASE/"ops/op_pid.py"
    pins = {operator:bundle.materialize()[operator]}
    return dict(inputs=[operator,Path(bundle.__file__)],expected=pins,
                requires=[parent(unit)],operations=["execute"],cap=120,peak=.3,
                source="Verified same-occasion PID1 diary fits")


def interpret(primary, estimate):
    if primary != "met" or estimate.get("lo") is None or estimate.get("hi") is None:
        return "void"
    return "interior" if .05 < estimate["lo"] and estimate["hi"] < .95 else "at an end"


def fixture():
    for primary,lo,hi,label in (("undecided",.2,.8,"void"),("met",.05,.8,"at an end"),
                                ("met",.1,.95,"at an end"),("met",.1,.9,"interior")):
        assert interpret(primary,dict(lo=lo,hi=hi))==label
    return dict(mirror_condition=True,strict_interior=True)


def run(unit,directory,mode):
    if mode!="execute":
        raise ValueError(mode)
    source = gear.ROOT/parent(unit)/"execute_SUMMARY.json"
    original = read(source)
    op = bundle.operator("pid")
    panels = {}
    for label,v in original["panels"].items():
        if v.get("target")!="same":
            continue
        ctrl = v["shuffles"]["total_adds_skip"]
        primary = op.verdict(v,"total_adds_skip",.003)["verdict"]
        if ctrl["n"] < 200 or ctrl["met"] > .1*ctrl["n"]:
            primary = "void"
        panels[label]=dict(counts=v["counts"],primary=primary,lam=v["lam2_hat"],
            profile=v["profile2"],reading=interpret(primary,v["lam2_hat"]),
            yesterday_leak_description=op.verdict(v,"leak_inside",.003),
            shuffles=ctrl, yesterday_shuffles=v["shuffles"]["leak_inside"])
    if len(panels)!=PAIR_COUNTS[unit] or original.get("registered_pairs", 2)!=len(panels):
        raise ValueError("Incomplete registered same-occasion panel")
    atomic(directory/"execute_SUMMARY.json",dict(unit=unit,parent_sha256=filehash(source),panels=panels))


def check(unit,directory):
    path=directory/"execute_SUMMARY.json"
    value=read(path)
    assert value["unit"]==unit and len(value["panels"])==PAIR_COUNTS[unit]
    assert value["parent_sha256"]==filehash(gear.ROOT/parent(unit)/"execute_SUMMARY.json")
    return {path.name:filehash(path)}
