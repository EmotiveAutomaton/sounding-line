"""Whole-person halves and extended shuffles for the registered LAT2 setting readings."""
import hashlib
from pathlib import Path

import pandas as pd

from runners.stage14.common import atomic, filehash, read
from . import week11_lat2_split as split

FAMILIES = ("HLF3", "NUL12")


def register():
    rows = {}
    base = split.census.gear.ROOT
    for key in split.FIELDS:
        parent = "LAT2-split-" + key
        summary = base / parent / "execute_SUMMARY.json"
        if not (base / parent / "COMPLETE.json").exists():
            continue
        terminal = read(base / parent / "COMPLETE.json")
        if not terminal["verified"] or terminal["results"][summary.name] != filehash(summary):
            raise ValueError("Unverified setting fit")
        for item, row in read(summary)["ratings"].items():
            for reading, outcome in row.get("readings", {}).items():
                if outcome["verdict"] == "met":
                    suffix = "-".join(("LAT2",key,item.replace("_","-"),reading.replace("_","-")))
                    for family in FAMILIES:
                        name = family + "-" + suffix
                        if name in rows:
                            raise ValueError("Duplicate control unit")
                        rows[name] = (parent,key,item,reading)
    return rows


def design(unit):
    parent,key,_,_ = register()[unit]
    spec = split.design(parent)
    base = split.census.gear.ROOT / parent
    spec["inputs"] += [Path(__file__), Path(split.__file__), Path(split.census.__file__),
                       Path(split.census.gear.AUTHORITY).parent / "LAT2_CONTROLS.md",
                       base / "execute_SUMMARY.json", base / "COMPLETE.json"]
    spec.update(cap=2400 if unit.startswith("NUL12-") else 1100, requires=[parent], peak=2.)
    return spec


def halves(keys):
    # Use the same byte and bit for numeric and string-valued provider IDs.
    return keys.map({value:hashlib.sha256(value.encode("utf-8")).digest()[0] % 2 for value in keys.unique()})


def fixture():
    ids = pd.Series(["x01","002","x01","11","002","7","a"])
    h = halves(ids)
    if set(h) != {0,1} or not h.equals(halves(ids.iloc[::-1]).sort_index()) or h[0] != h[2]:
        raise ValueError("Whole-person hash fixture failed")
    return dict(strings_and_numeric_keys=True, invariant_to_order=True, whole_person=True)


def run(unit, folder, mode):
    if mode != "execute":
        raise ValueError(mode)
    parent,k,item,reading = register()[unit]
    data = read(split.census.gear.ROOT / parent / "execute_SUMMARY.json")
    original = data["ratings"][item]
    cols = ["id", "day", data["field"], item] + (["interaction"] if k=="0056" else [])
    frame = pd.read_csv(split.source(k),sep="\t",usecols=cols,dtype={"id":str},low_memory=False)
    rated, counts, rare = split.prepare(frame,k)
    if counts != data["setting_counts"] or rare != data["pooled_codes"]:
        raise ValueError("Setting coding differs from parent")
    operator = split.bundle.operator("split")
    def fit(subset, draws):
        return split.compare(subset,k,item,operator,data["margins"],B=2000,n_shuffle=draws)
    if unit.startswith("HLF3-"):
        groups = halves(rated["id"])
        panels = {str(i):fit(rated.loc[groups.eq(i)],200) for i in (0,1)}
        if sum(x["people"] for x in panels.values()) != original["people"]:
            raise ValueError("Person halves do not cover the eligible roster")
    else:
        full = fit(rated,2000)
        if any(full["fit"][k] != original["fit"][k] for k in ("counts","setting_share","var_person_plus_setting","var_person","var_setting")):
            raise ValueError("Extended shuffle changed the empirical fit")
        panels = {"full":full}
    atomic(folder / "execute_SUMMARY.json",dict(unit=unit,parent=parent,mark=item,registered_reading=reading,
           margin=data["margins"][reading],panels=panels,source_limit=data["source_limit"]))


def check(unit, folder):
    path = folder / "execute_SUMMARY.json"
    data = read(path)
    if data["unit"] != unit or set(data["panels"]) != ({"0","1"} if unit.startswith("HLF3-") else {"full"}):
        raise ValueError("Incomplete LAT2 control")
    return {path.name:filehash(path)}
