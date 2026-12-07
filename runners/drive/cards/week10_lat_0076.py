"""LAT1 on the three 0076 shortfall proxies named in the Week 10 sheet."""
import csv
from pathlib import Path

import pandas as pd
from runners.stage14.common import atomic, filehash, read
from . import week10_lat_crosswalk as reviewed, week10_str1 as predecessor

UNIT = "LAT1-0076"
FORMS = {"ESM": (("want_other_people",), ("pa", "energy", "fidgety")),
         "Daily": (("productive", "self_esteem"), ("stressed",))}
PAIRS = [(n, f) for needs, feelings in FORMS.values() for n in needs for f in feelings]


def design(unit):
    if unit != UNIT:
        raise ValueError(unit)
    _, signed, _, table, sha, sources = predecessor.binding("STR1-0076")
    if signed != ("stressed", "-productive", "-self_esteem", "want_other_people"):
        raise ValueError("Earlier proxy definitions changed")
    inventory = reviewed.diary.INVENTORY / "execute_INVENTORY.json"
    terminal = inventory.with_name("COMPLETE.json")
    proof = read(terminal)
    record = read(inventory)["0076"]
    if not proof["verified"] or proof["results"][inventory.name] != filehash(inventory):
        raise ValueError("Unverified source inventory")
    if (record["clock"], record["unorderable_records"], record["ordered_people"]) != ("day", 0, 519):
        raise ValueError("Source day or roster changed")
    root = reviewed.week8_adm2.data_root()
    crosswalk = root / "_handoffs/repo-requests/DC-20261207-W10-LAT1/02-event-diaries/CROSSWALK.json"
    edition, = [v for v in read(crosswalk)["members"] if v["member"] == "0076"]
    book = root / edition["dictionary"]
    if table.resolve() != (root / edition["table"]).resolve() or sha != record["table_sha256"] or edition["table_sha256"] != sha or record["dictionary_sha256"] != edition["dictionary_sha256"]:
        raise ValueError("The archive and original inventory do not identify one edition")
    features = read(book)["features"]
    with table.open(encoding="utf-8-sig", newline="") as stream:
        header = next(csv.reader(stream, delimiter="\t"))
    for form, (needs, feelings) in FORMS.items():
        for field in (*needs, *feelings):
            item, = [f for f in features if f["name"] == field]
            if (header.count(field), item["assessment_type"], item["variable_type"]) != (1, form, "rating_scale"):
                raise ValueError("Form or rating type changed: " + field)
            if "1." not in item["labels"] or "5." not in item["labels"]:
                raise ValueError("Unexpected response endpoints")
    bundle = reviewed.diary.bundle
    op = bundle.BASE / "ops/op_pid.py"
    pins = {op: bundle.materialize()[op], table: sha, book: record["dictionary_sha256"],
            crosswalk: "70019bee4d711b897ee02a02ae27ef434f6db2c46de702e6e47db37f66f903a1"}
    return dict(inputs=[*sources, *pins, inventory, terminal, Path(predecessor.__file__), Path(reviewed.__file__),
                        Path(reviewed.diary.__file__), Path(reviewed.scales.__file__), Path(bundle.__file__),
                        Path(reviewed.week8_adm2.__file__), bundle.gear.AUTHORITY.parent / "LAT1_0076_BINDING.md"],
                expected=pins, operations=["execute"], peak=4, cap=30000,
                source="openESM 0076, within-form ratings on original study days")


def fixture():
    proof = reviewed.fixture()
    assert len(PAIRS) == 5 and ("productive", "pa") not in PAIRS and ("want_other_people", "stressed") not in PAIRS
    scores = reviewed.scales.scale(pd.Series([1, None, 5]), (1, 5))
    assert (6 - scores).dropna().tolist() == [5., 1.]
    return dict(proof, cross_form_pairs_excluded=True, registered_0076_pairs=5)


def run(unit, directory, mode):
    if unit != UNIT or mode != "execute":
        raise ValueError((unit, mode))
    _, _, _, table, _, _ = predecessor.binding("STR1-0076")
    fields = sorted({field for pair in PAIRS for field in pair})
    frame = pd.read_csv(table, sep="\t", usecols=["id", "day", *fields], dtype={"id": "string"})
    frame = frame.loc[frame.id.notna() & frame.id.str.strip().ne("")].copy()
    frame["ordinal"] = reviewed.valid_days(frame.day)
    if frame.ordinal.isna().any() or frame.id.nunique() != 519:
        raise ValueError("Original calendar or population changed")
    for name in fields:
        value = reviewed.scales.scale(frame[name], (1, 5))
        frame[name] = 6 - value if name in ("self_esteem", "productive") else value
    span = frame.groupby("id").ordinal.agg(["min", "max"])
    median = float((span["max"] - span["min"] + 1).median())
    window = 2 if 8 <= median <= 10 else 7
    op = reviewed.diary.bundle.operator("pid")
    panels, support = {}, {}
    for need, feeling in PAIRS:
        daily, observed = reviewed.diary.pair_days(frame, need, feeling)
        key = need + "-" + feeling
        support[key] = dict(same_occasion_rows=observed, complete_days=int(daily[[need, feeling]].notna().all(axis=1).sum()))
        people = pd.factorize(daily.id, sort=True)[0]
        for target in ("same", "next"):
            label = key + "-" + target
            path = directory / (label + ".json")
            if not path.exists():
                fit = op.run(people, daily.ordinal.to_numpy(int), daily[need].to_numpy(float),
                             daily[feeling].to_numpy(float), target=target, window=window,
                             skip=int(target=="same"), m=.003, B=2000, n_shuffle=200, seed=41)
                atomic(path, fit)
            panels[label] = read(path)
            atomic(directory / "PANELS_DONE.json", dict(panels_complete=len(panels), total=2*len(PAIRS)))
    atomic(directory / "execute_SUMMARY.json", dict(unit=unit, source_people=519, registered_pairs=len(PAIRS),
           median_calendar_span=median, window_days=window, panels=panels, support=support,
           inventory_sha256=filehash(reviewed.diary.INVENTORY / "execute_INVENTORY.json")))


def check(unit, directory):
    path = directory / "execute_SUMMARY.json"
    result = read(path)
    expected = {n + "-" + f + "-" + t for n, f in PAIRS for t in ("same", "next")}
    if result["unit"] != unit or set(result["panels"]) != expected or result["registered_pairs"] != 5:
        raise ValueError("Incomplete within-form comparison grid")
    for key, panel in result["panels"].items():
        if panel != read(directory / (key + ".json")) or panel["counts"]["B"] != 2000:
            raise ValueError("Unverified diary panel")
    return {path.name: filehash(path)}
