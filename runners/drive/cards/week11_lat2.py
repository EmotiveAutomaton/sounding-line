"""Week 11 LAT2 census of documented questionnaire routes. No participant tables are inputs."""
from pathlib import Path
import csv
import re
from collections import Counter

from runners.stage14.common import atomic, filehash, read
from . import week11_gear as gear
from . import week8_adm2

UNIT = "LAT2-census"
ROOT = Path(__file__).resolve().parents[3]
INTAKE = ROOT / ".agent-state/drive-20261209/week11/source-entries"
CROSSWALK = INTAKE / "LAT2-field-and-edition-crosswalk-block32.json"
TRAITS = INTAKE / "LAT2-known-trait-forms-block31.json"
CROSSWALK_HASH = "94924abcdb3745e2c0008483295a4a1b2d21615df35a931d652fe146cd6fb5fe"
TRAIT_HASH = "fb0a11844879a0e4a17268c55fdcd8748322197fddea52448824e4859a0bc84e"
REGISTER = ROOT / "results/phase_2_4_stage_15/WEEK8/ADM3_FIELDS.csv"
ARCHIVE = "_handoffs/repo-requests/DC-20261209-R42/03-lat2-diary-receipts"
COLUMNS = ("setting", "appraisal", "trait")
# Same-form examples establish that the source can carry a call. The downstream
# unit must bind its full registered item list and check actual data support.
SETTINGS = {
    "0014": ("loc_where", ("down", "frightened", "cheerful"), 7),
    "0062": ("location", ("angry", "sad", "afraid"), 8),
    "0076": ("interaction_type", ("pa", "energy"), 5),
}
CARRIED = {
    "0057": {"setting": "ANG1-0057 and ANG1-feelings", "appraisal": "RGE1-table-0057", "trait": "TRC1-levels and TRC1-needs-row"},
}
SETTING_HOLDS = {
    "0022": "Company choices are named. Their stored codes and applicable work-prompt routing still need review.",
    "0061": "Five interaction choices are documented. The registered prompt lacks a separate feeling outcome.",
    "0063": "Eleven company labels are documented. The held edition leaves the value map, multiple selections and skips unbound.",
    "0070": "Company codes include both family and family subtypes. The stored representation and form routing need reconciliation before the setting fit.",
    "0066": "Several activities can be checked for the day. A single setting at the feeling occasion is unbound.",
    "0072": "The daily activity checklist can name several activities. A single setting at the feeling occasion is unbound.",
}
APPRAISAL_HOLDS = {
    "0042": "Dominance and warmth of one's behavior are recorded. Ratings of one's standing and connection remain unbound.",
    "0043": "Dominance and warmth of one's behavior are recorded. Ratings of one's standing and connection remain unbound.",
    "0044": "Dominance and warmth of one's behavior are recorded. Ratings of one's standing and connection remain unbound.",
    "0056": "The earlier partial table lacks the separate connection item.",
    "0061": "Standing and connection share the form. Two separate feelings are unbound.",
    "0062": "The previous RGE1 daily call is filed. Its daily appraisals cannot be joined to the momentary location form as if simultaneous.",
    "0063": "The provider maps appreciation and feeling part of the company to relatedness. An independent standing rating remains unbound.",
    "0072": "RGE1 already filed the daily comparison. A new independent same-occasion pairing remains unbound.",
}


def directory(member):
    return week8_adm2.data_root() / "open" / ("openesm-" + member)


def downstream(unit):
    if unit in {"LAT2-pooled-setting", "LAT2-pooled-closing", "LAT2-pooled-trait"}:
        from . import week11_lat2_pooled
        return week11_lat2_pooled
    if unit in {"LAT2-cells-0010", "LAT2-cells-0056"}:
        from . import week11_lat2_cells
        return week11_lat2_cells
    if unit in {"LAT2-split-0014", "LAT2-split-0056", "LAT2-split-0062", "LAT2-split-0076"}:
        from . import week11_lat2_split
        return week11_lat2_split
    raise ValueError(unit)


def design(unit):
    if unit != UNIT:
        adapter = downstream(unit)
        info = adapter.design(unit)
        info["inputs"] = [*info["inputs"], Path(adapter.__file__), Path(gear.AUTHORITY).parent / "LAT2_EMPIRICAL.md"]
        return info
    cross = read(CROSSWALK)
    traits = read(TRAITS)
    nas = week8_adm2.data_root()
    pins = {CROSSWALK: CROSSWALK_HASH, TRAITS: TRAIT_HASH, REGISTER: cross["register_sha256"]}
    for member, source in cross["openesm"].items():
        pins[directory(member) / "DOCUMENTED_METADATA.json"] = source["dictionary_sha256"]
    for name, digest in traits["baseline_pins"].items():
        pins[ROOT / name] = digest
    delivery = nas / ARCHIVE
    pins[delivery / "DELIVERY.json"] = cross["archive_delivery_sha256"]
    for name, digest in read(delivery / "DELIVERY.json")["files"].items():
        pins[delivery / name] = digest
    for ref, digest in cross["document_pins"].items():
        prefix, name = ref.split("/", 1)
        base = {"Sounding Line repository": ROOT, "DATA_ROOT": nas}[prefix]
        pins[base / name] = digest
    registration = Path(gear.AUTHORITY).parent / "LAT2_CENSUS.md"
    prior_anger = ROOT / "docs/exchange/r48/W11-ANG1-0056.md"
    return dict(inputs=[*pins, registration, prior_anger, Path(week8_adm2.__file__)], expected=pins, peak=0.4, cap=600,
                operations=["execute", "verify"], source="Week 11 field register, provider dictionaries and earlier edition receipts")


def require_fields(source, names, occasion="ESM"):
    fields = source["features"]
    result = []
    for name in names:
        matched = [field for field in fields if field["name"] == name and field["assessment_type"] == occasion]
        if len(matched) != 1:
            raise ValueError(f"Expected one {occasion} field for {name}")
        result.append(matched[0])
    return result


def verify_setting(source, setting, feelings, expected_codes):
    field, *marks = require_fields(source, (setting, *feelings))
    labels = str(field.get("labels") or "")
    # Some labels continue on the same line, e.g. 0062 codes 4 and 5.
    numbers = re.findall(r"(?:^|\s)(\d+)\s*[.=]\s*\D", labels)
    if len(set(numbers)) != expected_codes or int(field["answer_categories"]) != expected_codes or expected_codes < 3:
        raise ValueError(f"Unbound categories for {setting}")
    if not marks:
        raise ValueError("A setting needs a same-form feeling")
    return dict(field=setting, occasion="ESM", code_count=expected_codes, example_feelings=list(feelings))


def entry(state, reason, **kwargs):
    return dict(state=state, reason=reason, **kwargs)


def member_row(member, metadata, traits):
    baseline = str(metadata.get("cross_sectional_available", "")).lower()
    result = dict(source=member, edition=metadata["dataset_version"], catalogue_people=int(metadata["n_participants"]))
    result["setting"] = entry("unbound", SETTING_HOLDS.get(member, "The reviewed fields do not bind three distinct setting codes beside a feeling."))
    result["appraisal"] = entry("unbound", APPRAISAL_HOLDS.get(member, "A separate standing and connection pair beside two feelings is unbound in the reviewed fields."))
    result["trait"] = entry("unbound", "No qualifying baseline score, scoring key and person join are bound in this register.", catalogue_baseline=baseline)
    if member in SETTINGS:
        binding = verify_setting(metadata, *SETTINGS[member])
        limit = {"0014": "Catalogue roster of 20. Report descriptively. Location is a single coded place. Additional company and activity selections require their own routing review.",
                 "0062": "Use prompt-level place and feelings. Keep evening appraisals on their own form.",
                 "0076": "The setting is the mode of the most recent interaction. The feeling rating describes the prompt. Preserve that timing distinction."}
        result["setting"] = entry("bound", limit[member], **binding)
    if member in traits:
        binding = traits[member]
        require_fields(metadata, binding["fields"])
        result["trait"] = entry("bound", binding["condition"], fields=binding["fields"], form=binding["form"], join=binding["person_key"])
    if member == "0056":
        require_fields(metadata, ("type_interaction", "int_angry", "int_sad"))
        result["setting"] = entry("bound", "Carry the anger fit from ANG1-0056. Apply the same interaction routing to the remaining registered feelings.",
                                  field="type_interaction", occasion="rated interaction", prior="ANG1-0056", exclude_previously_fitted=["int_angry"])
    for branch, previous in CARRIED.get(member, {}).items():
        result[branch] = entry("prior", "Primary coverage is in " + previous)
    return result


def external_rows(cross, archive):
    names = ["0046", "Rauers", "Trampe", "Teaching", "Neubauer"]
    # Bind by the source receipt digest, not by list position or fuzzy name matching.
    keys = {"48132508b28570fea06adebe78b8012e8404c3788acc66d551757ecbccfb73da":"0046",
            "0ae92a6ee64ba57fd636393e4aeaec1c4e2b50c5edb02e294983b9c1d42a2ea2":"Rauers",
            "9e21c89bc7ce7c65102e946d5eb81cc49ff77fe9962d247cbe6600990d275564":"Trampe",
            "639df8ea6a5f992af0f1cb728d4df9f115beb28fd7b9a59ddac52b063b0e0e59":"Teaching",
            "030a0fc517f4b4a51f6957f431dd5f042aa331e26f3494ba2232727e600874c2":"Neubauer"}
    if set(keys.values()) != set(names) or {x["receipt"] for x in cross["previous_open_editions"]} != set(keys):
        raise ValueError("Outside-register editions changed")
    result = []
    def add(name, edition, status, reason):
        result.append(dict(source=name, edition=edition, catalogue_people=None,
                           **{k:entry(status, reason) for k in COLUMNS}))
    for x in cross["previous_open_editions"]:
        add(x["name"], x["edition"], "unbound", cross["scope_checks"][keys[x["receipt"]]])
    for x in cross["sealed_editions"]:
        add(x["name"], x["edition"], "sealed", cross["scope_checks"]["MIDUS"])
    for year in (2010, 2012, 2013, 2021):
        add(f"ATUS {year}", str(year), "unbound", "One recalled day per respondent. Day halves, paired standing and connection ratings, and a previously scored trait are unbound.")
    source = archive["reviewed_without_admission"]
    add("BWR2A", source["edition"], "not admitted", source["disposition"])
    return result


def census():
    review = read(CROSSWALK)
    traits = read(TRAITS)["adapters"]
    with REGISTER.open(encoding="utf-8-sig", newline="") as stream:
        fields = list(csv.DictReader(stream))
    counts = Counter(r["diary"] for r in fields)
    if counts != Counter({k:v["registered_count"] for k,v in review["openesm"].items()}):
        raise ValueError("Register differs from the reviewed cohort")
    rows = [member_row(key, read(directory(key) / "DOCUMENTED_METADATA.json"), traits) for key in sorted(counts)]
    rows.extend(external_rows(review, read(week8_adm2.data_root() / ARCHIVE / "EVIDENCE.json")))
    work = []
    for row in rows:
        for branch, prefix in zip(COLUMNS, ("split", "closes", "cells")):
            if row[branch]["state"] == "bound":
                work.append(dict(unit=f"LAT2-{prefix}-{row['source']}", catalogue_people=row["catalogue_people"]))
    work.sort(key=lambda x:(-x["catalogue_people"], x["unit"]))
    return dict(unit=UNIT, decision="Reviewed source routes", registered_fields=len(fields),
                registered_diaries=len(counts), dispositions=rows, source_order=work,
                limit="Counts for ordering are catalogue counts. Each empirical unit must measure its own eligible people, day halves and occasion support.")


def fixture():
    source={"features":[{"name":"kind","assessment_type":"ESM","labels":"0 = home\n2 = work\n9 = elsewhere","answer_categories":"3"},
                        {"name":"sad","assessment_type":"ESM"},{"name":"daily","assessment_type":"Daily"}]}
    assert verify_setting(source,"kind",["sad"],3)["code_count"] == 3
    for fields, n in [(["daily"],3),(["sad"],4),([],3)]:
        try:
            verify_setting(source,"kind",fields,n)
        except ValueError:
            continue
        raise ValueError("Invalid constructed setting route passed")
    return dict(known_route=True, wrong_form_rejected=True, incorrect_code_count_rejected=True, empty_outcomes_rejected=True,
                trait=downstream("LAT2-cells-0010").fixture(), setting=downstream("LAT2-split-0076").fixture(),
                pooled=downstream("LAT2-pooled-setting").fixture())


def run(unit, directory_path, mode):
    if unit != UNIT:
        return downstream(unit).run(unit, directory_path, mode)
    if unit != UNIT or mode not in ("execute","verify"):
        raise ValueError((unit, mode))
    result = census()
    if mode == "verify":
        if result != read(directory_path / "execute_SUMMARY.json"):
            raise ValueError("Census differs on independent process replay")
        result = dict(unit=unit, matches=True, sources=len(result["dispositions"]))
    atomic(directory_path / f"{mode}_SUMMARY.json", result)


def check(unit, directory_path):
    if unit != UNIT:
        return downstream(unit).check(unit, directory_path)
    first = directory_path / "execute_SUMMARY.json"
    second = directory_path / "verify_SUMMARY.json"
    result = read(first)
    verified = read(second)
    if unit != UNIT or not verified["matches"] or len(result["dispositions"]) != verified["sources"]:
        raise ValueError("Incomplete census or replay")
    return {p.name:filehash(p) for p in (first, second)}
