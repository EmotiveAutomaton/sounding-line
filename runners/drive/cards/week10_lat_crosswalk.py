"""Week 10 LAT1. Bind the December 7 archive crosswalk to the original diary edition."""
import csv
from pathlib import Path

import pandas as pd

from runners.stage14.common import atomic, filehash, read
from . import week8_adm2, week10_lat1 as diary, week10_lat_0060 as scales

CROSSWALKS = {
    "0022": ("03-dictionary-pointers", "60b62465cb88de3390ee1223e8f73f29689a4c92d7f923156f046abd92b8dbce"),
    "0061": ("01-0061", "82d005f9d7176d9e103b0e3f50f2489a3daf724a9cd519b8388ef5f6eb262145"),
}
AUTONOMY = ("change_task", "decide_task", "schedule_task")
FEELINGS = ("well", "discontent", "state", "tense", "calm", "placid", "awake", "energyless", "rested")
CONNECTION = {"relationship_level", "cared_for", "respected", "supported", "connected"}
PAIRS = [(need, feeling) for need in AUTONOMY for feeling in FEELINGS]


def source(unit):
    member = unit.removeprefix("LAT1-")
    if unit != "LAT1-" + member or member not in CROSSWALKS:
        raise ValueError("Unknown LAT1 member")
    root = week8_adm2.data_root()
    group, digest = CROSSWALKS[member]
    crosswalk = root / "_handoffs/repo-requests/DC-20261207-W10-LAT1" / group / "CROSSWALK.json"
    if filehash(crosswalk) != digest:
        raise ValueError("Archive crosswalk changed")
    evidence = read(crosswalk)
    slug = "openesm-" + member
    registry = root / "_registry/REGISTRY.json"
    terms = root / "_registry/REPORTING_R48_INDEX.json"
    registered, = [row for row in read(registry)["sources"] if row["slug"] == slug]
    rights, = [row for row in read(terms)["sources"] if row["slug"] == slug]
    if (registered["status"], registered["path"], rights["r48_class"]) != ("held", "open/" + slug, "P"):
        raise ValueError("Source or reporting class changed")
    folder = (root / registered["path"]).resolve()
    original = (root / registered["source"]).resolve()
    original.relative_to(folder)
    if member == "0022":
        edition, = [row for row in evidence["members"] if row["member"] == member]
        if edition["version_alignment"] != "matched":
            raise ValueError("Unmatched provider edition")
    else:
        edition = evidence["edition"]
        proposed = evidence["proposed_fields"]
        if (evidence["member"], proposed["people_near_count"], proposed["willingness_to_help"],
                proposed["felt_connection"], proposed["independent_momentary_affect"]) != ("0061", None, None, "connected", None):
            raise ValueError("0061 source disposition changed")
    table = (root / edition["table"]).resolve()
    book = (root / edition["dictionary"]).resolve()
    for path in (table, book):
        path.relative_to(folder)
    delivered, = [row for row in read(original)["local_files"] if row["path"] == edition["table"]]
    inventory = diary.INVENTORY / "execute_INVENTORY.json"
    terminal = diary.INVENTORY / "COMPLETE.json"
    proof = read(terminal)
    entry = read(inventory)[member]
    if not proof["verified"] or proof["results"][inventory.name] != filehash(inventory):
        raise ValueError("Inventory authentication failed")
    if (entry["clock"], entry["dictionary_sha256"], entry["table_sha256"], delivered["sha256"]) != (
            "day", edition["dictionary_sha256"], edition["table_sha256"], edition["table_sha256"]):
        raise ValueError("Inventory and release disagree")
    features = read(book)["features"]
    ratings = {row["name"]: row for row in features if row["assessment_type"] == "ESM" and row["variable_type"] == "rating_scale"}
    selected = list(CONNECTION) if member == "0061" else [*AUTONOMY, *FEELINGS]
    with table.open(encoding="utf-8-sig", newline="") as stream:
        header = next(csv.reader(stream, delimiter="\t"))
    if any(header.count(key) != 1 for key in ["id", "day", *selected]):
        raise ValueError("Missing or ambiguous diary column")
    if member == "0061" and set(ratings) != CONNECTION:
        raise ValueError("0061 momentary rating census changed")
    if member == "0022":
        for key in selected:
            row = ratings[key]
            if str(row["answer_categories"]) != "7" or not all(s in row["labels"] for s in ("1 = ", "7 = ")):
                raise ValueError("Unbound response scale for " + key)
            if key in AUTONOMY and ("work autonomy" not in row["construct"] or "7 = Very much" not in row["labels"]):
                raise ValueError("Autonomy direction changed")
    pins = {table: edition["table_sha256"], book: edition["dictionary_sha256"], crosswalk: digest}
    return member, table, entry, [registry, terms, original, inventory, terminal, *pins], pins


def design(unit):
    member, _, _, inputs, pins = source(unit)
    op = diary.bundle.BASE / "ops/op_pid.py"
    pins[op] = diary.bundle.materialize()[op]
    note = diary.bundle.gear.AUTHORITY.parent / "LAT1_0022_0061_BINDING.md"
    return dict(inputs=[*inputs, op, note, Path(diary.__file__), Path(scales.__file__),
                        Path(diary.bundle.__file__), Path(week8_adm2.__file__)],
                expected=pins, operations=["execute"], peak=3.5, cap=30000 if member == "0022" else 300,
                source="openESM " + member + ", provider diary crosswalk of December 7")


def valid_days(values):
    day = pd.to_numeric(values, errors="coerce")
    return day.where(day.between(0, 9999) & day.mod(1).eq(0))


def shortfall(values):
    return 8 - scales.scale(values, (1, 7))


def fixture():
    proof = scales.fixture()
    days = valid_days(pd.Series(["1", None, "2.5", "invalid", "4"]))
    assert days.dropna().tolist() == [1, 4]
    value = shortfall(pd.Series([1, None, 7]))
    assert value.dropna().tolist() == [7, 1] and pd.isna(value.iloc[1])
    assert len(set(PAIRS)) == 27
    return dict(proof, original_calendar_days_only=True, lower_autonomy_is_shortfall=True,
                constructed_pairs=27, separate_connection_affect_required=True)


def run(unit, directory, mode):
    if mode != "execute":
        raise ValueError(mode)
    member, table, entry, _, _ = source(unit)
    summary = dict(unit=unit, inventory_sha256=filehash(diary.INVENTORY / "execute_INVENTORY.json"),
                   source_people=entry["people"], ordered_people=entry["ordered_people"],
                   unorderable_records=entry["unorderable_records"], panels={}, support={}, registered_pairs=0)
    if member == "0061":
        summary.update(status="no eligible pair", reason="The original prompt has no separate momentary affect rating.",
                       momentary_ratings=len(CONNECTION))
        atomic(directory / "execute_SUMMARY.json", summary)
        return
    frame = pd.read_csv(table, sep="\t", usecols=["id", "day", *AUTONOMY, *FEELINGS], dtype={"id": "string"})
    frame = frame.loc[frame.id.notna() & frame.id.str.strip().ne("")].copy()
    frame["ordinal"] = valid_days(frame.day)
    if frame.id.nunique() != entry["people"] or frame.ordinal.isna().sum() != entry["unorderable_records"]:
        raise ValueError("Source population or undated record count differs from inventory")
    frame = frame.dropna(subset=["ordinal"]).copy()
    if frame.id.nunique() != entry["ordered_people"]:
        raise ValueError("Ordered population changed")
    for name in AUTONOMY:
        frame[name] = shortfall(frame[name])
    for name in FEELINGS:
        frame[name] = scales.scale(frame[name], (1, 7))
    span = frame.groupby("id", sort=True).ordinal.agg(["min", "max"])
    median = float((span["max"] - span["min"] + 1).median())
    window = 2 if 8 <= median <= 10 else 7
    summary.update(window_days=window, median_calendar_span=median, registered_pairs=len(PAIRS))
    op = diary.bundle.operator("pid")
    for need, feeling in PAIRS:
        daily, observed = diary.pair_days(frame, need, feeling)
        pair = need + "-" + feeling
        summary["support"][pair] = dict(same_occasion_rows=observed,
                                        complete_days=int(daily[[need, feeling]].notna().all(axis=1).sum()))
        people = pd.factorize(daily.id, sort=True)[0]
        for target in ("same", "next"):
            key = pair + "-" + target
            path = directory / (key + ".json")
            if not path.exists():
                fit = op.run(people, daily.ordinal.to_numpy(int), daily[need].to_numpy(float),
                             daily[feeling].to_numpy(float), target=target, window=window,
                             skip=int(target == "same"), m=.003, B=2000, n_shuffle=200, seed=41)
                atomic(path, fit)
            summary["panels"][key] = read(path)
            atomic(directory / "PANELS_DONE.json", dict(panels_complete=len(summary["panels"]), total=2 * len(PAIRS)))
    atomic(directory / "execute_SUMMARY.json", summary)


def check(unit, directory):
    path = directory / "execute_SUMMARY.json"
    result = read(path)
    keys = set() if unit == "LAT1-0061" else {n + "-" + f + "-" + t for n, f in PAIRS for t in ("same", "next")}
    if result["unit"] != unit or set(result["panels"]) != keys or result["registered_pairs"] * 2 != len(keys):
        raise ValueError("Incomplete diary grid")
    if not keys and (result["status"], result["momentary_ratings"]) != ("no eligible pair", 5):
        raise ValueError("Incomplete source disposition")
    for key, panel in result["panels"].items():
        if panel != read(directory / (key + ".json")) or panel["counts"]["B"] != 2000:
            raise ValueError("Unverified diary panel " + key)
    return {path.name: filehash(path)}
