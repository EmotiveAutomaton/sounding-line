"""Round 41 sensitivity, hash halves and longer shuffles for standing gaps.

DESIGN CHECK (2026-12-06). Lessons read: LESSONS sections 3–5 and CONTROLS.
Under the null, a rise across both arms should be rare under broken pairing.
Under the alternative, the positive slopes should recur within both rater halves.
Failure direction: a lower bound above zero on both arms can reflect a rater's own view leaking into consensus. Hold the source scale fixed in both halves.
Verdict bands per arm, exhaustive: use the parent's three registered decisions
including void for insufficient support or a contaminated shuffle reference.
"""
from pathlib import Path
from zipfile import ZipFile
import pandas as pd
from runners.stage14.common import atomic, filehash, read
from . import week10_gap1 as gap, week10_hlf2 as halves

FAMILIES = {"HLF2", "NUL11", "SEN2"}


def parts(unit):
    family, card, mark = unit.split("-")
    if family not in FAMILIES or card != "GAP1" or mark not in {"ambition", "intelligence"}:
        raise ValueError(unit)
    if family == "SEN2" and mark != "ambition":
        raise ValueError("The changed setting uses the first source")
    return family, mark


def design(unit):
    family, mark = parts(unit)
    parent = "GAP1-" + mark
    root = gap.bundle.gear.ROOT / parent
    summary = root / "execute_SUMMARY.json"
    t = read(root / "COMPLETE.json")
    if not t["verified"] or filehash(summary) != t["results"][summary.name]:
        raise ValueError("Parent result not verified")
    if family != "SEN2" and read(summary)["decisions"]["rises_with_gap"]["verdict"] != "met":
        raise ValueError("No registered trigger")
    spec = gap.design(parent)
    spec["inputs"] += [Path(halves.__file__), summary, root/"COMPLETE.json"]
    spec.update(requires=[parent], cap=12000)
    return spec


def fixture():
    assert len({halves.person_half(x) for x in range(50)}) == 2
    return dict(**gap.fixture(), hash_by_rater=True)


def run(unit, directory, mode):
    if mode != "execute":
        raise ValueError(mode)
    family, mark = parts(unit)
    field = gap.MARKS[mark]
    _, archive, rec = gap.source.source()
    with ZipFile(archive) as z, z.open(rec["csv_member"]) as stream:
        raw = pd.read_csv(stream, usecols=["iid","pid","dec",field,field+"3_1"], encoding="latin1")
    frame, scale = gap.panel(raw.apply(pd.to_numeric, errors="coerce"), field)
    parent = read(gap.bundle.gear.ROOT/("GAP1-"+mark)/"execute_SUMMARY.json")
    if abs(scale-parent["partner_sd"])>1e-12 or len(frame)!=parent["result"]["counts"]["n_pairs"]:
        raise ValueError("Parent scale or roster differs")
    op = gap.bundle.operator("dyad")
    groups = frame.groupby(frame.iid.map(halves.person_half)) if family=="HLF2" else [("all", frame)]
    readings = {}
    for key, group in groups:
        q = op.gap(group.iid.to_numpy(), group.dec.to_numpy(float), group.gap.to_numpy(float),
                   m=.03, B=2000, n_shuffle=2000 if family=="NUL11" else 200, seed=41,
                   level=None if family=="SEN2" else group.level.to_numpy(float))
        readings[str(key)] = dict(result=q, decisions={k:op.verdict(q,k,m=.03)
            for k in ("falls_both_ways","rises_with_gap","flat")})
    atomic(directory/"execute_SUMMARY.json",dict(unit=unit,scale=scale,readings=readings))


def check(unit,directory):
    path=directory/"execute_SUMMARY.json"
    q=read(path)
    family,_=parts(unit)
    if q["unit"]!=unit or set(q["readings"])!=({"0","1"} if family=="HLF2" else {"all"}):
        raise ValueError("Incomplete check")
    return {path.name:filehash(path)}
