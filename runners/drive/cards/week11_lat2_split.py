"""Registered LAT2 analyses of setting-specific and person-wide feeling differences."""
import csv
from pathlib import Path

import numpy as np
import pandas as pd

from runners.stage14.common import atomic, filehash, read
from . import week11_bundle as bundle
from . import week11_lat2 as census

FIELDS = {
    "0014": ("loc_where", (10, 20, 25, 30, 55, 70, 90),
             ("well", "down", "frightened", "tense", "sleepy", "tired", "cheerful", "relaxed")),
    "0056": ("type_interaction", (1, 2, 3), ()),
    "0062": ("location", tuple(range(1, 9)),
             ("happy", "afraid", "sad", "balanced", "exhausted", "cheerful", "worried", "lively", "angry", "relaxed")),
    "0076": ("interaction_type", tuple(range(5)), ()),
}
DIGESTS = {
    "0014": "c064215e1640f2055f9cf47a3050a2130c3e286308a278b6a5fd391d50425f90",
    "0056": "a6c81ae529cb1aaa8022a67c916f271ac4e510ec426b3f113657e7bebecf3d26",
    "0062": "1c27ae6f25d972f870c836791a9906493cab4ce395c2d70754329750c4019293",
    "0076": "5923ffffa062b749dd1b0ec84b624d6c7c242b31627b07ed5b9a1efad98ae4e4",
}


def member(unit):
    key = unit.removeprefix("LAT2-split-")
    if key not in FIELDS or unit != "LAT2-split-" + key:
        raise ValueError("Unknown setting unit")
    return key


def source(key):
    path, = (census.directory(key) / "raw").glob("*_ts.tsv")
    return path


def feelings(key):
    with census.REGISTER.open(encoding="utf-8-sig", newline="") as stream:
        fields = [r for r in csv.DictReader(stream) if r["diary"] == key and r["occasion"] == "ESM"]
    specified = FIELDS[key][2]
    if specified:
        available = {r["provider_field_code"] for r in fields if r["provider_family"]}
        if not set(specified) <= available:
            raise ValueError("Missing source-register entry")
        return list(specified)
    names = [r["provider_field_code"] for r in fields if "feeling (" in r["registered_roles"]]
    if key == "0056":
        names = [n for n in names if n.startswith("int_") and n != "int_angry"]
    if not names or len(names) != len(set(names)):
        raise ValueError("Empty or duplicate registered feelings")
    return names


def design(unit):
    key = member(unit)
    reference = read(census.CROSSWALK)
    book = census.directory(key) / "DOCUMENTED_METADATA.json"
    census.require_fields(read(book), [FIELDS[key][0], *feelings(key)])
    pins = {source(key): DIGESTS[key], book: reference["openesm"][key]["dictionary_sha256"],
            census.CROSSWALK: census.CROSSWALK_HASH, census.REGISTER: reference["register_sha256"]}
    needs = ["LAT2-census"]
    if key == "0056":
        needs.extend(["ANG1-0056", "CAL4-ANG1-0056"])
    return dict(inputs=[*pins, Path(bundle.__file__), Path(census.week8_adm2.__file__), bundle.BASE / "ops/op_split.py"],
                expected=pins, operations=["execute"], cap=50000, peak=2., requires=needs,
                source="OpenESM "+key+" reviewed prompt ratings and documented setting codes")


def prepare(frame, key):
    setting, allowed, _ = FIELDS[key]
    if key == "0056":
        frame = frame.loc[frame["interaction"].eq(1)]
    frame = frame.dropna(subset=["id", "day", setting]).copy()
    if not frame[setting].isin(allowed).all() or frame["day"].mod(1).ne(0).any():
        raise ValueError("Undocumented category or nonintegral study day")
    counts = frame[setting].value_counts()
    # 0076 uses zero as a real category. Reserve a distinct code for the pooled tail.
    rare = counts.index[counts * 50 < len(frame)]
    other = max(allowed) + 1
    frame["setting_code"] = frame[setting].astype(int).mask(frame[setting].isin(rare), other)
    return frame, {str(int(code)): int(n) for code, n in sorted(counts.items())}, list(map(int, sorted(rare)))


def compare(frame, key, name, operator, margins, **draws):
    used = frame.dropna(subset=[name])
    lo, hi = (0, 100) if key == "0056" and name in ("int_pleasure", "int_activity") else (1, {"0014":7,"0056":6,"0062":7,"0076":5}[key])
    marks = used[name]
    if not marks.between(lo, hi).all() or marks.mod(1).ne(0).any():
        raise ValueError("Undocumented rating for " + name)
    if used.empty:
        return dict(status="no observed rating", people=0, occasions=0)
    codes = used["setting_code"].to_numpy(int)
    people = pd.factorize(used["id"], sort=True)[0]
    other = max(FIELDS[key][1]) + 1
    labels = ["other" if n == other else str(n) for n in sorted(set(codes))]
    fit = operator.run(marks.to_numpy(float), people, codes, used["day"].to_numpy(int) % 2,
                       names=labels, seed=42, **draws)
    supported = fit["counts"].get("n_people_used", 0)
    readings = {kind:operator.verdict(fit, kind, m=margin) for kind, margin in margins.items()} if supported >= 100 else {}
    return dict(status="registered readings" if readings else "descriptive below support floor",
                people=int(used["id"].nunique()), occasions=len(used),
                mean_person_rating=float(used.groupby("id")[name].mean().mean()), fit=fit, readings=readings)


def fixture():
    frame = pd.DataFrame({"id":np.repeat(np.arange(24), 12), "day":np.tile(np.arange(12), 24),
                          "interaction_type":np.tile([0, 0, 2, 2, 4, 4], 48)})
    frame.loc[0,"interaction_type"] = 1
    frame["pa"] = 1 + frame["interaction_type"]
    rated, counts, rare = prepare(frame, "0076")
    if rare != [1] or not {0, 5} <= set(rated["setting_code"]) or sum(counts.values()) != len(frame):
        raise ValueError("Rare category pooling changed the real zero code")
    result = compare(rated,"0076","pa",bundle.operator("split"),{"setting_bound":.55, "person_bound":.45},
                     B=12,n_shuffle=2,B_shuffle=4)
    if result["people"] != 24 or result["readings"] or result["fit"]["counts"]["n_rows"] != len(rated):
        raise ValueError("Constructed support or registered operator disagreed")
    try:
        prepare(frame.assign(interaction_type=9),"0076")
    except ValueError:
        return dict(zero_preserved=True, rare_category_pooled=True, invalid_codes_refused=True, low_support_descriptive=True)
    raise ValueError("Unknown category passed")


def run(unit, directory, mode):
    key = member(unit)
    parent = read(census.gear.ROOT / "LAT2-census/execute_SUMMARY.json")
    if mode != "execute" or unit not in {r["unit"] for r in parent["source_order"]}:
        raise ValueError("Missing census route")
    setting = FIELDS[key][0]
    names = feelings(key)
    cols = ["id","day",setting,*names] + (["interaction"] if key == "0056" else [])
    frame = pd.read_csv(source(key), sep="\t", usecols=cols, dtype={"id":str}, low_memory=False)
    rated, counts, rare = prepare(frame, key)
    margins = dict(setting_bound=.55, person_bound=.45)
    if key == "0056":
        cal = read(census.gear.ROOT / "CAL4-ANG1-0056/execute_SUMMARY.json")
        margins = dict(setting_bound=cal["setting_margin"], person_bound=cal["person_margin"])
    operator = bundle.operator("split")
    fits = {name:compare(rated,key,name,operator,margins,B=2000,n_shuffle=200) for name in names}
    atomic(directory / "execute_SUMMARY.json", dict(unit=unit,field=setting,setting_counts=counts,pooled_codes=rare,
           registered_feelings=names, margins=margins, ratings=fits, carried="ANG1-0056" if key == "0056" else None,
           source_limit=next(r["setting"]["reason"] for r in parent["dispositions"] if r["source"]==key)))


def check(unit, directory):
    p = directory / "execute_SUMMARY.json"
    result = read(p)
    if result["unit"] != unit or set(result["ratings"]) != set(feelings(member(unit))):
        raise ValueError("Incomplete setting comparison")
    return {p.name:filehash(p)}
