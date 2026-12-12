"""LAT1 source checks on original openESM editions.

DESIGN CHECK. Situational exposure, motor function and social behaviour can
look like a rated need by name alone. Bind each source’s complete original
dictionary, inspect the documented referent, and honour pre-existing family
bindings. An unexpected registered need or edition invalidates this check.
"""
import csv
from pathlib import Path

from runners.stage14.common import atomic, filehash, read
from . import week8_adm2, week10_lat1 as diary

SPEC = diary.bundle.gear.AUTHORITY.parent / "LAT1_SOURCE_DOMAIN_REVIEW.json"
EVENT_IDS = {"0003", "0042", "0043", "0073"}
CROSSWALKS = {
    "02-event-diaries": "70019bee4d711b897ee02a02ae27ef434f6db2c46de702e6e47db37f66f903a1",
    "03-dictionary-pointers": "60b62465cb88de3390ee1223e8f73f29689a4c92d7f923156f046abd92b8dbce",
}


def review_census(fields, documented, reviewed_markers):
    if any(any(role[0] == "need" for role in field["registered_roles"]) for field in fields):
        raise ValueError("An existing registered need requires a source-specific fit review")
    if not set(reviewed_markers).issubset(documented):
        raise ValueError("Source-specific review markers changed")


def binding(unit):
    member = unit.removeprefix("LAT1-")
    if unit != "LAT1-" + member:
        raise ValueError(unit)
    markers, explanation = read(SPEC)[member]
    root = week8_adm2.data_root()
    group = "02-event-diaries" if member in EVENT_IDS else "03-dictionary-pointers"
    cross = root / "_handoffs/repo-requests/DC-20261207-W10-LAT1" / group / "CROSSWALK.json"
    if filehash(cross) != CROSSWALKS[group]:
        raise ValueError("Archive crosswalk changed")
    edition, = [x for x in read(cross)["members"] if x["member"] == member]
    if group == "03-dictionary-pointers" and edition["version_alignment"] != "matched":
        raise ValueError("The original diary edition does not match its dictionary")
    registry = root / "_registry/REGISTRY.json"
    terms = root / "_registry/REPORTING_R48_INDEX.json"
    slug = "openesm-" + member
    held, = [x for x in read(registry)["sources"] if x["slug"] == slug]
    rights, = [x for x in read(terms)["sources"] if x["slug"] == slug]
    if (held["status"], held["path"], rights["r48_class"]) != ("held", "open/"+slug, "P"):
        raise ValueError("Source terms changed")
    folder = (root / held["path"]).resolve()
    receipt = (root / held["source"]).resolve()
    book = (root / edition["dictionary"]).resolve()
    table = (root / edition["table"]).resolve()
    for path in (receipt, book, table):
        path.relative_to(folder)
    original, = [x for x in read(receipt)["local_files"] if x["path"] == edition["table"]]
    inventory = diary.INVENTORY / "execute_INVENTORY.json"
    terminal = inventory.with_name("COMPLETE.json")
    proof = read(terminal)
    if not proof["verified"] or proof["results"][inventory.name] != filehash(inventory):
        raise ValueError("Unverified original inventory")
    entry = read(inventory)[member]
    if (entry["clock"], original["sha256"], entry["table_sha256"], entry["dictionary_sha256"]) != (
            "day", edition["table_sha256"], edition["table_sha256"], edition["dictionary_sha256"]):
        raise ValueError("Calendar or edition differs from the verified inventory")
    features = read(book)["features"]
    with table.open(encoding="utf-8-sig", newline="") as f:
        columns = next(csv.reader(f, delimiter="\t"))
    if any(columns.count(k) != 1 for k in ["id", "day", *markers]):
        raise ValueError("Original table header does not match the reviewed edition")
    forms = [x for x in features if x.get("assessment_type") in ("ESM", "Daily", "Morning", "Evening", "Event")]
    review_census(entry["fields"], {x["name"] for x in forms}, markers)
    record = edition["record"]
    summary = dict(unit=unit, registered_pairs=0, status="no eligible pair", reason=explanation,
                   source_people=entry["people"], ordered_people=entry["ordered_people"],
                   unorderable_records=entry["unorderable_records"], dictionary_fields=len(features),
                   repeated_form_fields=len(forms), reviewed_fields=markers,
                   provider_record=record if record.startswith("https://") else "https://doi.org/"+record,
                   edition=edition.get("release") or edition["record_version"], dictionary_sha256=entry["dictionary_sha256"],
                   inventory_sha256=filehash(inventory))
    inputs = [registry, terms, receipt, inventory, terminal, SPEC, Path(week8_adm2.__file__), Path(diary.__file__)]
    pins = {book: edition["dictionary_sha256"], table: edition["table_sha256"], cross: CROSSWALKS[group]}
    return summary, [*inputs, *pins], pins


def design(unit):
    _, inputs, pins = binding(unit)
    return dict(inputs=inputs, expected=pins, operations=["execute"], peak=1, cap=300,
                source="openESM "+unit[-4:]+", complete original diary dictionary and ADM3 inventory")


def fixture():
    review_census([{"registered_roles":[["feeling","anger"]]}], {"mood", "contact"}, ["mood", "contact"])
    for fields, markers in [([{"registered_roles":[["need","belonging"]]}], ["mood"]),
                            ([{"registered_roles":[]}], ["missing"])]:
        try:
            review_census(fields, {"mood", "contact"}, markers)
        except ValueError:
            continue
        raise AssertionError("Changed source census passed")
    return dict(existing_need_rejected=True, absent_marker_rejected=True, source_only_path=True)


def run(unit, directory, mode):
    if mode != "execute":
        raise ValueError(mode)
    result, _, _ = binding(unit)
    atomic(directory/"execute_SUMMARY.json", result)


def check(unit, directory):
    path = directory/"execute_SUMMARY.json"
    expected, _, _ = binding(unit)
    if read(path) != expected:
        raise ValueError("Source census differs")
    return {path.name:filehash(path)}
