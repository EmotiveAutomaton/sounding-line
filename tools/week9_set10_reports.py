"""File the eight SET10 replays and the two superseded clock failures."""
import csv
import io
import json
import sys
from collections import defaultdict
from pathlib import Path
from statistics import median

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from runners.stage14.common import filehash, read
from tools import r48_reports as reports
from tools import week9_queue as queue
from tools.week8_filing import write
from tools.week9_first_block_reports import cell, PUBLIC

MEMBERS = {"0039", "0056", "0057", "0062", "0063", "0064", "0070", "0072"}
KEY = "W9-SET10-diary-shelf"
LIMIT = "Need and feeling are rated at the same prompt, and a change is noisier than a level. A term can matter and still not show at a week of days."
QUESTION = "Does a change in a need rating improve prediction of a feeling?"
PREDICTION = "For bad feelings, a change adds information beyond the level, and the change of that change adds nothing. This is a descriptive comparison."
METHOD = ("Three models used the need level, then added its change, then its second change. Slopes came from other people. "
          "Each person's intercept came from her training days. Odd and even days traded roles. The three models used the same eligible observations. "
          "Skill is one minus the held-out squared error divided by the within-person held-out sum of squares. "
          "Gains subtract the simpler model from the model with more terms. Intervals use 2,000 whole-person draws.")
SKILLS = ("level", "level_change", "level_change_acceleration")
GAINS = {"level|level_change": "gain from change", "level_change|level_change_acceleration": "gain from second change",
         "level|level_change_acceleration": "gain from both changes"}
MEASURES = [*SKILLS, *GAINS.values()]


def save_json(path, data):
    write(path, json.dumps(data, ensure_ascii=False, indent=2, allow_nan=False) + "\n")


def save_csv(path, fields, rows):
    buf = io.StringIO(newline="")
    writer = csv.DictWriter(buf, fields, lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    write(path, buf.getvalue())


def validate(item, block):
    unit = item["unit"]
    folder = queue.gear.ROOT / unit
    failed = block == 8 and unit[-4:] in {"0056", "0057"}
    marker = "FAILED" if failed else "COMPLETE"
    term = read(folder / (marker + ".json"))
    assert term["unit"] == unit and term["card"] == "SET10"
    assert filehash(ROOT / item["review"]) == filehash(folder / "LOCAL_REVIEW.json") == item["review_sha256"]
    catalogue = PUBLIC.parent / "WEEK8/ADM3_FIELDS.csv"
    assert read(folder / "LOCAL_REVIEW.json")["pins"][str(catalogue)] == filehash(catalogue)
    reservation = folder / "RESERVATION.json"
    cost = read(folder / "COST.json")
    assert read(reservation)["card"] == "SET10" and filehash(reservation) == cost["reservation_sha256"]
    assert cost["charged_cpu_seconds"] == sum(read(usage)["cpu_seconds"] for usage in folder.glob("*_JOB_USAGE.json"))
    record = dict(unit=unit, card="SET10", block=block, terminal=marker, terminal_at=term["at"],
                  terminal_sha256=filehash(folder / (marker + ".json")), review_sha256=item["review_sha256"],
                  reservation_sha256=filehash(reservation), cost_sha256=filehash(folder / "COST.json"),
                  charged_cpu_seconds=cost["charged_cpu_seconds"])
    if failed:
        last = (folder / "execute.stderr.log").read_text("utf8").strip().splitlines()[-1]
        assert "has no attribute 'valid_clock'" in last and term["reason"] == "execute exit 1"
        record.update(error=last, exit=1, successor="SET10-valid-clock-" + unit[-4:])
        return record, None
    hashes = {name: filehash(folder / name) for name in ("execute_SUMMARY.json", "verify_SUMMARY.json")}
    assert term["verified"] and term["review_sha256"] == item["review_sha256"]
    assert term["results"] == hashes and len(set(hashes.values())) == 1
    data = read(folder / "execute_SUMMARY.json")
    assert data["counts"]["median_occasions"] >= 7 and data["control"]["checks"]
    record.update(execute_sha256=hashes["execute_SUMMARY.json"], replay_sha256=hashes["verify_SUMMARY.json"],
                  counts=data["counts"], control=data["control"])
    return record, data


def measures(result):
    for key in SKILLS:
        v = result["skill"][key]
        yield key, v["skill"], (v["lo"], v["hi"])
    for pair, name in GAINS.items():
        v = result["diff"][pair]
        a, b = pair.split("|")
        assert abs(v["diff"] - (result["skill"][a]["skill"] - result["skill"][b]["skill"])) < 1e-10
        yield name, -v["diff"], (-v["hi"], -v["lo"])


def generate():
    fields = PUBLIC.parent / "WEEK8/ADM3_FIELDS.csv"
    with fields.open(encoding="utf8") as stream:
        families = {(r["diary"], r["provider_field_code"]): r["provider_family"] for r in csv.DictReader(stream)}
    specs = read(reports.SPECS)
    by_family = defaultdict(lambda: defaultdict(lambda: defaultdict(list)))
    detail, receipts, totals, products = [], {}, {}, {}
    for block in (8, 9):
        for item in read(queue.STATE / f"block-{block}/plan.json")["units"]:
            assert item["card"] == "SET10"
            record, data = validate(item, block)
            unit = item["unit"]
            member = unit[-4:]
            assert member in MEMBERS and unit not in receipts
            receipts[unit] = record
            rows = []
            source = f"openESM member {member}, class P, using the published field codes in the reviewed ADM3 inventory."
            info = dict(week=9, question=QUESTION, short=QUESTION, source=source, prediction=PREDICTION,
                        limit=LIMIT, method=METHOD, record=(PUBLIC / (unit + ".json")).relative_to(ROOT).as_posix())
            info["class"] = "P"
            if data is None:
                info.update(verdict="execution failed", basis=f"The first attempt exited 1 when the clock helper omitted its validity column. The reviewed retry is {record['successor']}.",
                            sample="Execution stopped before an analytical sample was returned.", status="failed attempt",
                            no_headline="No estimate returned", withheld="The attempt produced no scientific table.")
            else:
                assert member not in totals
                counts = data["counts"]
                comparisons = data["readings"]["comparisons"]
                usable = 0
                record["support_by_pair"] = {}
                for pair, result in sorted(comparisons.items()):
                    feeling, need = pair.split(" / ")
                    family = families[member, feeling]
                    assert family
                    n, obs = result.get("n_people", ""), result.get("n_obs_used", "")
                    record["support_by_pair"][pair] = {
                        k: result[k] for k in ("n_people", "n_obs_used", "n_left_out", "void", "reason")
                        if k in result
                    }
                    base = dict(family=family, diary=member, feeling=feeling, need=need, people=n, observations=obs)
                    if result["void"]:
                        reason = result.get("reason")
                        if reason is None:
                            reason = "insufficient people in both halves" if n < 6 else "no within-half variance"
                        detail.append(dict(base, status=reason))
                        rows.append(cell(f"{pair} / {reason}", "", n, "eligible people", observations=obs, reading="support"))
                        continue
                    usable += 1
                    for name, estimate, bounds in measures(result):
                        assert all(v is not None for v in (estimate, *bounds))
                        rows.append(cell(f"{pair} / {name}", estimate, n, "people", bounds, obs))
                        detail.append(dict(base, status="available", quantity=name, estimate=estimate, lower=bounds[0], upper=bounds[1]))
                        by_family[family][member][name].append(estimate)
                totals[member] = (usable, len(comparisons))
                record.update(cells=len(comparisons), estimable=usable)
                info.update(sample=f"{counts['people']:,} people and {counts['occasions']:,} source occasions. The median was {counts['median_occasions']:g} occasions per person. The ordering rule retained {counts['ordered_people']:,} people and {counts['ordered_occasions']:,} occasions before pair-specific exclusions.",
                            verdict="descriptive" if usable else "insufficient ordered ratings",
                            basis=f"{usable} of {len(comparisons)} registered pairs returned all three model skills. The table retains every pair and its available sample counts.",
                            withheld="People and their individual ratings remain at source. An unavailable estimate is blank. Field-specific missing counts appear in the linked record.",
                            status="released aggregates")
                if member in {"0056", "0057"}:
                    info["method"] += " The source loader selected interaction prompts. Occupation-specific items can therefore lack observations."
                if member == "0062":
                    info["basis"] += " The rule excluded people with ambiguous or repeated within-day order. The remaining 11 occasions supplied no fit."
                if usable:
                    info["headline"] = next(r["quantity"] for r in rows if r["estimate"] != "")
                else:
                    info["no_headline"] = "No eligible comparison"
            products[unit] = (info, rows)
    assert set(totals) == MEMBERS and len(receipts) == 10
    comparison = []
    for family, diaries in sorted(by_family.items()):
        for name in MEASURES:
            values = []
            for member, series in sorted(diaries.items()):
                m = median(series[name])
                comparison.append(cell(f"{family} / diary {member} / {name} / median", m, len(series[name]), "item pairs"))
                values.append(m)
            for label, value in [("median", median(values)), ("minimum", min(values)), ("maximum", max(values))]:
                comparison.append(cell(f"{family} / across diaries / {name} / {label}", value, len(values), "diaries"))
    detail.sort(key=lambda r: (r["family"], r["diary"], r["feeling"], r["need"], r.get("quantity", "")))
    detail_name = "SET10-by-feeling.csv"
    save_csv(PUBLIC / detail_name, ["family","diary","feeling","need","status","quantity","estimate","lower","upper","people","observations"], detail)
    usable = sum(v[0] for v in totals.values())
    total = sum(v[1] for v in totals.values())
    for unit, (spec, rows) in products.items():
        save_json(PUBLIC / (unit + ".json"), receipts[unit])
        save_csv(reports.OUT / ("W9-" + unit + ".csv"), reports.FIELDS, rows)
        specs["W9-" + unit] = spec
    full = PUBLIC / "SET10-diary-shelf.json"
    save_json(full, dict(classification="descriptive", scope="eight reviewed diaries", totals=totals,
                         detail=detail_name, detail_sha256=filehash(PUBLIC / detail_name),
                         catalogue_sha256=filehash(fields), units={u: filehash(PUBLIC / (u+".json")) for u in receipts}))
    save_csv(reports.OUT / (KEY+".csv"), reports.FIELDS, comparison)
    sadness = [median(series["gain from change"]) for series in by_family["sadness"].values()]
    specs[KEY] = dict(week=9, short=QUESTION, question=QUESTION, source="Eight openESM members with reviewed need and feeling bindings.",
        sample=f"{usable} of {total} item pairs supplied estimates in seven of eight diaries.",
        method=METHOD+" Provider feeling families group the [item estimates and their intervals](../../../results/phase_2_4_stage_15/WEEK9/SET10-by-feeling.csv). "
        "To give each diary equal weight, the summary first takes the median across its available item pairs within each feeling family. It then reports the median and range of those diary medians. Ranges are observed extremes. A family present in one diary has a one-diary range.",
        verdict="descriptive", basis=f"{total-usable} pairs supplied no estimate, including all 21 pairs in 0062. Across the {len(sadness)} diaries with sadness estimates, adding change had a median skill gain of {median(sadness):+.5f} (diary range {min(sadness):+.5f} to {max(sadness):+.5f}). The week table links each diary's report.",
        prediction=PREDICTION, limit=LIMIT, record=full.relative_to(ROOT).as_posix(), status="released aggregates",
        no_headline=f"{usable} of {total} estimable pairs in seven diaries", withheld="Individual ratings stay at source. The operator supplied no draws to pool, so there is no pooled interval.",
        **{"class":"P"})
    save_json(reports.SPECS, specs)
    reports.build()
    reports.build(check=True)
    print(f"{usable}/{total} pairs across {len(totals)} diaries; {len(comparison)} summary quantities")


if __name__ == "__main__":
    generate()
