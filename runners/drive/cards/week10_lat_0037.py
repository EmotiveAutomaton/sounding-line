"""LAT1. Perceived ability to quit smoking paired with feelings at that prompt."""
import csv
from pathlib import Path
import pandas as pd
from runners.stage14.common import atomic, filehash, read
from . import week10_lat_crosswalk as reviewed

UNIT = "LAT1-0037"
NEED = "could_quit"
FEELINGS = ("angry", "restless", "down", "bored", "stressed", "irritable", "calm", "happy",
            "enthusiastic", "nervous", "tired", "ashamed_smoking", "comfortable", "frustrated")
PAIRS = [(NEED, f) for f in FEELINGS]


def binding():
    root = reviewed.week8_adm2.data_root()
    slug = "openesm-0037"
    registry = root / "_registry/REGISTRY.json"
    terms = root / "_registry/REPORTING_R48_INDEX.json"
    source, = [r for r in read(registry)["sources"] if r["slug"] == slug]
    rights, = [r for r in read(terms)["sources"] if r["slug"] == slug]
    if (source["status"], source["path"], rights["r48_class"]) != ("held", "open/"+slug, "P"):
        raise ValueError("Source admission changed")
    folder = (root / source["path"]).resolve()
    receipt = (root / source["source"]).resolve()
    receipt.relative_to(folder)
    cross = root / "_handoffs/repo-requests/DC-20261207-W10-LAT1/03-dictionary-pointers/CROSSWALK.json"
    if filehash(cross) != reviewed.CROSSWALKS["0022"][1]:
        raise ValueError("Crosswalk changed")
    edition, = [r for r in read(cross)["members"] if r["member"] == "0037"]
    inventory = reviewed.diary.INVENTORY / "execute_INVENTORY.json"
    term = inventory.with_name("COMPLETE.json")
    proof = read(term)
    if not proof["verified"] or proof["results"][inventory.name] != filehash(inventory):
        raise ValueError("Unverified source inventory")
    entry = read(inventory)["0037"]
    original, = [r for r in read(receipt)["local_files"] if r["path"] == edition["table"]]
    table = (root / original["path"]).resolve()
    book = (root / edition["dictionary"]).resolve()
    for path in (table, book):
        path.relative_to(folder)
    if (edition["version_alignment"], entry["clock"], edition["table_sha256"], original["sha256"],
            edition["dictionary_sha256"]) != ("matched", "day", entry["table_sha256"], entry["table_sha256"], entry["dictionary_sha256"]):
        raise ValueError("Clock or edition mismatch")
    with table.open(encoding="utf-8-sig", newline="") as stream:
        columns = next(csv.reader(stream, delimiter="\t"))
    features = read(book)["features"]
    for key in [NEED, *FEELINGS]:
        feature, = [f for f in features if f["name"] == key]
        if (columns.count(key), feature["assessment_type"], feature["variable_type"]) != (1, "ESM", "rating_scale"):
            raise ValueError("Ambiguous or differently timed rating " + key)
        if "0 =" not in feature["labels"] or "100 =" not in feature["labels"]:
            raise ValueError("Unbound endpoints for " + key)
        if key == NEED and ("self-efficacy" not in feature["construct"] or "would be successful" not in str(feature["coding"])+str(feature["details"])):
            raise ValueError("Source does not bind perceived success at quitting")
    pins = {table: original["sha256"], book: edition["dictionary_sha256"], cross: reviewed.CROSSWALKS["0022"][1]}
    return table, entry, [receipt, registry, terms, term, inventory, *pins], pins


def design(unit):
    if unit != UNIT:
        raise ValueError(unit)
    table, _, inputs, pins = binding()
    bundle = reviewed.diary.bundle
    op = bundle.BASE/"ops/op_pid.py"
    pins[op] = bundle.materialize()[op]
    return dict(inputs=[*inputs, op, bundle.gear.AUTHORITY.parent/"LAT1_0037_BINDING.md", Path(reviewed.__file__),
                        Path(reviewed.week8_adm2.__file__), Path(reviewed.diary.__file__), Path(bundle.__file__),
                        Path(reviewed.scales.__file__)], expected=pins, operations=["execute"], peak=4, cap=30000,
                source="openESM 0037, current smoking-cessation self-efficacy and feelings")


def rating(series):
    values = pd.to_numeric(series, errors="raise").astype(float)
    if not values.dropna().between(0, 100).all():
        raise ValueError("Rating outside the documented endpoints")
    return values


def fixture():
    proof = reviewed.diary.fixture()
    value = 100 - rating(pd.Series([0, None, 75, 100]))
    assert value.dropna().tolist() == [100., 25., 0.] and pd.isna(value.iloc[1])
    assert reviewed.valid_days(pd.Series([1, None, 2.5, 4])).dropna().tolist() == [1,4]
    try:
        rating(pd.Series([-1]))
    except ValueError:
        pass
    else:
        raise AssertionError("Negative rating admitted")
    return dict(proof, scale_direction_verified=True, zero_is_a_rating=True)


def run(unit, directory, mode):
    if unit != UNIT or mode != "execute":
        raise ValueError((unit, mode))
    table, entry, _, _ = binding()
    frame = pd.read_csv(table, sep="\t", usecols=["id", "day", NEED, *FEELINGS], dtype={"id":"string"})
    frame = frame.loc[frame.id.notna() & frame.id.str.strip().ne("")].copy()
    frame["ordinal"] = reviewed.valid_days(frame.day)
    if frame.id.nunique() != entry["people"] or frame.ordinal.isna().sum() != entry["unorderable_records"]:
        raise ValueError("Calendar exclusions differ from the registered inventory")
    frame = frame.dropna(subset=["ordinal"]).copy()
    if frame.id.nunique() != entry["ordered_people"]:
        raise ValueError("Ordered roster changed")
    frame[NEED] = 100 - rating(frame[NEED])
    for key in FEELINGS:
        frame[key] = rating(frame[key])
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
