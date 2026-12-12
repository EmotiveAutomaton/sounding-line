"""LAT2's two registered Neuroticism tables, using the Week 11 cells operator."""
from pathlib import Path

import numpy as np
import pandas as pd

from runners.stage14.common import atomic, filehash, read
from . import week11_bundle as bundle
from . import week11_lat2 as census

TRAIT = "Neuroticism"
FIELDS = {"0010": ("worried", "fearful", "sad", "cheerful", "relaxed"),
          "0056": ("overwhelmed", "occup_anxious", "occup_sad")}
REVERSE = {4, 5, 6, 7, 8, 13, 14, 15}
ITEMS = [f"ialneuro_{i}" for i in range(1, 17)]
PINS = {
    "0010": ("811f41aeaeb8dbfaa67ca8f8a5387d222701c42fc316f9eb3d61326d138bc8ee",
             "159da00094e03bc1d078f300622324e7a7d11cbc9793fce6a704dfb973a1708f"),
    "0056": ("a6c81ae529cb1aaa8022a67c916f271ac4e510ec426b3f113657e7bebecf3d26",
             "e93e142c9c1a66900688fcff60efd5326c79239f85414c287dd076e8c35dc29e"),
}


def member(unit):
    for name in FIELDS:
        if unit == "LAT2-cells-" + name:
            return name
    raise ValueError("Unknown LAT2 trait unit")


def sources(k):
    base = census.directory(k) / "raw"
    if k == "0010":
        return base / "0010_geschwind_ts.tsv", base / "0010_geschwind_static.tsv"
    originals = census.week8_adm2.data_root() / "incoming/emotions-trx1-0057-0056"
    return base / "0056_ryvkina_ts.tsv", originals / "Study1_BothWaves_Traitdata_inclWave1[2]-only.csv"


def design(unit):
    k = member(unit)
    pins = dict(zip(sources(k), PINS[k]))
    pins[census.TRAITS] = census.TRAIT_HASH
    pins.update({census.ROOT / p: h for p, h in read(census.TRAITS)["baseline_pins"].items()})
    return dict(inputs=[*pins, Path(census.__file__), Path(census.week8_adm2.__file__), Path(bundle.__file__),
                        bundle.BASE / "ops/op_cells.py"], expected=pins, operations=["execute"], cap=25000,
                peak=3., requires=["LAT2-census"], source="OpenESM diary " + k + " and its reviewed baseline Neuroticism measure")


def baseline(k, table):
    """Retain missing composites and refuse a discordant repeated baseline."""
    person = "id" if k == "0010" else "id_for_merging"
    if table[person].isna().any():
        raise ValueError("Missing baseline key")
    if k == "0010":
        scores = pd.to_numeric(table["neuroticism"], errors="raise").groupby(table[person])
        if scores.nunique().gt(1).any():
            raise ValueError("Discordant repeated baseline")
        return scores.first()
    if table[person].duplicated().any():
        raise ValueError("Repeated trait key")
    values = table.set_index(person)[ITEMS].apply(pd.to_numeric, errors="raise")
    valid = values.isin(range(1, 6)).all(axis=1)
    columns = [f"ialneuro_{i}" for i in sorted(REVERSE)]
    values.loc[:, columns] = 6 - values[columns]
    return values.mean(axis=1, skipna=False).where(valid)


def inputs(k, observations, scores):
    route, code = ("study_period", 0) if k == "0010" else ("interaction", 2)
    f = observations.loc[observations[route].eq(code)].copy()
    if f["id"].isna().any():
        raise ValueError("Missing diary key on the registered form")
    keys = pd.Index(sorted(f["id"].unique()))
    aligned = scores.reindex(keys)
    if k == "0056":
        scale = aligned.std()
        if not np.isfinite(scale) or scale <= 0:
            raise ValueError("Baseline has no observed spread")
        aligned = (aligned - aligned.mean()) / scale
    f = f.dropna(subset=["day"])
    if f["day"].mod(1).ne(0).any():
        raise ValueError("Nonintegral study day")
    marks = f[list(FIELDS[k])].apply(pd.to_numeric, errors="raise")
    maximum = 7 if k == "0010" else 6
    if (marks.notna() & ~marks.isin(range(1, maximum + 1))).any().any():
        raise ValueError("Undocumented mark scale")
    return aligned, marks, keys.get_indexer(f["id"]), f["day"].to_numpy(int)


def fit(k, parts, **draws):
    scores, marks, people, days = parts
    names = list(FIELDS[k]) if k == "0010" else ["Stress", "FEAR", "SADNESS"]
    pairs = [] if k == "0010" else [(TRAIT, a, b, 1, 1) for a, b in
                                      (("FEAR", "Stress"), ("Stress", "FEAR"), ("SADNESS", "Stress"), ("Stress", "SADNESS"))]
    return bundle.operator("cells").run(scores.to_numpy(float)[:, None], marks.to_numpy(float),
                                        person=people, day=days, pairs=pairs, trait_names=[TRAIT],
                                        mark_names=names, seed=42, **draws)


def fixture():
    ids = pd.Index([f"p{i}" for i in range(48)])
    levels = np.arange(len(ids)) % 5 + 1
    scores = baseline("0010", pd.DataFrame({"id": ["a","a","b"], "neuroticism": [3,3,np.nan]}))
    assert scores["a"] == 3 and pd.isna(scores["b"])
    try:
        baseline("0010", pd.DataFrame({"id":["a","a"],"neuroticism":[1,2]}))
    except ValueError:
        pass
    else:
        raise AssertionError("Discordant baseline accepted")
    labels = pd.DataFrame({c: 6 - levels if i in REVERSE else levels for i, c in enumerate(ITEMS, 1)})
    labels["id_for_merging"] = ids
    assert np.array_equal(baseline("0056", labels), levels)
    labels.loc[0, ITEMS[0]] = 8
    assert pd.isna(baseline("0056", labels).iloc[0])
    for k in FIELDS:
        route, code = ("study_period",0) if k == "0010" else ("interaction",2)
        f = pd.DataFrame({"id": np.repeat(ids, 8), "day": np.tile(np.arange(1,9), len(ids)), route: code})
        for j, name in enumerate(FIELDS[k]):
            f[name] = np.repeat(levels if j % 2 == 0 else 6-levels, 8)
        other = f.iloc[[0]].assign(**{route:code+1, FIELDS[k][0]:99})
        parts = inputs(k, pd.concat([f,other]), pd.Series(levels,index=ids))
        assert len(parts[1]) == len(f)
        result = fit(k, parts, B=8, n_perm=4, n_shuffle=0)
        assert result["table"]["n"][0] == [48] * len(FIELDS[k])
        assert result["table"]["rho"][0][0] > .99 and result["table"]["rho"][0][1] < -.99
    return dict(stored_trait_join=True, missings_preserved=True, discordant_score_refused=True,
                keyed_composite=True, outside_form_excluded=True, both_table_shapes_and_directions=True)


def run(unit, folder, mode):
    if mode != "execute":
        raise ValueError(mode)
    k = member(unit)
    parent = read(census.gear.ROOT / "LAT2-census/execute_SUMMARY.json")
    if unit not in {row["unit"] for row in parent["source_order"]}:
        raise ValueError("Source census did not bind the trait unit")
    diary, static = sources(k)
    key = "id" if k == "0010" else "id_for_merging"
    labels = pd.read_csv(static, sep="\t" if k == "0010" else ",", usecols=[key, *(["neuroticism"] if k == "0010" else ITEMS)], dtype={key:str})
    route = "study_period" if k == "0010" else "interaction"
    f = pd.read_csv(diary, sep="\t", usecols=["id","day",route,*FIELDS[k]], dtype={"id":str})
    parts = inputs(k, f, baseline(k, labels))
    scores, marks, codes, days = parts
    both = np.isfinite(scores.to_numpy(float))[codes]
    support = {}
    for col in FIELDS[k]:
        ok = marks[col].notna().to_numpy() & both
        counted = np.bincount(codes[ok], minlength=len(scores))
        odd = np.bincount(codes[ok & (days % 2 == 1)], minlength=len(scores))
        even = counted - odd
        support[col] = dict(dated_ratings=int(counted.sum()), people_four=int((counted >= 4).sum()),
                            people_with_both_days=int(((counted >= 4) & (odd > 0) & (even > 0)).sum()))
    result = fit(k, parts, B=2000, n_perm=200, n_shuffle=200)
    atomic(folder / "execute_SUMMARY.json", dict(unit=unit, fit=result, support=support,
           source_people=len(scores), people_with_baseline=int(scores.count()), dated_prompts=len(marks),
           decision="Descriptive trait table. A margin reading on 0056 requires its filed source-sized calibration."))


def check(unit, folder):
    path = folder / "execute_SUMMARY.json"
    r = read(path)
    names = FIELDS[member(unit)]
    if r["unit"] != unit or set(r["support"]) != set(names) or len(r["fit"]["table"]["n"][0]) != len(names):
        raise ValueError("Unverified trait table")
    return {path.name: filehash(path)}
