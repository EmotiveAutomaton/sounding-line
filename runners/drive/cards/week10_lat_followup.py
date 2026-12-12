"""LAT1 on the three editions resolved by the archive's original-source follow-up.

DESIGN CHECK. A rating of family climate or help given can resemble an
individual need rating. Check source referents before fitting the registered
contrast. Release equivalence for a time series does not extend to static data.
"""
import csv
from pathlib import Path

import pandas as pd

from runners.stage14.common import atomic, filehash, read
from . import week10_lat_crosswalk as reviewed, week10_lat_0037 as fisher
from .week10_lat_census import review_census

FOLLOWUP = "8bc673ef85612d80e0318dfcfc20d34048f5d7130abda1a9d7bda562f6011de3"
FEELINGS = ("energetic", "enthusiastic", "content", "irritable", "restless", "worried", "guilty",
            "afraid", "anhedonia", "angry", "hopeless", "down", "positive", "fatigue")
MARKERS = {"0033": ("accepted", "threatened", *FEELINGS),
           "0049": ("helping_binary", "helping_effort", "social_binary", "stressed", "valence_mood"),
           "0055": ("family_cohesion", "family_support_daily", "family_togetherness_daily",
                    "family_backup_daily", "sad", "sad_daily")}
REASON = {"0049": "The questionnaire records help given, its effort, social contact and mood. It has no independent rating of the respondent's own need satisfaction.",
          "0055": "The evening items describe the family as a group. The momentary cohesion item's assessed person and scale direction could not be verified. Neither form documents support personally received."}


def binding(unit):
    member = unit.removeprefix("LAT1-")
    if unit != "LAT1-" + member or member not in MARKERS:
        raise ValueError(unit)
    root = reviewed.week8_adm2.data_root()
    cross = root / "_handoffs/repo-requests/DC-20261207-W10-LAT1/04-provider-follow-up/CROSSWALK.json"
    if filehash(cross) != FOLLOWUP:
        raise ValueError("Original-source follow-up changed")
    edition = read(cross)["members"][member]
    slug = "openesm-" + member
    registry = root / "_registry/REGISTRY.json"
    terms = root / "_registry/REPORTING_R48_INDEX.json"
    held, = [v for v in read(registry)["sources"] if v["slug"] == slug]
    rights, = [v for v in read(terms)["sources"] if v["slug"] == slug]
    if (held["status"], held["path"], rights["r48_class"]) != ("held", "open/" + slug, "P"):
        raise ValueError("Source terms changed")
    folder = (root / held["path"]).resolve()
    receipt = (root / held["source"]).resolve()
    table = (root / edition["table"]["path"]).resolve()
    book = (root / edition["catalogue"]["path"]).resolve()
    for path in (receipt, table, book):
        path.relative_to(folder)
    inventory = reviewed.diary.INVENTORY / "execute_INVENTORY.json"
    terminal = inventory.with_name("COMPLETE.json")
    check = read(terminal)
    if not check["verified"] or filehash(inventory) != check["results"][inventory.name]:
        raise ValueError("Unverified inventory")
    entry = read(inventory)[member]
    original, = [v for v in read(receipt)["local_files"] if v["path"] == edition["table"]["path"]]
    if (entry["clock"], entry["table_sha256"], original["sha256"], entry["dictionary_sha256"]) != (
            "day", edition["table"]["sha256"], edition["table"]["sha256"], edition["catalogue"]["sha256"]):
        raise ValueError("Calendar or edition mismatch")
    features = read(book)["features"]
    forms = [v for v in features if v.get("assessment_type") in ("Daily", "Morning", "Evening", "Event", "ESM")]
    with table.open(encoding="utf-8-sig", newline="") as stream:
        header = next(csv.reader(stream, delimiter="\t"))
    if any(header.count(k) != 1 for k in ["id", "day", *MARKERS[member]]):
        raise ValueError("Ambiguous or absent field")
    pins = {cross: FOLLOWUP, table: entry["table_sha256"], book: entry["dictionary_sha256"]}
    if member == "0033":
        if (edition["scale"]["minimum"], edition["scale"]["maximum"], edition["timing"]["occasion_columns"]) != (0, 100, ["id","start"]):
            raise ValueError("Original scale or occasion changed")
        for key in MARKERS[member]:
            field, = [f for f in forms if f["name"] == key]
            if (field["variable_type"], field["assessment_type"]) != ("rating_scale", "ESM"):
                raise ValueError("Score timing changed")
            if key in FEELINGS and not all(x in field["labels"] for x in ("0 =", "100 =")):
                raise ValueError("Unbound affect scale")
    else:
        review_census(entry["fields"], {v["name"] for v in forms}, MARKERS[member])
    if member == "0049":
        instrument = edition["instrument"]
        codebook = table.parent / instrument["name"]
        pins[codebook] = instrument["sha256"]
    summary = dict(unit=unit, source_people=entry["people"], ordered_people=entry["ordered_people"],
                   unorderable_records=entry["unorderable_records"], dictionary_fields=len(features),
                   repeated_form_fields=len(forms), edition=edition["edition"], provider_record=edition["record"],
                   inventory_sha256=filehash(inventory))
    return member, table, summary, [registry, terms, receipt, terminal, inventory, *pins], pins


def design(unit):
    member, _, _, inputs, pins = binding(unit)
    bundle = reviewed.diary.bundle
    if member == "0033":
        op = bundle.BASE / "ops/op_pid.py"
        pins[op] = bundle.materialize()[op]
        inputs.append(op)
    from . import week10_lat_census
    inputs.extend([bundle.gear.AUTHORITY.parent / "LAT1_PROVIDER_FOLLOWUP_BINDING.md", Path(week10_lat_census.__file__),
                   Path(reviewed.__file__), Path(fisher.__file__), Path(reviewed.diary.__file__),
                   Path(reviewed.scales.__file__), Path(reviewed.week8_adm2.__file__), Path(bundle.__file__)])
    return dict(inputs=inputs, expected=pins, operations=["execute"], peak=4 if member=="0033" else 1,
                cap=30000 if member=="0033" else 300, source="openESM "+member+", original source follow-up")


def fixture():
    proof = fisher.fixture()
    review_census([{"registered_roles":[]}], {"helping_binary"}, ["helping_binary"])
    return dict(proof, qualified_on_documented_referent=True)


def run(unit, directory, mode):
    if mode != "execute":
        raise ValueError(mode)
    member, table, summary, _, _ = binding(unit)
    if member in REASON:
        summary.update(registered_pairs=0, status="no verified pair", reason=REASON[member])
        atomic(directory/"execute_SUMMARY.json", summary)
        return
    frame = pd.read_csv(table, sep="\t", usecols=["id","start","day","accepted",*FEELINGS], dtype={"id":"string","start":"string"},
                        keep_default_na=False, na_values=["NA",""])
    frame = frame[frame.id.notna() & frame.id.str.strip().ne("")].copy()
    frame["ordinal"] = reviewed.valid_days(frame.day)
    if frame.id.nunique()!=summary["source_people"] or frame.ordinal.isna().sum()!=summary["unorderable_records"]:
        raise ValueError("Calendar or source roster changed")
    frame = frame.dropna(subset=["ordinal"]).copy()
    if frame.id.nunique()!=summary["ordered_people"] or frame.start.isna().any() or frame.duplicated(["id","start"]).any():
        raise ValueError("Original occasion key failed")
    frame["accepted"] = 100 - fisher.rating(frame["accepted"])
    for feeling in FEELINGS:
        frame[feeling] = fisher.rating(frame[feeling])
    span = frame.groupby("id").ordinal.agg(["min","max"])
    median = float((span["max"]-span["min"]+1).median())
    window = 2 if 8 <= median <= 10 else 7
    summary.update(registered_pairs=len(FEELINGS), window_days=window, median_calendar_span=median, panels={}, support={})
    op = reviewed.diary.bundle.operator("pid")
    for feeling in FEELINGS:
        pair = "accepted-"+feeling
        days, count = reviewed.diary.pair_days(frame,"accepted",feeling)
        summary["support"][pair] = dict(same_occasion_rows=count, complete_days=int(days[["accepted",feeling]].notna().all(axis=1).sum()))
        ids = pd.factorize(days.id,sort=True)[0]
        for target in ("same","next"):
            key = pair+"-"+target
            path = directory/(key+".json")
            if not path.exists():
                fit = op.run(ids,days.ordinal.to_numpy(int),days.accepted.to_numpy(float),days[feeling].to_numpy(float),
                             target=target,window=window,skip=int(target=="same"),m=.003,B=2000,n_shuffle=200,seed=41)
                atomic(path,fit)
            summary["panels"][key] = read(path)
            atomic(directory/"PANELS_DONE.json",dict(panels_complete=len(summary["panels"]),total=2*len(FEELINGS)))
    atomic(directory/"execute_SUMMARY.json",summary)


def check(unit,directory):
    path = directory/"execute_SUMMARY.json"
    summary = read(path)
    if summary["unit"]!=unit:
        raise ValueError("Wrong unit")
    if unit == "LAT1-0033":
        expected = {"accepted-"+f+"-"+t for f in FEELINGS for t in ("same","next")}
        if set(summary["panels"])!=expected or summary["registered_pairs"]!=len(FEELINGS):
            raise ValueError("Incomplete panel grid")
        for key, panel in summary["panels"].items():
            if panel!=read(directory/(key+".json")) or panel["counts"]["B"]!=2000:
                raise ValueError("Unverified panel")
    elif summary["reason"]!=REASON[unit[-4:]] or summary["registered_pairs"]!=0:
        raise ValueError("Unexpected source disposition")
    return {path.name:filehash(path)}
