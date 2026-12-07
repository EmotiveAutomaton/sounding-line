"""CAL1. Run the original and skipped-day PID simulations at the diary's size.

DESIGN CHECK (LESSONS sections 3–5). Count distinct respondent-days before
reading any ratings. Keep every supplied null, reverse and planted world,
seed rule, replicate count and threshold. A frequent null pass or poor
recovery limits interpretation of the diary. The simulated margin of .005
differs from the diary decision margin of .003 and stays explicitly labelled.
"""
import csv
import importlib
import os
from pathlib import Path

import pandas as pd
from . import week10_bundle as bundle, week10_spm_cal as source
from runners.stage14.common import atomic, filehash, read


UNITS = {"CAL1-PID1-0039": ("0039", "a"), "CAL1-PID1-0040": ("0040", "b")}
PROGRAMS = ("pf_pid", "pf_pid_skip")
# These three PID1 rosters use the same seven-day window as the supplied
# skipped-day simulator. Each has at least 16 observed days at its median.
EXTENDED = {f"CAL1-PID1-{member}":member for member in ("0056","0064","0072")}


def prior_shape(member):
    root = bundle.gear.ROOT / ("CAL1-SNS1-"+member)
    summary, terminal = root/"execute_SUMMARY.json", root/"COMPLETE.json"
    receipt = read(terminal)
    if not receipt["verified"] or receipt["results"][summary.name] != filehash(summary):
        raise ValueError("Unverified source-sized calendar")
    shape_record = read(summary)
    if shape_record["days"] < 16:
        raise ValueError("This route uses seven-day windows")
    return summary, terminal, shape_record


def design(unit):
    if unit in EXTENDED:
        member = EXTENDED[unit]
        summary, terminal, _ = prior_shape(member)
        pins, docs = {p:filehash(p) for p in (summary,terminal)}, []
    else:
        member, _ = UNITS[unit]
        _, pins, docs = source.source(member)
    manifest = bundle.materialize()
    for name in ("pf_pid.py", "pf_pid_skip.py", "ops/op_pid.py"):
        path = bundle.BASE/name
        pins[path] = manifest[path]
    return dict(inputs=[*pins, *docs, Path(source.__file__), Path(bundle.__file__), Path(__file__)],
                expected=pins, operations=["execute"], peak=6.0,
                cap=15000 if unit in EXTENDED else (30000 if member == "0039" else 65000), source="Invented diaries; count-only openESM "+member)


def shape(frame):
    days = pd.to_numeric(frame.day, errors="raise")
    if ((days.dropna() % 1) != 0).any():
        raise ValueError("Non-integral day")
    sizes = frame.assign(day=days).dropna(subset=["id", "day"]).groupby("id").day.nunique()
    # Round a half-day down. Every replicate needs an integer number of days.
    return len(sizes), int(sizes.median())


def fixture():
    test = pd.DataFrame({"id": [1, 1, 1, 1, 2, 2, None], "day": [1, 1, 3, 4, 2, 5, 8]})
    if shape(test) != (2, 2):
        raise ValueError("Distinct respondent-day fixture failed")
    return True


def run(unit, directory, mode):
    if mode != "execute":
        raise ValueError(mode)
    if unit in EXTENDED:
        member = EXTENDED[unit]
        _, _, counted = prior_shape(member)
        people, days = counted["people"], counted["days"]
        label = "d"
    else:
        member, label = UNITS[unit]
        table, _, _ = source.source(member)
        people, days = shape(pd.read_csv(table, sep="\t", usecols=["id", "day"], low_memory=False))
    if people < 2 or days < 16:
        raise ValueError("Insufficient support for registered seven-day simulation")
    bundle.operator("pid")
    tables = {}
    for name in PROGRAMS:
        pf = importlib.import_module(name)
        label_used = "a" if unit in EXTENDED and name == "pf_pid_skip" else label
        template, = [s for s in pf.SHAPES if s[0] == label_used]
        adapted = (label_used, people, days, *template[3:])
        output = directory/(name+".tsv")
        if not output.exists():
            tmp = directory/(name+".tmp")
            previous_shapes, previous_out = pf.SHAPES, os.environ.get("PF_OUT")
            try:
                pf.SHAPES = [adapted]
                os.environ["PF_OUT"] = str(tmp)
                pf.main()
                tmp.replace(output)
            finally:
                pf.SHAPES = previous_shapes
                if previous_out is None:
                    os.environ.pop("PF_OUT", None)
                else:
                    os.environ["PF_OUT"] = previous_out
        with output.open(encoding="ascii", newline="") as f:
            rows = list(csv.DictReader((line for line in f if not line.startswith("#")), delimiter="\t"))
        expected = len(pf.cells(label)) if name == "pf_pid" else len(pf.CELLS)
        reps = template[3] if name == "pf_pid" else pf.NREP
        if len(rows) != expected or any((int(r["P_people"]), int(r["T_days"]), int(r["N_REP"])) != (people, days, reps) for r in rows):
            raise ValueError("Incomplete source-shaped simulation")
        tables[name] = dict(shape=adapted, original=template, margin=pf.M, rows=rows)
    atomic(directory/"execute_SUMMARY.json", dict(unit=unit, people=people, median_observed_days=days,
           real_margin=.003, definition="Distinct respondent-day records, median rounded down. No ratings read.", tables=tables))


def check(unit, directory):
    path = directory/"execute_SUMMARY.json"
    summary = read(path)
    if summary["unit"] != unit or set(summary["tables"]) != set(PROGRAMS):
        raise ValueError("Missing PID calibration table")
    return {p.name: filehash(p) for p in [path, *(directory/(n+".tsv") for n in PROGRAMS)]}
