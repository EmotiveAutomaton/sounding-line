"""GAP1 and CAL1. Other-rater standing and decisions in the keyed Columbia release.

DESIGN CHECK (2026-12-06). Lessons read: LESSONS sections 2, 3 and 5.
Under the null, the chance of a yes has no peak at equal standing.
Under the alternative, both arms slope away from the peak at zero gap.
Failure direction: a lower bound above zero on the downhill arm could reflect the rater's own opinion leaking into consensus. Hold partner
level with the registered operator and exclude the whole rater from consensus.
Verdict bands per arm, exhaustive: apply the registered met, missed, undecided
and void rules at .03 in units of one partner standard deviation. Each mark
keeps its own support. Income describes a neighbourhood. Sex is never read.
"""
import csv
import importlib
import os
from pathlib import Path
from zipfile import ZipFile

import numpy as np
import pandas as pd
from runners.stage14.common import atomic, filehash, read
from . import week8_gat3 as source, week10_bundle as bundle

MARKS = {"ambition": "amb", "intelligence": "intel", "income": "income"}


def mark_of(unit):
    mark = unit.removeprefix("CAL1-").removeprefix("GAP1-")
    if mark not in MARKS or unit not in ("GAP1-"+mark, "CAL1-GAP1-"+mark):
        raise ValueError(unit)
    return MARKS[mark]


def design(unit):
    mark_of(unit)
    schema, archive, _ = source.source()
    manifest = bundle.materialize()
    op = bundle.BASE/"ops/op_dyad.py"
    pf = bundle.BASE/"pf_dyad.py"
    pins = {op: manifest[op], archive: source.PIN}
    if unit.startswith("CAL1-"):
        pins[pf] = manifest[pf]
    return dict(inputs=[schema, *pins, Path(source.__file__), Path(bundle.__file__), Path(__file__)],
                expected=pins, operations=["execute"], cap=35000 if unit.startswith("CAL1-") else 10000,
                peak=2.5, source="Keyed Columbia release, other-rater consensus or neighbourhood income")


def panel(frame, mark):
    f = frame.dropna(subset=["iid", "pid"]).copy()
    if mark == "income":
        group = f.groupby("iid").income
        lookup = group.first().where(group.nunique()==1)
        own, partner = f.iid.map(lookup), f.pid.map(lookup)
    else:
        for other in source.RATINGS:
            if other not in f:
                f[other] = np.nan
        partner = source.consensus(f)["c_"+mark]
        own = f[mark+"3_1"].where(f[mark+"3_1"].between(1,10))
    scale = float(partner.std(ddof=0))
    if not np.isfinite(scale) or scale <= 0:
        raise ValueError("Partner standing lacks a scale")
    f["level"], f["gap"] = partner/scale, (partner-own)/scale
    use = f.loc[f.dec.isin([0,1])].dropna(subset=["level","gap"])
    return use[use.groupby("iid").iid.transform("size")>=2], scale


def fixture():
    toy = pd.DataFrame(dict(iid=[1,1,2,2,3,3], pid=[3,3,3,1,1,2], dec=[1,0]*3,
                            amb=[2,8,4,7,8,2], amb3_1=[6,6,5,5,7,7], income=[1,1,2,2,3,3]))
    f, s = panel(toy,"amb")
    assert np.allclose(f.level.iloc[:2]*s,4) and np.allclose(f.gap.iloc[:2]*s,-2)
    f, s = panel(toy,"income")
    assert np.isclose(f.gap.iloc[0]*s,2) and np.isclose(f.level.iloc[0]*s,3)
    return dict(other_rater_only=True, own_to_partner_key=True, common_partner_scale=True)


def run(unit, directory, mode):
    if mode!="execute":
        raise ValueError(mode)
    mark = mark_of(unit)
    _, archive, rec = source.source()
    fields = ["iid", "pid", "dec", mark] + ([] if mark=="income" else [mark+"3_1"])
    with ZipFile(archive) as z, z.open(rec["csv_member"]) as stream:
        frame = pd.read_csv(stream, usecols=fields, encoding="latin1", dtype="string")
    if mark=="income":
        frame["income"] = frame.income.str.replace(",","",regex=False)
    f, scale = panel(frame.apply(pd.to_numeric,errors="coerce"), mark)
    op = bundle.operator("dyad")
    if unit.startswith("CAL1-"):
        pf = importlib.import_module("pf_dyad")
        people = f.iid.nunique()
        contacts = int(f.groupby("iid").pid.nunique().median())
        if people<2 or contacts<1:
            raise ValueError("Too few eligible raters or contacts for simulation")
        output = directory/"pf_dyad_yn.tsv"
        old = pf.R, pf.K, os.environ.get("PF_OUT")
        try:
            pf.R, pf.K = int(people), contacts
            os.environ["PF_OUT"] = str(output)
            pf.main_yn()
        finally:
            pf.R, pf.K = old[:2]
            if old[2] is None:
                os.environ.pop("PF_OUT", None)
            else:
                os.environ["PF_OUT"] = old[2]
        with output.open(encoding="ascii",newline="") as stream:
            cells = list(csv.DictReader((x for x in stream if not x.startswith("#")),delimiter="\t"))
        if len(cells)!=9 or any(int(c["N_REP"])!=40 for c in cells):
            raise ValueError("Incomplete set of made-world conditions")
        q = dict(people=int(people), median_distinct_partners=contacts, original_shape=[550,15],cells=cells)
    else:
        r = op.gap(f.iid.to_numpy(), f.dec.to_numpy(float), f.gap.to_numpy(), level=f.level.to_numpy(),
                   m=.03, B=2000, n_shuffle=200, seed=41)
        q = dict(result=r, partner_sd=scale, decisions={k:op.verdict(r,k,m=.03)
                 for k in ("falls_both_ways","rises_with_gap","flat")})
    atomic(directory/"execute_SUMMARY.json", dict(unit=unit, mark=mark, **q))


def check(unit, directory):
    p = directory/"execute_SUMMARY.json"
    q = read(p)
    if q["unit"]!=unit or q["mark"]!=mark_of(unit):
        raise ValueError("Unit or mark disagrees with admission")
    if unit.startswith("CAL1-"):
        return {f.name:filehash(f) for f in (p, directory/"pf_dyad_yn.tsv")}
    if q["result"]["counts"]["B"]!=2000 or set(q["decisions"])!={"falls_both_ways","rises_with_gap","flat"}:
        raise ValueError("Incomplete gap table")
    return {p.name:filehash(p)}
