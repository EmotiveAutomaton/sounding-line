"""Project the original atlas receipts and planted calibration into R48 tables."""
import csv
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from runners.stage14.common import filehash, read
from tools import r48_reports as reports, week9_atlas_pool as pool, week9_queue as queue
from tools.week9_first_block_reports import cell, PUBLIC
from tools.week9_set10_reports import save_csv, save_json

QUESTION = "Do people's usual feelings and their responses to needs or events repeat across days?"
LIMIT = "An atlas of many cells finds some by chance; a cell marked here is a lead for a registered row."
METHOD = ("The operator fitted each feeling against a need or event on odd and even days. "
          "The corrected rank correlations measure how consistently people rank across halves. "
          "Held-out skill compares a person's slope pulled toward the group with the common group slope. "
          "Intervals resample whole people 2,000 times. Positive slope repeat is tested by reassigning even-day slopes "
          "among people 2,000 times. The Benjamini–Yekutieli adjustment spans all eligible pairs on the shelf. "
          "When over one fifth of observed feeling ratings were at the lowest step, the plain fit is descriptive only.")
PRED = "This is an atlas without a directional verdict. Mark positive slope repeats at a shelf-wide false-discovery rate of 0.10."


def csv_rows(path, delimiter=","):
    with path.open(encoding="utf8", newline="") as stream:
        return list(csv.DictReader(stream, delimiter=delimiter))


def receipt(item, block):
    folder = queue.gear.ROOT / item["unit"]
    end = read(folder / "COMPLETE.json")
    assert end["verified"] and (end["unit"], end["card"]) == (item["unit"], "ATL4")
    assert end["review_sha256"] == item["review_sha256"] == filehash(folder/"LOCAL_REVIEW.json") == filehash(ROOT/item["review"])
    for name, digest in end["results"].items():
        assert Path(name).name == name and filehash(folder/name) == digest
    cost = read(folder/"COST.json")
    assert cost["reservation_sha256"] == filehash(folder/"RESERVATION.json")
    assert cost["charged_cpu_seconds"] == sum(read(p)["cpu_seconds"] for p in folder.glob("*_JOB_USAGE.json"))
    return dict(unit=item["unit"], card="ATL4", block=block, terminal="COMPLETE", terminal_at=end["at"],
                terminal_sha256=filehash(folder/"COMPLETE.json"), result_sha256=end["results"],
                review_sha256=end["review_sha256"], reservation_sha256=cost["reservation_sha256"],
                cost_sha256=filehash(folder/"COST.json"), charged_cpu_seconds=cost["charged_cpu_seconds"])


def diary(folder, indexed, rec):
    data = read(folder/"execute_SUMMARY.json")
    assert filehash(folder/"execute_SUMMARY.json") == filehash(folder/"verify_SUMMARY.json")
    counts = data["counts"]
    member = rec["unit"][-4:]
    pairs = data["readings"].get("cells", {})
    rows, missing = [], {}
    estimable = floor_only = marked = tested = 0
    for pair, result in pairs.items():
        if "void" in result:
            missing[pair] = result["void"]
            continue
        summary = indexed[(member, pair)]
        support = result["counts"]
        obs = support["n_obs"]
        estimable += 1
        floor_only += result["plain_description_only"]
        prefix = pair + (" / plain descriptive only" if result["plain_description_only"] else "")
        for measure in ("level", "slope", "heldout"):
            value = result.get(measure) or {}
            if measure == "heldout":
                key, lower, upper, n = "d", "d_lo", "d_hi", support["n_heldout"]
                label = "held-out gain in skill"
            else:
                key, lower, upper, n = "repeat_sb", "sb_lo", "sb_hi", value.get("n", support["n_repeat"])
                label = measure + " corrected rank repeat"
            limits = (value.get(lower), value.get(upper))
            bounds = limits if all(x is not None and math.isfinite(x) for x in limits) else None
            point = value.get(key)
            rows.append(cell(prefix + " / " + label, point if point is not None else "", n, "people", bounds, obs))
        if summary["q"]:
            assert not result["plain_description_only"]
            tested += 1
            marked += summary["fdr_mark"] == "True"
            for field, label in (("p", "permutation probability"), ("q", "adjusted probability")):
                rows.append(cell(prefix+" / "+label, summary[field], support["n_repeat"], "people", observations=obs))
    rec.update(counts=counts, control=data["control"], unavailable=missing, fitted=estimable, floor_only=floor_only,
               tested=tested, marked=marked, support_by_pair={pair:result["counts"] for pair,result in pairs.items() if "counts" in result})
    if pairs:
        sample = f"{counts['people']:,} people contributed {counts['occasions']:,} source occasions. {counts['missing_day']:,} occasions lacked a usable day."
        basis = (f"{estimable:,} of {len(pairs):,} pairs returned fit summaries. {floor_only:,} fell under the descriptive floor rule. "
                 f"{marked:,} of {tested:,} tested slope repeats passed the shelf-wide adjustment. The original record lists every unavailable pair and its reason.")
    else:
        assert data["readings"]["status"] == "no verified day"
        sample = f"{counts['catalog_fields']} registered fields were reviewed. No analytical roster was formed."
        basis = "The diary has no verified day field for forming odd and even days."
    info = dict(question=QUESTION, short=QUESTION, prediction=PRED, method=METHOD, source=f"openESM member {member}, from the reviewed ADM3 catalogue.",
                sample=sample, basis=basis, verdict="descriptive" if estimable else "unavailable", limit=LIMIT,
                withheld="The robust fit awaits settings calibration. A blank marks an unavailable quantity. Individual values remain at source.")
    return info, rows


def reference(folder, rec):
    table = csv_rows(folder/"pf_slopes.txt", "\t")
    log = (folder/"slopes.log").read_text("utf8").splitlines()[-1]
    assert log.startswith("within one run:") and len(table) == 510
    rows, undefined = [], 0
    for index, r in enumerate(table, 1):
        prefix = " / ".join([str(index), *(r[key] for key in ("source","count","spread","variant","setting"))])
        n = int(r["N_REP"])
        assert n == 30
        for name, raw in r.items():
            if name in ("source","count","spread","variant","setting","N_REP"):
                continue
            value = float(raw)
            if math.isfinite(value):
                rows.append(cell(prefix+" / "+name, value, n, "simulation replicates", reading="control"))
            else:
                undefined += 1
    rec.update(reference_rows=len(table), comparator=log, undefined=undefined)
    info = dict(question="Does the plain personal-slope operator reproduce its registered simulation table?",
                short="Does the plain slope operator reproduce its simulated table?",
                source="The unchanged Round 39 person-slopes simulator and its supplied reference.",
                sample=f"{len(table)} simulated settings with 30 replicates per setting.",
                prediction="The comparator must accept every setting at the registered numerical tolerance.",
                method="The counted job generated the full reference table and ran the supplied comparator. Each row label gives its input configuration and measured quantity.",
                verdict="within simulation tolerance", basis=log[0].upper()+log[1:]+".",
                limit="This validates the plain operator in constructed worlds. The robust settings calibration remains held.",
                withheld=f"{undefined:,} undefined simulation quantities have no numerical entry.")
    return info, rows


def generate(block=11):
    pool.fixture()
    pool.build(block)
    specs = read(reports.SPECS)
    cells = csv_rows(PUBLIC/"ATL4-shelf-cells.csv")
    indexed = {(r["member"],r["pair"]):r for r in cells}
    assert len(indexed) == len(cells)
    plan = read(queue.STATE/f"block-{block}/plan.json")
    def register(unit, rec, info, rows):
        path = PUBLIC/(unit+".json")
        save_json(path, rec)
        info.update(week=9, status="released aggregates", record=path.relative_to(ROOT).as_posix())
        info["class"] = "P"
        first = next((r for r in rows if r["estimate"] != ""), None)
        if first:
            info["headline"] = first["quantity"]
        else:
            info["no_headline"] = "No estimable comparison"
        key = "W9-"+unit
        specs[key] = info
        save_csv(reports.OUT/(key+".csv"), reports.FIELDS, rows)
    for item in plan["units"]:
        if item["card"] != "ATL4":
            continue
        rec = receipt(item, block)
        unit = item["unit"]
        folder = queue.gear.ROOT/unit
        info, rows = reference(folder, rec) if unit == pool.atlas.REPLAY else diary(folder, indexed, rec)
        register(unit, rec, info, rows)
    coverage = read(PUBLIC/"ATL4-shelf-coverage.json")
    groups = csv_rows(PUBLIC/"ATL4-shelf-groups.csv")
    marked = sum(r["fdr_mark"] == "True" for r in cells)
    tested = sum(bool(r["q"]) for r in cells)
    floors = sum(r["floor_only"] == "True" for r in cells)
    rows = [cell("Slope repeats marked after adjustment", marked, tested, "tested pairs", reading="support")]
    for group in groups:
        condition = "plain descriptive only" if group["plain_description_only"] == "True" else "plain fit"
        for key,label in (("level","level repeat"), ("slope","slope repeat"), ("heldout","held-out gain in skill")):
            value = group[key+"_median"]
            if value:
                rows.append(cell(f"{group['group']} / {group['label']} / {condition} / {label}", value, group[key+"_diaries"], "diaries"))
    detail = {name:filehash(PUBLIC/name) for name in ("ATL4-shelf-cells.csv","ATL4-shelf-groups.csv","ATL4-shelf-coverage.json")}
    rec = dict(card="ATL4", block=block, fitted=len(cells), floor_only=floors, tested=tested, marked=marked,
               components=coverage["receipts"], tables=detail, exclusions=coverage["void_reasons"])
    info = dict(question=QUESTION, short=QUESTION, source="The registered openESM catalogue and its independent diary replays.",
                sample=f"{coverage['registered_diaries']} source diaries screened. {len(coverage['receipts'])} had candidate pairs, including one without a verified day. {len(cells):,} pairs supplied fitted summaries.",
                method=METHOD+" Within each group the median of diary-specific medians gives equal weight to each contributing diary. These group summaries have no pooled interval.",
                prediction=PRED, verdict="descriptive atlas", basis=f"{marked:,} of {tested:,} tested slope repeats were marked. {floors:,} additional fitted pairs are plain descriptions under the floor rule.",
                limit=LIMIT, withheld="The source records link the pairwise estimates, uncertainty, exclusions, and adjustment family. Floor-heavy robust estimates await calibration.")
    register("ATL4-shelf",rec,info,rows)
    save_json(reports.SPECS,specs)
    reports.build()
    reports.build(check=True)


if __name__ == "__main__":
    generate()
