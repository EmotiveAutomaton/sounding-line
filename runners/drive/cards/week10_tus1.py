"""TUS1. Does company add more meaning to activities with higher activity scores?

DESIGN CHECK (LESSONS sections 3–5). Fit the two additive scores on other
respondents. The registered operator checks the product against a curved sum,
within-person ranks and shuffled residuals. A positive interaction and a
smaller low-score lift are both required by the sheet. Coded corners are
descriptive. Missing company and families without a specified corner stay
uncoded. Count both. An episode with several companions enters once.
"""
from pathlib import Path

import numpy as np
import pandas as pd

from . import week8_mng1 as source
from . import week10_bundle as bundle
from runners.stage14.common import atomic, filehash, freeze, read


UNITS = ("TUS1-product", "TUS1-corners-H", "TUS1-corners-S", "TUS1-years")
MARGIN = .016
SEED = 41


def design(unit):
    if unit not in UNITS:
        raise ValueError(unit)
    _, pins, docs = source.sources()
    operator = bundle.BASE / "ops/op_product.py"
    pins[operator] = bundle.materialize()[operator]
    corners = unit.startswith("TUS1-corners")
    return dict(inputs=[*pins, *docs, Path(source.__file__), Path(bundle.__file__)],
                expected=pins, source="atus-wellbeing-activity-who",
                cap=4000 if corners else 65000, peak=3.0 if corners else 8.0,
                operations=["execute"])


def company_code(groups):
    return next((g for g in (2, 1, 3, 4, 5, 0) if g in groups), -1)


def load_episodes():
    years, _, _ = source.sources()
    parts, counts = [], []
    for year, files in sorted(years.items()):
        weight = "WUFNACTWT" if year == 2021 else "WUFNACTWTC"
        ratings = source.read_source(files["wb"], [*source.KEYS, "WUMEANING", "WUHAPPY", weight])
        activities = source.read_source(files["act"], [*source.KEYS, "TRCODE"])
        companions = source.read_source(files["who"], [*source.KEYS, "TUWHO_CODE"])
        frame, meta = source.project(year, ratings, activities, companions)
        frame["group"] = frame.company.map(company_code)
        frame["year"] = year
        parts.append(frame[["TUCASEID", "WUMEANING", "activity", "group", "year"]])
        counts.append(meta)
    frame = pd.concat(parts, ignore_index=True)
    if len(frame) != 121644:
        raise ValueError("Eligible episode count differs from the registered MNG1 roster")
    frame["person"] = frame.groupby(["year", "TUCASEID"], sort=True).ngroup()
    frame["y"] = frame.WUMEANING / frame.WUMEANING.std(ddof=0)
    frame["centred"] = frame.WUMEANING - frame.groupby("person").WUMEANING.transform("mean")
    return frame, counts


def panel(frame, op, halves):
    y = frame.y.to_numpy()
    person = frame.person.to_numpy()
    scores = op.crossfit_scores(y, frame.activity, frame.group, person, seed=SEED)
    groups = {"joint": np.ones(len(frame), dtype=bool)}
    if halves:
        groups.update({f"half{h}": scores["half"] == h for h in (0, 1)})
    fits = {}
    for name, take in groups.items():
        fit = op.run(y[take], scores["a"][take], scores["b"][take], person[take],
                     within=True, m=MARGIN, seed=SEED)
        fits[name] = dict(fit=fit, readings={k: op.verdict(fit, k, m=MARGIN)
                          for k in ("product", "not_sum_alone", "low_a_still_high")})
    if halves:
        estimates = [fits[f"half{h}"]["fit"]["interaction"] for h in (0, 1)]
        fits["mean_half_interaction"] = (float(np.mean([v["est"] for v in estimates]))
                                         if all(v and v["est"] is not None for v in estimates) else None)
    return fits


def codes(frame, coding):
    # Family indices follow the reviewed MNG1 map. Faith keeps its H coding
    # in S: the only changed assignment the sheet specifies is care.
    known = frame.activity.isin([0, 1, 2, 3, 4, 6, 7, 8, 9]) & frame.group.ge(0)
    high_a = frame.activity.isin([2, 3, 9] + ([0, 1] if coding == "S" else []))
    high_b = frame.activity.isin([0, 1, 8, 9]) | frame.group.gt(0)
    return np.where(known, 2 * high_a.astype(int) + high_b.astype(int), -1)


def corners(frame, coding, draws=2000):
    group = codes(frame, coding)
    ids, pid = np.unique(frame.person, return_inverse=True)
    num = np.zeros((len(ids), 4))
    den = np.zeros_like(num)
    keep = group >= 0
    np.add.at(num, (pid[keep], group[keep]), frame.centred.to_numpy()[keep])
    np.add.at(den, (pid[keep], group[keep]), 1)
    rng = np.random.default_rng(SEED)
    sims = []
    for _ in range(draws):
        weights = np.bincount(rng.integers(len(ids), size=len(ids)), minlength=len(ids))
        total = weights @ den
        sims.append(np.divide(weights @ num, total, out=np.full(4, np.nan), where=total > 0))
    table = []
    for col in range(4):
        values = np.array(sims)[:, col]
        n = int((den[:, col] > 0).sum())
        interval = (np.quantile(values, [.025, .975]).tolist() if n and np.isfinite(values).all() else [None, None])
        table.append(dict(a=col // 2, b=col % 2, n=n, episodes=int(den[:, col].sum()),
                          estimate=float(num[:, col].sum()/den[:, col].sum()) if n else None,
                          lower=interval[0], upper=interval[1]))
    return dict(corners=table, uncoded=int((~keep).sum()))


def fixture():
    op = bundle.operator("product")
    assert [company_code(v) for v in ({1, 2}, {3, 4}, {0}, set())] == [2, 3, 0, -1]
    frame = pd.DataFrame(dict(activity=[0, 8, 2, 4, 6, 10, 3], group=[0, 0, 0, 3, 0, 0, -1]))
    assert codes(frame, "H").tolist() == [1, 1, 2, 1, 0, -1, -1]
    assert codes(frame, "S").tolist() == [3, 1, 2, 1, 0, -1, -1]
    grid = pd.DataFrame(dict(person=np.repeat(np.arange(32), 4), activity=np.tile([4, 8, 2, 9], 32),
                             group=0, centred=np.tile([-2., 0., 0., 2.], 32)))
    assert [r["estimate"] for r in corners(grid, "H", 8)["corners"]] == [-2, 0, 0, 2]
    row = np.tile([0, 0, 1, 1], 32)
    col = np.tile([0, 1, 0, 1], 32)
    y = 2.*row + col
    scores = op.crossfit_scores(y, row, col, grid.person, seed=SEED)
    changed = y + (scores["half"] == 0) * row * 80.
    check = op.crossfit_scores(changed, row, col, grid.person, seed=SEED)
    take = scores["half"] == 0
    assert np.allclose(check["a"][take], scores["a"][take]) and np.allclose(scores["a"], 2*row-1)
    assert np.allclose(scores["b"], col-.5) and not np.allclose(check["a"][~take], scores["a"][~take])
    return dict(constructed=True, checks=["company precedence and exclusions", "two corner codings",
                "centred episode means", "opposite-person-half fit and leakage perturbation"])


def run(unit, directory, mode):
    if unit not in UNITS or mode != "execute":
        raise ValueError((unit, mode))
    frame, counts = load_episodes()
    if unit.startswith("TUS1-corners"):
        results = corners(frame, unit[-1])
    else:
        datasets = ([("pooled", frame)] if unit == "TUS1-product" else frame.groupby("year", sort=True))
        results = {}
        for key, group in datasets:
            path = directory / f"panel-{key}.json"
            if not path.exists():
                atomic(path, panel(group.loc[group.group.ge(0)], bundle.operator("product"), key == "pooled"))
            results[str(key)] = read(path)
    freeze(directory/(mode+"_SUMMARY.json"), dict(unit=unit, years=counts, outcome_sd=float(frame.WUMEANING.std(ddof=0)),
           unweighted=True, company_missing=int(frame.group.lt(0).sum()), results=results))


def check(unit, directory):
    path = directory/"execute_SUMMARY.json"
    value = read(path)
    if value["unit"] != unit or sum(y["eligible"] for y in value["years"]) != 121644 or not value["results"]:
        raise ValueError("Incomplete TUS1 result")
    return {path.name: filehash(path)}
