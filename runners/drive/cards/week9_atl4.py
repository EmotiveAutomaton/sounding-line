"""Week 9 descriptive diary atlas, with one metered unit per source.

DESIGN CHECK (2026-11-30). Lessons read: LESSONS §§2–5, calibration,
dependence and measurement support. Gates, null/alternative/direction:
under the null, arbitrary person labels cannot systematically preserve slope
ranks across odd and even days. Under the alternative, planted person slopes
repeat. A floor alone can imitate personal slopes and cannot clear that gate.
Verdict bands per arm, exhaustive: every atlas number is descriptive. A
floor share above one fifth holds the primary for the robust operator. A
share at or below one fifth admits the plain fit. An unbound scale or an
unsupported pair supplies no estimate.
Only aggregate fields of the unchanged operator may leave the fitting process.
"""
import csv
from pathlib import Path
import re

import numpy as np
import pandas as pd
from scipy.stats import rankdata

from . import week8_adm2, week8_diary_items, week9_block2_game, week9_local as local, week9_replay
from runners.stage14.common import filehash, read


REPLAY = "ATL4-person-slopes-replay"
PREFIX = "ATL4-person-diary-"
REPO = local.bundle.gear.REPO
CATALOG = REPO / "results/phase_2_4_stage_15/WEEK8/ADM3_FIELDS.csv"
OLD = REPO / "results/phase_2_4_stage_15/raw/drive-week8-20261127/ADM3-diary-fields-and-runs-v2"


def fields(member):
    with CATALOG.open(encoding="utf-8-sig", newline="") as handle:
        return [row for row in csv.DictReader(handle)
                if row["diary"] == member and row["registered_roles"]]


def limits(member, item):
    if item["variable_type"] not in {"binary", "rating_scale"}:
        return None
    labels = item["labels"]
    # A complete contiguous coding range, or two documented endpoints and the
    # matching category count. Omit special response codes instead of ranking them.
    codes = {int(v) for v in re.findall(r"(?:^|[;\n])\s*(-?\d+)\s*[=.:)]", labels)}
    count = str(item["answer_categories"]).strip()
    if len(codes) >= 2 and count.isdigit() and min(codes) >= 0 and max(codes)-min(codes)+1 == int(count):
        return min(codes), max(codes)
    if member == "0070" and item["variable_type"] == "rating_scale" and count == "101" and not labels.strip():
        return week8_diary_items.BOUNDS[member]
    return None


def source(unit):
    member = unit.removeprefix(PREFIX)
    catalog = fields(member)
    if not unit.startswith(PREFIX) or not re.fullmatch(r"\d{4}", member) or not catalog:
        raise ValueError("Unknown atlas source")
    root = week8_adm2.data_root()
    slug = "openesm-" + member
    registry = root / "_registry/REGISTRY.json"
    rights = root / "_registry/REPORTING_R48_INDEX.json"
    entry, = [s for s in read(registry)["sources"] if s["slug"] == slug]
    terms, = [s for s in read(rights)["sources"] if s["slug"] == slug]
    if entry["status"] != "held" or entry["path"] != "open/"+slug or terms["r48_class"] != "P":
        raise ValueError("Source or rights changed")
    folder = (root / entry["path"]).resolve()
    info = (root / entry["source"]).resolve()
    info.relative_to(folder)
    tab, = [v for v in read(info)["local_files"] if v["path"].lower().endswith("_ts.tsv")]
    table = (root / tab["path"]).resolve()
    table.relative_to(folder)
    meta = folder / "DOCUMENTED_METADATA.json"
    old = OLD / "execute_INVENTORY.json"
    inv = read(old)[member]
    pins = {table:inv["table_sha256"], meta:inv["dictionary_sha256"],
            old:read(OLD/"COMPLETE.json")["results"][old.name]}
    if tab["sha256"] != pins[table]:
        raise ValueError("Original differs from ADM3")
    inputs = [*pins, OLD/"COMPLETE.json", CATALOG, registry, rights, info,
              Path(week8_adm2.__file__), Path(week8_diary_items.__file__)]
    return member, catalog, table, meta, inv, inputs, pins


def design(unit):
    if unit == REPLAY:
        info = week9_block2_game.replay_design("ATL4", 6000)
        info["inputs"].append(Path(week9_replay.__file__))
        return info
    member, _, _, _, _, inputs, expected = source(unit)
    return local.design("ATL4", "openESM "+member+", class P", inputs, expected, 20000, 1.7, [REPLAY])


def cutoff(share):
    return share > .2


def repeat_probability(op, y, x, people, half, result):
    # Pair an odd-day slope with a randomly reassigned even-day slope. This
    # secondary test supplies a p-value for the eventual shelf-wide FDR table.
    _, ids = np.unique(people, return_inverse=True)
    n = int(ids.max())+1
    design = np.column_stack((np.ones(len(x)), x))
    fits = [op._fit(op._stats(design, y, ids, n, half == h), 2, "pooled") for h in (0, 1)]
    mask = fits[0][2] & fits[1][2]
    if mask.sum() != result["counts"]["n_repeat"]:
        raise ValueError("Unexpected repeat roster")
    if mask.sum() < 3:
        return None
    a, b = [rankdata(fit[0][mask, 1]) for fit in fits]
    a -= a.mean()
    b -= b.mean()
    norm = np.linalg.norm(a)*np.linalg.norm(b)
    if norm == 0:
        return None
    observed = a @ b
    np.testing.assert_allclose(observed/norm, result["repeat"]["slope_0"]["r"], atol=1e-9)
    rng = np.random.default_rng(39)
    ge = sum(a @ rng.permutation(b) >= observed for _ in range(2000))
    return (1+ge)/2001


def fixture():
    op = local.bundle.operator("person_slopes")
    rng = np.random.default_rng(39)
    people = np.repeat(np.arange(24), 24)
    half = np.tile(np.arange(24)%2, 24)
    x = rng.normal(size=len(people))
    y = people/8 + (people/10)*x + rng.normal(0, .04, len(x))
    ans = op.run(y, x, people, half, B=80, seed=39)
    assert ans["repeat"]["slope_0"]["repeat_sb"] > .9
    assert repeat_probability(op, y, x, people, half, ans) < .01
    assert not cutoff(.2) and cutoff(.21)
    assert limits("test", dict(variable_type="rating_scale", labels="1 = low\n7 = high", answer_categories="7")) == (1,7)
    return dict(planted_slope_repeats=True, strict_floor_boundary=True, permutation_roster_checked=True)


def run(unit, directory, mode):
    if unit == REPLAY:
        return week9_block2_game.replay("slopes", directory, mode)
    member, catalog, table, meta, inv, _, _ = source(unit)
    dictionary = {r["name"]:r for r in read(meta)["features"]}
    roles = {r["provider_field_code"]:r["registered_roles"] for r in catalog}
    feelings = [k for k, role in roles.items() if re.search(r"(?:^|, )feeling \(", role)]
    predictors = [k for k, role in roles.items() if re.search(r"(?:^|, )(?:need|event) \(", role)]
    bounds = {k:limits(member, dictionary[k]) for k in dict.fromkeys(feelings+predictors)}
    clock = inv.get("clock")
    if clock not in ("day","date","datetime"):
        local.summary(directory, mode, {"catalog_fields":len(bounds)}, fixture(), {"status":"no verified day"})
        return
    frame = pd.read_csv(table, sep="\t", usecols=["id", clock, *[k for k,v in bounds.items() if v]],
                        dtype="string")
    frame = frame.loc[frame.id.notna() & frame.id.str.strip().ne("")].copy()
    if clock == "day":
        day = pd.to_numeric(frame[clock], errors="coerce")
        day = day.where(day.between(0,9999) & day.eq(day.round()))
    else:
        stamp = frame[clock].str.extract(r"^(\d{4}-\d{2}-\d{2})(?:$|[ T])", expand=False)
        dates = pd.to_datetime(stamp, format="%Y-%m-%d", errors="coerce")
        day = (dates-dates.groupby(frame.id).transform("min")).dt.days+1
    for k, span in bounds.items():
        if span:
            val = pd.to_numeric(frame[k], errors="coerce")
            frame[k] = val.where(val.between(*span)).astype(float)
    counts = dict(people=frame.id.nunique(), occasions=len(frame), missing_day=day.isna().sum(),
                  missing_values={k:int(frame[k].isna().sum()) for k,v in bounds.items() if v},
                  unbound_scales=[k for k,v in bounds.items() if not v])
    cells = {}
    op = local.bundle.operator("person_slopes")
    for y in feelings:
        for x in predictors:
            if x == y:
                continue
            key = y+" / "+x
            if not bounds[y] or not bounds[x] or dictionary[y]["assessment_type"] != dictionary[x]["assessment_type"]:
                cells[key] = {"void":"scale or contemporaneous assessment did not bind"}
                continue
            valid = day.notna() & frame[y].notna() & frame[x].notna()
            if frame.loc[valid, "id"].nunique() < 3 or frame.loc[valid, x].nunique() < 2:
                cells[key] = {"void":"insufficient people or predictor variation"}
                continue
            observed = frame[y].dropna()
            floor = float(observed.eq(bounds[y][0]).mean())
            people = pd.factorize(frame.loc[valid,"id"])[0]
            half = day[valid].to_numpy(dtype=int)%2
            outcome = frame.loc[valid,y].to_numpy()
            values = frame.loc[valid,x].to_numpy() - np.mean(bounds[x])
            ans = op.run(outcome, values, people, half, B=2000, seed=39)
            cells[key] = dict(feeling_family=roles[y], days_per_person_median=float(
                day[valid].groupby(people).nunique().median()), floor_share=floor, plain_description_only=cutoff(floor),
                robust_status="held at settings replay" if cutoff(floor) else "not required",
                counts=ans["counts"], level=ans["repeat"].get("level"), slope=ans["repeat"].get("slope_0"),
                heldout=ans["heldout"]["pooled_minus_group_slopes"],
                slope_repeat_p=None if cutoff(floor) else repeat_probability(op,outcome,values,people,half,ans))
    local.summary(directory, mode, counts, fixture(), dict(cells=cells, status="descriptive"))


def check(unit, directory):
    if unit == REPLAY:
        return week9_replay.check(unit, directory)
    return local.checked(unit, directory)
