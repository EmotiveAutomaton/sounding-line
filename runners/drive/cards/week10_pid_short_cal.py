"""Run the supplied short-diary calibration at the verified diary size.

DESIGN CHECK (2026-12-06). Lessons read: LESSONS section 3 on support and
known answers. Under the null, smoothing or reverse causation can look like
carry. Under the alternative, planted carry should improve forward skill.
Failure direction: a positive lower bound on the ordinary total does not
validate a skipped-prompt effect. Verdict bands per arm, exhaustive: publish
the simulator's supplied rates and record the skipped-window calibration as
unavailable. Its seven-day window cannot fit both sides of these diaries.
"""
import csv
import importlib
import os
from pathlib import Path

from runners.stage14.common import atomic, filehash, read
from . import week10_bundle as bundle

MEMBERS = {"CAL1-PID1-0057": "0057", "CAL1-PID1-support": "support"}


def design(unit):
    member = MEMBERS[unit]
    real = "PID1-" + member
    shape = "CAL1-SNS1-" + member
    pins = {}
    for name in (real, shape):
        root = bundle.gear.ROOT / name
        summary = root / "execute_SUMMARY.json"
        term = root / "COMPLETE.json"
        rec = read(term)
        if not rec["verified"] or rec["results"][summary.name] != filehash(summary):
            raise ValueError("Unverified source shape or real window")
        pins.update({summary: rec["results"][summary.name], term: filehash(term)})
    files = bundle.materialize()
    for name in ("ops/op_pid.py", "pf_pid.py", "pf_pid_skip.py"):
        path = bundle.BASE / name
        pins[path] = files[path]
    return dict(inputs=[*pins, Path(bundle.__file__)], expected=pins,
                requires=[real, shape], source="Constructed short diaries with the previously verified calendar",
                operations=["execute"], peak=4.0, cap=18000)


def shape_spec(template, people, days):
    if template[0] != "c" or template[4] != 2 or days < 5 or days >= 15 or people < 2:
        raise ValueError("Incompatible short-diary simulation")
    return (*template[:1], people, days, *template[3:])


def fixture():
    assert shape_spec(("c",2000,8,10,2,1),1102,9) == ("c",1102,9,10,2,1)
    for days in (4,15):
        try:
            shape_spec(("c",2000,8,10,2,1),100,days)
        except ValueError:
            continue
        raise ValueError("Incompatible clock accepted")
    return dict(short_grid_and_repetitions_retained=True, insufficient_mirror_span_refused=True)


def run(unit, directory, mode):
    if mode != "execute":
        raise ValueError(mode)
    member = MEMBERS[unit]
    source = read(bundle.gear.ROOT/("CAL1-SNS1-"+member)/"execute_SUMMARY.json")
    real = read(bundle.gear.ROOT/("PID1-"+member)/"execute_SUMMARY.json")
    windows = {v["counts"]["window"] for k,v in real["panels"].items() if k.endswith("-same")}
    if windows != {2}:
        raise ValueError("Observed diary uses a different window")
    bundle.operator("pid")
    pf = importlib.import_module("pf_pid")
    original = next(t for t in pf.SHAPES if t[0] == "c")
    adapted = shape_spec(original, source["people"], source["days"])
    output = directory/"pf_pid.tsv"
    if not output.exists():
        path = output.with_suffix(".tmp")
        shapes, old = pf.SHAPES, os.environ.get("PF_OUT")
        try:
            pf.SHAPES = [adapted]
            os.environ["PF_OUT"] = str(path)
            pf.main()
            path.replace(output)
        finally:
            pf.SHAPES = shapes
            if old is None:
                os.environ.pop("PF_OUT", None)
            else:
                os.environ["PF_OUT"] = old
    with output.open(encoding="ascii",newline="") as f:
        rows = list(csv.DictReader((s for s in f if not s.startswith("#")), delimiter="\t"))
    if len(rows) != len(pf.cells("c")) or any(
            tuple(int(r[k]) for k in ("P_people","T_days","N_REP","window")) != adapted[1:5] for r in rows):
        raise ValueError("Incomplete short-diary grid")
    atomic(directory/"execute_SUMMARY.json", dict(unit=unit, people=source["people"],
           median_observed_days=source["days"], original=original, shape=adapted, rows=rows,
           simulation_margin=pf.M, real_margin=.003,
           skip_disposition="No short-window skip simulation in the supplied bundle. The unchanged seven-day mirror cannot fit these calendars; the ordinary-total rates are descriptive for the real skipped-day comparison."))


def check(unit, directory):
    path = directory/"execute_SUMMARY.json"
    q = read(path)
    if q["unit"] != unit or len(q["rows"]) != 17 or q["shape"][4] != 2:
        raise ValueError("Incomplete source-sized result")
    return {p.name:filehash(p) for p in (path,directory/"pf_pid.tsv")}
