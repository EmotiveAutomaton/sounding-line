"""CAL1. Calibrate the stress test at four observed diary sizes.

DESIGN CHECK (2026-12-06). Lessons read: LESSONS sections 3–5.
Failure direction: a lower bound above zero under a shuffled link gives inflated sensitivity.
Gates, null/alternative/direction: under the null, persistent stress unrelated to the needs should miss.
Under the alternative, stress composed from needs should meet. 
Failure direction: counting prompts as days exaggerates precision, especially with
mixed daily and momentary items. Verdict bands per arm, exhaustive: keep
all met, missed, undecided and void calls, including under weak support.
"""
import csv
import os
import subprocess
import sys
from pathlib import Path

import pandas as pd
from runners.stage14.common import atomic, filehash, read
from . import week10_bundle as bundle, week10_str1 as study
from .week10_pid_cal import shape


def design(unit):
    parent = unit.removeprefix("CAL1-")
    info = study.design(parent)
    script = bundle.BASE/"pf_stress_residual.py"
    info["inputs"] += [script, Path(study.__file__), Path(__file__), Path(__file__).with_name("week10_pid_cal.py")]
    info["expected"][script] = bundle.materialize()[script]
    info.update(cap=30000, source="Invented stress diaries at the documented "+parent+" roster and day count")
    return info


def adapt(text, people, days):
    old = "O.simulate_stress(rng, 500, 60, world"
    if text.count(old) != 1 or people < 1 or days < 1:
        raise ValueError("Unrecognized simulation shape")
    return text.replace(old, f"O.simulate_stress(rng, {people}, {days}, world").replace(
        "500 x 60; bar", f"{people} x {days}; bar")


def fixture():
    source = (bundle.BASE/"pf_stress_residual.py").read_text()
    adapted = adapt(source, 17, 12)
    assert adapt(source, 500, 60) == source and "simulate_stress(rng, 17, 12, world" in adapted
    compile(adapted, "fixture", "exec")
    return True


def run(unit, directory, mode):
    if mode != "execute":
        raise ValueError(mode)
    member, _, _, table, _, _ = study.binding(unit.removeprefix("CAL1-"))
    people, days = shape(pd.read_csv(table, sep="\t", usecols=["id", "day"], dtype={"id":str}))
    original = bundle.BASE/"pf_stress_residual.py"
    program = directory/"source_shape.py"
    program.write_bytes(adapt(original.read_text(), people, days).encode("utf8"))
    output = directory/"stress.tsv"
    env = dict(os.environ, PF_OUT=str(output), PYTHONPATH=str(bundle.BASE/"ops"), PYTHONDONTWRITEBYTECODE="1")
    subprocess.run([sys.executable, "-B", str(program)], env=env, check=True)
    with output.open(newline="", encoding="ascii") as f:
        rows = list(csv.DictReader((line for line in f if not line.startswith("#")), delimiter="\t"))
    if len(rows)!=7 or any(int(r["N_REP"])!=20 for r in rows):
        raise ValueError("Incomplete simulation table")
    atomic(directory/"execute_SUMMARY.json", dict(unit=unit, member=member, people=people, days=days,
           original_shape=[500,60], source_sha256=filehash(original), adapted_sha256=filehash(program),
           definition="Roster and median distinct study days, rounded down. No ratings read.", cells=rows))


def check(unit, directory):
    p = directory/"execute_SUMMARY.json"
    q = read(p)
    if q["unit"] != unit or len(q["cells"]) != 7:
        raise ValueError("Incomplete calibration")
    return {f.name:filehash(f) for f in (p, directory/"stress.tsv", directory/"source_shape.py")}
