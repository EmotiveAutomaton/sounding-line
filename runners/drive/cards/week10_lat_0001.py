"""LAT1. Lack of companionship and direct feelings in openESM diary 0001.

DESIGN CHECK. A drifting need can make the past and the future equally
predictive. A carried shortfall should favour the past. The original item
measures lack, so increasing answers already indicate shortfalls. Preserve
unanswered occasions and original calendar gaps. The entire source has
79 people, below the 100-person floor for a verdict.
"""
import csv
from pathlib import Path

import pandas as pd

from runners.stage14.common import atomic, filehash, read
from . import week10_lat1 as diary, week10_lat_0060 as scales, week8_adm2
from .week10_bundle import operator

UNIT = "LAT1-0001"
NEED = "alone"
FEELINGS = {"angry": "anger", "irritable": "irritability", "nervous": "nervousness",
            "worry": "worry", "tired": "tiredness"}
TABLE_HASH = "6d938316e64af263577fb7ab421519618fbed631f33da53382eb20eb715e0070"
BOOK_HASH = "e7ebf5b97fd3865626a439f871bb3c874b3d6fece6cad2e67b724cd4a48dccb7"


def binding():
    root = week8_adm2.data_root()
    registry = root / "_registry/REGISTRY.json"
    terms = root / "_registry/REPORTING_R48_INDEX.json"
    slug = "openesm-0001"
    source, = [v for v in read(registry)["sources"] if v["slug"] == slug]
    term, = [v for v in read(terms)["sources"] if v["slug"] == slug]
    if (source["status"], source["path"], term["r48_class"]) != ("held", "open/"+slug, "P"):
        raise ValueError("Source or terms changed")
    folder = (root/source["path"]).resolve()
    receipt = (root/source["source"]).resolve()
    receipt.relative_to(folder)
    original, = [v for v in read(receipt)["local_files"] if v["path"].lower().endswith("_ts.tsv")]
    table = (root/original["path"]).resolve()
    table.relative_to(folder)
    book = folder/"DOCUMENTED_METADATA.json"
    inventory = diary.INVENTORY/"execute_INVENTORY.json"
    terminal = diary.INVENTORY/"COMPLETE.json"
    proof = read(terminal)
    entry = read(inventory)["0001"]
    if not proof["verified"] or proof["results"][inventory.name] != filehash(inventory):
        raise ValueError("Inventory authentication failed")
    if (entry["clock"], entry["unorderable_records"], original["sha256"],
        entry["table_sha256"], entry["dictionary_sha256"]) != ("day", 0, TABLE_HASH, TABLE_HASH, BOOK_HASH):
        raise ValueError("Original diary or day order changed")
    if filehash(book) != BOOK_HASH:
        raise ValueError("Dictionary differs from reviewed edition")
    with table.open(encoding="utf-8-sig", newline="") as stream:
        header = next(csv.reader(stream, delimiter="\t"))
    features = read(book)["features"]
    for name, family in {NEED: "loneliness", **FEELINGS}.items():
        item, = [f for f in features if f["name"] == name]
        if (header.count(name), item["construct"].split(",")[0], item["assessment_type"],
            str(item["answer_categories"])) != (1, family, "ESM", "5"):
            raise ValueError("Unexpected item family, occasion or scale for "+name)
        if "1 = Not at all" not in item["labels"] or "5 = Extrem" not in item["labels"]:
            raise ValueError("Unknown response direction")
    if header.count("id") != 1 or header.count("day") != 1:
        raise ValueError("Ambiguous clock or person key")
    return table, [registry, terms, receipt, book, table, inventory, terminal]


def design(unit):
    if unit != UNIT:
        raise ValueError(unit)
    table, inputs = binding()
    op = diary.bundle.BASE/"ops/op_pid.py"
    return dict(inputs=[*inputs, op, Path(diary.__file__), Path(scales.__file__),
                        Path(diary.bundle.__file__), Path(week8_adm2.__file__),
                        diary.bundle.gear.AUTHORITY.parent/"LAT1_0001_BINDING.md"],
                expected={table: TABLE_HASH, op: diary.bundle.materialize()[op]},
                operations=["execute"], peak=3.5, cap=15000,
                source="openESM 0001, lack of companionship and five direct feeling items")


def fixture():
    proof = scales.fixture()
    values = scales.scale(pd.Series([1, None, 5]), (1,5))
    assert values.iloc[0] < values.iloc[2] and pd.isna(values.iloc[1])
    return dict(proof, higher_is_more_shortfall=True)


def run(unit, directory, mode):
    if (unit, mode) != (UNIT, "execute"):
        raise ValueError((unit, mode))
    table, _ = binding()
    names = [NEED, *FEELINGS]
    frame = pd.read_csv(table, sep="\t", usecols=["id","day",*names], dtype={"id":"string"})
    frame = frame.loc[frame.id.notna() & frame.id.str.strip().ne("")].copy()
    frame["ordinal"] = pd.to_numeric(frame.day, errors="raise")
    if frame.ordinal.isna().any() or (frame.ordinal % 1 != 0).any():
        raise ValueError("Missing or fractional calendar day")
    for name in names:
        frame[name] = scales.scale(frame[name], (1,5))
    span = frame.groupby("id").ordinal.agg(["min","max"])
    median = float((span["max"]-span["min"]+1).median())
    window = 2 if 8 <= median <= 10 else 7
    op = operator("pid")
    panels, support = {}, {}
    for name in FEELINGS:
        daily, observed = diary.pair_days(frame, NEED, name)
        pair = NEED+"-"+name
        support[pair] = dict(same_occasion_rows=observed, complete_days=int(daily[[NEED,name]].notna().all(axis=1).sum()))
        people = pd.factorize(daily.id, sort=True)[0]
        for target in ("same","next"):
            key = pair+"-"+target
            path = directory/(key+".json")
            if not path.exists():
                result = op.run(people, daily.ordinal.to_numpy(int), daily[NEED].to_numpy(float),
                                daily[name].to_numpy(float), target=target, window=window,
                                skip=int(target=="same"), m=.003, B=2000, n_shuffle=200, seed=41)
                atomic(path, result)
            panels[key] = read(path)
            atomic(directory/"PANELS_DONE.json",dict(panels_complete=len(panels), total=2*len(FEELINGS)))
    atomic(directory/"execute_SUMMARY.json",dict(unit=unit, registered_pairs=len(FEELINGS), source_people=len(span),
           median_calendar_span=median, window_days=window, support=support, panels=panels,
           inventory_sha256=filehash(diary.INVENTORY/"execute_INVENTORY.json")))


def check(unit, directory):
    path = directory/"execute_SUMMARY.json"
    result = read(path)
    keys = {NEED+"-"+name+"-"+target for name in FEELINGS for target in ("same","next")}
    if unit != UNIT or result["unit"] != UNIT or set(result["panels"]) != keys or result["source_people"] != 79:
        raise ValueError("Roster or comparison grid changed")
    for key in keys:
        panel = result["panels"][key]
        if panel != read(directory/(key+".json")) or panel["counts"]["B"] != 2000:
            raise ValueError("Unverified panel "+key)
    return {path.name: filehash(path)}
