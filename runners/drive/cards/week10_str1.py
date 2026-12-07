"""STR1. Test whether daily shortfalls account for persistent stress.

DESIGN CHECK (2026-12-06). Lessons read: LESSONS sections 3–5.
Gates, null/alternative/direction: under the null, independently persistent
stress retains its day-to-day carry after measured shortfalls are removed.
Under the alternative, shortfalls explain stress in held-out people and the
residual has less than half the original carry. Failure direction: compressing
missing days or comparing shortfalls on the wrong person-day can inflate the
carry or the apparent amount explained. Average items before dropping days.
Verdict bands per arm, exhaustive: missing intervals or carry indistinguishable
from the day shuffle are void. An explained lower bound above the link shuffle
and a ratio upper bound below one half meet; a ratio lower bound above one half
misses. All other valid cases are undecided. A positive with more than ten per
cent positive day or link shuffles is void.
"""
from pathlib import Path

import numpy as np
import pandas as pd

from runners.stage14.common import atomic, filehash, read
from . import week10_bundle as bundle, week10_spm_cal as source


# First column is the outcome. Minus signs reverse the direction of a rating.
FIELDS = {
    "0040": ("stressed", "-social_level", "affect"),
    "0076": ("stressed", "-productive", "-self_esteem", "want_other_people"),
    "0070": ("stressed", "-productive", "-useful"),
    "0039-standin": ("covid_anxiety", "loneliness", "left_out"),
}
BOUNDS = {"0040": (1, 5), "0076": (1, 5), "0070": (0, 100), "0039": (0, 10)}


def binding(unit):
    key = unit.removeprefix("STR1-")
    if unit != "STR1-" + key or key not in FIELDS:
        raise ValueError(unit)
    member = key.split("-")[0]
    root = source.old.atlas.week8_adm2.data_root()
    slug = "openesm-" + member
    folder = root / "open" / slug
    registry = root / "_registry/REGISTRY.json"
    rights = root / "_registry/REPORTING_R48_INDEX.json"
    entry, = (r for r in read(registry)["sources"] if r["slug"] == slug)
    terms, = (r for r in read(rights)["sources"] if r["slug"] == slug)
    if entry["status"] != "held" or entry["path"] != "open/" + slug or terms["r48_class"] != "P":
        raise ValueError("Diary outside the admitted open edition")
    manifest = folder / "SOURCE.json"
    dictionary = folder / "DOCUMENTED_METADATA.json"
    table, = (r for r in read(manifest)["local_files"] if r["path"].endswith("_ts.tsv"))
    path = root / table["path"]
    path.resolve().relative_to(folder.resolve())
    names = [r["name"] for r in read(dictionary)["features"]]
    fields = [s.lstrip("-") for s in FIELDS[key]]
    if any(names.count(k) != 1 for k in ["id", "day", *fields]):
        raise ValueError("Required dictionary entry missing or ambiguous")
    clock = ["date"] if member in ("0039", "0040") else []
    return member, FIELDS[key], clock, path, table["sha256"], [manifest, dictionary, rights, registry]


def design(unit):
    member, _, _, table, sha, docs = binding(unit)
    op = bundle.BASE / "ops/op_pid.py"
    return dict(inputs=[table, op, *docs, Path(bundle.__file__), Path(source.__file__)],
                expected={table: sha, op: bundle.materialize()[op]},
                source="openESM " + member + ", daily means on documented study days",
                peak=4., cap=12000, operations=["execute"])


def daily(frame, member, signed):
    frame = frame.dropna(subset=["id", "day"]).copy()
    day = pd.to_numeric(frame.day, errors="raise")
    if (day % 1 != 0).any():
        raise ValueError("Fractional study day")
    frame["day"] = day.astype(int)
    if "date" in frame:
        offset = (pd.to_datetime(frame.date, format="%Y-%m-%d") - pd.Timestamp("1970-01-01")).dt.days - day
        if offset.isna().any() or offset.groupby(frame.id).nunique().gt(1).any():
            raise ValueError("Study day disagrees with the calendar")
    names = []
    for item in signed:
        name = item.lstrip("-")
        names.append(name)
        low, high = (1, 16) if name == "affect" else BOUNDS[member]
        x = pd.to_numeric(frame[name], errors="coerce")
        x = x.where(x.between(low, high))
        if name == "affect":
            x = x.le(8).astype(float).where(x.notna())
        frame[name] = low + high - x if item.startswith("-") else x
    return frame.groupby(["id", "day"], sort=True)[names].mean().dropna().reset_index()


def fixture():
    f = pd.DataFrame(dict(id=[1]*4, day=[1,1,2,4], stressed=[1,None,3,5],
                          social_level=[None,2,3,5], affect=[8,16,99,1]))
    v = daily(f, "0040", FIELDS["0040"])
    if v.day.tolist() != [1,4] or v.affect.tolist() != [.5,1.] or v.social_level.tolist() != [4.,1.]:
        raise ValueError("Day averaging, clock spacing or shortfall direction failed")
    op = bundle.operator("pid")
    rng = np.random.default_rng(41)
    ids = np.repeat(np.arange(80), 30)
    days = np.tile(np.arange(30), 80)
    z = rng.normal(size=(80,30))
    for j in range(1,30):
        z[:,j] += .8*z[:,j-1]
    flat = z.ravel()
    q = op.stress_residual(ids, days, flat[:,None], flat+rng.normal(0,.2,len(flat)),
                           B=60, n_shuffle=5, seed=41)
    if op.stress_verdict(q)["verdict"] != "met":
        raise ValueError("Constructed stress dominated by a measured need was not recovered")
    return dict(complete_after_item_means=True, preserves_day_gaps=True, planted_residual=True)


def run(unit, directory, mode):
    if mode != "execute":
        raise ValueError(mode)
    member, signed, clock, table, _, _ = binding(unit)
    names = [x.lstrip("-") for x in signed]
    frame = pd.read_csv(table, sep="\t", usecols=["id", "day", *clock, *names], dtype={"id":str})
    v = daily(frame, member, signed)
    op = bundle.operator("pid")
    result = op.stress_residual(v.id.to_numpy(), v.day.to_numpy(), v[names[1:]].to_numpy(),
                                v[names[0]].to_numpy(), B=2000, n_shuffle=200, seed=41)
    atomic(directory/"execute_SUMMARY.json", dict(unit=unit, items=list(signed), people_in=int(frame.id.nunique()),
           complete_days=len(v), result=result, verdict=op.stress_verdict(result)))


def check(unit, directory):
    path = directory/"execute_SUMMARY.json"
    q = read(path)
    if q["unit"] != unit or q["result"]["counts"]["B"] != 2000 or q["result"]["counts"]["n_shuffle"] != 200:
        raise ValueError("Incorrect operator settings or unit")
    if bundle.operator("pid").stress_verdict(q["result"]) != q["verdict"]:
        raise ValueError("Stored verdict differs from the registered operator")
    return {path.name: filehash(path)}
