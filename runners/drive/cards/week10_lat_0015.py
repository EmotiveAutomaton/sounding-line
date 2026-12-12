"""LAT1 on daily learning-goal attainment and the two published affect means."""
import csv
from pathlib import Path

import pandas as pd
from runners.stage14.common import atomic, filehash, read
from . import week10_lat_crosswalk as reviewed

UNIT = "LAT1-0015"
NEED = "learning_goal_achievement"
FEELINGS = ("pa", "na")
PAIRS = [(NEED, f) for f in FEELINGS]


def binding():
    root = reviewed.week8_adm2.data_root()
    registry = root / "_registry/REGISTRY.json"
    terms = root / "_registry/REPORTING_R48_INDEX.json"
    slug = "openesm-0015"
    src, = [r for r in read(registry)["sources"] if r["slug"] == slug]
    rights, = [r for r in read(terms)["sources"] if r["slug"] == slug]
    if (src["status"], src["path"], rights["r48_class"]) != ("held", "open/"+slug, "P"):
        raise ValueError("Source or rights differ")
    folder = (root / src["path"]).resolve()
    receipt = (root / src["source"]).resolve()
    receipt.relative_to(folder)
    cross = root / "_handoffs/repo-requests/DC-20261207-W10-LAT1/03-dictionary-pointers/CROSSWALK.json"
    if filehash(cross) != reviewed.CROSSWALKS["0022"][1]:
        raise ValueError("Archive crosswalk changed")
    member, = [r for r in read(cross)["members"] if r["member"] == "0015"]
    original, = [r for r in read(receipt)["local_files"] if r["path"] == member["table"]]
    table = (root / original["path"]).resolve()
    book = (root / member["dictionary"]).resolve()
    for path in (table, book):
        path.relative_to(folder)
    inventory = reviewed.diary.INVENTORY / "execute_INVENTORY.json"
    terminal = inventory.with_name("COMPLETE.json")
    entry = read(inventory)["0015"]
    proof = read(terminal)
    if not proof["verified"] or proof["results"][inventory.name] != filehash(inventory):
        raise ValueError("Original inventory failed authentication")
    if (member["version_alignment"], entry["clock"], entry["ordered_people"], entry["unorderable_records"],
        member["dictionary_sha256"], member["table_sha256"], original["sha256"]) != (
            "matched", "day", 72, 0, entry["dictionary_sha256"], entry["table_sha256"], entry["table_sha256"]):
        raise ValueError("Edition or original day support differs")
    features = read(book)["features"]
    with table.open(encoding="utf-8-sig", newline="") as stream:
        header = next(csv.reader(stream, delimiter="\t"))
    for key in (NEED, *FEELINGS):
        item, = [i for i in features if i["name"] == key]
        if (header.count(key), item["assessment_type"]) != (1, "Daily"):
            raise ValueError("Different measurement occasion")
        if key == NEED:
            if "0 = not at all" not in item["labels"] or "4 = completely" not in item["labels"]:
                raise ValueError("Goal-attainment endpoints changed")
        elif item["transformation"] != "mean-scored" or "7 = extremely" not in item["labels"] or "1 = not at all" not in item["labels"]:
            raise ValueError("Original affect mean changed")
    pins = {table: original["sha256"], book: member["dictionary_sha256"], cross: reviewed.CROSSWALKS["0022"][1]}
    return table, entry, [registry, terms, receipt, inventory, terminal, *pins], pins


def design(unit):
    if unit != UNIT:
        raise ValueError(unit)
    _, _, inputs, pins = binding()
    bundle = reviewed.diary.bundle
    op = bundle.BASE / "ops/op_pid.py"
    pins[op] = bundle.materialize()[op]
    return dict(inputs=[*inputs, op, bundle.gear.AUTHORITY.parent/"LAT1_0015_BINDING.md", Path(reviewed.__file__),
                        Path(reviewed.week8_adm2.__file__), Path(reviewed.diary.__file__),
                        Path(reviewed.scales.__file__), Path(bundle.__file__)], expected=pins,
                operations=["execute"], peak=4, cap=30000, source="openESM 0015, daily learning-goal attainment and affect means")


def affect(values):
    value = pd.to_numeric(values, errors="raise").astype(float)
    if not value.dropna().between(1, 7).all():
        raise ValueError("Affect mean outside provider scale")
    return value


def fixture():
    proof = reviewed.diary.fixture()
    assert (4 - reviewed.scales.scale(pd.Series([0, None, 4]), (0, 4))).dropna().tolist() == [4., 0.]
    assert affect(pd.Series([1, 7/3, 7, None])).dropna().tolist() == [1., 7/3, 7.]
    return dict(proof, original_zero_preserved=True, fractional_published_affect_means_preserved=True)


def run(unit, directory, mode):
    if (unit, mode) != (UNIT, "execute"):
        raise ValueError((unit, mode))
    table, entry, _, _ = binding()
    frame = pd.read_csv(table, sep="\t", usecols=["id", "day", NEED, *FEELINGS], dtype={"id":"string"})
    frame = frame.loc[frame.id.notna() & frame.id.str.strip().ne("")].copy()
    frame["ordinal"] = reviewed.valid_days(frame.day)
    if frame.ordinal.isna().any() or frame.id.nunique() != entry["ordered_people"]:
        raise ValueError("Original clock changed")
    frame[NEED] = 4 - reviewed.scales.scale(frame[NEED], (0, 4))
    for key in FEELINGS:
        frame[key] = affect(frame[key])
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
    atomic(directory / "execute_SUMMARY.json", dict(unit=unit, source_people=entry["people"], ordered_people=entry["ordered_people"], unorderable_records=entry["unorderable_records"], registered_pairs=len(PAIRS),
           median_calendar_span=median, window_days=window, panels=panels, support=support,
           inventory_sha256=filehash(reviewed.diary.INVENTORY / "execute_INVENTORY.json")))


def check(unit, directory):
    path = directory / "execute_SUMMARY.json"
    result = read(path)
    expected = {n + "-" + f + "-" + t for n, f in PAIRS for t in ("same", "next")}
    if result["unit"] != unit or set(result["panels"]) != expected or result["registered_pairs"] != len(PAIRS):
        raise ValueError("Incomplete within-form comparison grid")
    for key, panel in result["panels"].items():
        if panel != read(directory / (key + ".json")) or panel["counts"]["B"] != 2000:
            raise ValueError("Unverified diary panel")
    return {path.name: filehash(path)}
