"""Verify the SET8 day-count receipts and file their class P aggregates."""
import csv
import sys
from pathlib import Path
from statistics import median

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from runners.drive.cards.week9_set8 import binding
from runners.stage14.common import filehash, read
from tools import r48_reports, week9_queue as queue
from tools.week9_first_block_reports import PUBLIC, cell
from tools.week9_set10_reports import save_csv, save_json

REFERENCE = "SET1-plain-slopes-ext-hundred"
METRICS = {"level": "level", "dial": "dial", "slope_0": "event slope"}


def reference_rows(days):
    folder = queue.gear.ROOT / REFERENCE
    name = "pf_slopes_ext.txt"
    assert filehash(folder / name) == read(folder / "COMPLETE.json")["results"][name]
    with (folder / name).open(newline="") as stream:
        return [row for row in csv.DictReader(stream, delimiter="\t")
                if row["source"] == "DIARY" and row["K"] == "1" and row["spread"] == "MID"
                and row["variant"] == "carry" and int(row["count"]) == days]


def file_grid(unit, block, data, end, cost, folder, specs):
    """Project medians and their underlying whole-person intervals, with a row for every cell."""
    grid = data["readings"]
    member, feeling = grid["member"], grid["feeling"]
    rows = []
    coverage = {}
    draws_supported = 0
    for predictor, counts in sorted(grid["pairs"].items()):
        for count, result in sorted(counts.items(), key=lambda entry: int(entry[0])):
            sample, readings = result["counts"], result["readings"]
            assert int(count) == sample["k"]
            label = f"{predictor} / {count} days"
            eligible = sample["people_with_k"]
            coverage[label] = dict(sample, floor_share=readings["full_diary_floor"],
                                   plain_description_only=readings["plain_description_only"],
                                   undefined_correction_draws=readings.get("undefined_correction_draws", []))
            rows.append(cell(label+" / eligible people", eligible, sample["total_people_with_pair"], "people",
                             observations=sample["valid_days"], reading="support"))
            draws = readings["draws"]
            assert len(draws) == (20 if eligible >= 3 and not readings.get("void_reason") else 0)
            if readings.get("void_reason"):
                coverage[label]["void_reason"] = readings["void_reason"]
            for metric, title in METRICS.items():
                supported = [(i,v[metric]) for i,v in enumerate(draws,1)
                             if v.get(metric) and v[metric]["repeat_sb"] is not None]
                if not supported:
                    continue
                center = median(v["repeat_sb"] for _,v in supported)
                assert center == readings[metric]["median_repeat_sb"]
                draws_supported += len(supported)
                rows.append(cell(label+" / "+title+" / median corrected repeat",center,len(supported),"day subsamples"))
                for i,v in supported:
                    for field, lower, upper, scale in (("r","r_lo","r_hi","raw"),("repeat_sb","sb_lo","sb_hi","corrected")):
                        bounds = (v[lower],v[upper]) if None not in (v[lower],v[upper]) else None
                        rows.append(cell(f"{label} / {title} / subsample {i} / {scale} repeat",
                                         v[field],v["n"],"people",bounds))
    for k in sorted({int(k) for counts in grid["pairs"].values() for k in counts}):
        for ref in reference_rows(k):
            rows.append(cell(f"SET1 / {k} days / middle spread / "+ref["setting"],ref["repeat_sb"],
                             ref["N_REP"],"simulation replicates",reading="control"))
    path = PUBLIC/(unit+".json")
    save_json(path, dict(unit=unit,block=block,card="SET8",terminal_at=end["at"],
              terminal_sha256=filehash(folder/"COMPLETE.json"),review_sha256=end["review_sha256"],
              cost_sha256=filehash(folder/"COST.json"),charged_cpu_seconds=cost["charged_cpu_seconds"],
              reservation_sha256=cost["reservation_sha256"],result_sha256=end["results"],
              member=member,feeling=feeling,coverage=coverage,control=data["control"]))
    question = f"How does the repeatability of {feeling} and its event slopes vary with observed days in diary {member}?"
    specs["W9-"+unit] = dict(week=9,status="released aggregates",record=path.relative_to(ROOT).as_posix(),
            question=question,short=f"Diary {member}: how does {feeling} repeat across day counts?",source=grid.get("source_credit", f"openESM diary {member}, admitted ATL4 field bindings."),
            prediction="Real-person repeats were predicted below the constructed middle-spread curve at every count.",
            method="Each person contributed the requested number of complete paired days sampled without replacement, twenty times. People were ranked across original odd and even days. The table gives medians across supported samples and each sample's raw and corrected rank correlation with a whole-person bootstrap interval. Each fit uses one predictor.",
            sample=f"{len(grid['pairs'])} bound predictors across {len(coverage)} predictor/count cells. Each support row gives the eligible and complete-pair rosters.",
            verdict="descriptive" if draws_supported else "unsupported",
            basis="The original summaries reproduced independently. The one-need SET1 carry curve is shown where the exact count exists. The human predictor uses the current day.",
            limit="Days dropped at random are not days never asked. A person who answers for 60 days differs from one who stops at 14. High floor shares restrict plain fits to description. No joint interval was registered for the medians.",
            withheld="Unestimable comparisons retain their support counts. Individual values remain at source.",
            headline=next((r["quantity"] for r in rows if r["quantity"].endswith("median corrected repeat")),rows[0]["quantity"]),
            **{"class":"P"})
    save_csv(r48_reports.OUT/("W9-"+unit+".csv"),r48_reports.FIELDS,rows)


def file_block(block):
    specs = read(r48_reports.SPECS)
    plan = read(queue.STATE / f"block-{block}/plan.json")
    for item in plan["units"]:
        if item["card"] != "SET8":
            continue
        unit = item["unit"]
        folder = queue.gear.ROOT / unit
        if (folder/"FAILED.json").exists():
            assert unit == "SET8-0064-interested-days-30" and not (folder/"COMPLETE.json").exists()
            failed = read(folder/"FAILED.json")
            assert (failed["card"], failed["unit"], failed["reason"]) == ("SET8", unit, "execute exit 1")
            trace = (folder/"execute.stderr.log").read_text("utf8")
            assert "in _sb" in trace and trace.strip().endswith("ZeroDivisionError: float division by zero")
            assert filehash(ROOT/item["review"]) == filehash(folder/"LOCAL_REVIEW.json") == item["review_sha256"]
            cost = read(folder/"COST.json")
            assert cost["reservation_sha256"] == filehash(folder/"RESERVATION.json")
            assert cost["charged_cpu_seconds"] == read(folder/"EXECUTE_JOB_USAGE.json")["cpu_seconds"]
            path = PUBLIC/(unit+".json")
            save_json(path, dict(unit=unit, block=block, card="SET8", terminal="FAILED", terminal_at=failed["at"],
                                 terminal_sha256=filehash(folder/"FAILED.json"), review_sha256=item["review_sha256"],
                                 cost_sha256=filehash(folder/"COST.json"), stderr_sha256=filehash(folder/"execute.stderr.log"),
                                 charged_cpu_seconds=cost["charged_cpu_seconds"], reason="undefined Spearman-Brown correction"))
            specs["W9-"+unit] = dict(week=9, status="failed execution", record=path.relative_to(ROOT).as_posix(),
                question="How consistently does interested feeling track loneliness at 30 complete diary days?",
                short="Diary 0064, interested feeling at 30 days", source="openESM member 0064",
                method="Twenty day subsamples with original day parity and independent verification were planned.",
                sample="The original job stopped before producing a verified sample summary.",
                prediction="The analyst expected repeat below the constructed middle-spread curve.",
                verdict="unavailable", basis="The correction divided by zero for perfectly opposed ranks.",
                limit="A failed calculation supplies no scientific comparison.",
                withheld="No verified estimate was produced.", no_headline="Original run failed", **{"class":"P"})
            save_csv(r48_reports.OUT/("W9-"+unit+".csv"), r48_reports.FIELDS, [])
            continue
        end = read(folder / "COMPLETE.json")
        assert end["verified"] and (end["unit"], end["card"]) == (unit, "SET8")
        assert end["review_sha256"] == item["review_sha256"] == filehash(ROOT/item["review"]) == filehash(folder/"LOCAL_REVIEW.json")
        result = filehash(folder/"execute_SUMMARY.json")
        assert result == filehash(folder/"verify_SUMMARY.json")
        assert end["results"] == {"execute_SUMMARY.json": result, "verify_SUMMARY.json": result}
        cost = read(folder/"COST.json")
        assert cost["reservation_sha256"] == filehash(folder/"RESERVATION.json")
        assert read(folder/"RESERVATION.json")["card"] == "SET8"
        usage = [read(folder/(stage+"_JOB_USAGE.json"))["cpu_seconds"] for stage in ("EXECUTE","VERIFY")]
        assert sum(usage) == cost["charged_cpu_seconds"]
        data = read(folder/"execute_SUMMARY.json")
        if unit.startswith(("SET8-grid-", "SET8-long-")):
            file_grid(unit, block, data, end, cost, folder, specs)
            continue
        counts, readings = data["counts"], data["readings"]
        k = counts["k"]
        member, registered_count, fields = binding(unit)
        assert registered_count == k
        draws = readings["draws"]
        rows = []
        for field, label in METRICS.items():
            samples = [(i, draw[field]) for i, draw in enumerate(draws, 1)
                       if draw.get(field) and draw[field]["repeat_sb"] is not None]
            if samples:
                center = median(v["repeat_sb"] for _, v in samples)
                assert readings[field] == dict(median_repeat_sb=center, supported_draws=len(samples))
                rows.append(cell(label+" / median corrected repeat", center, len(samples), "day subsamples"))
            for i, v in samples:
                for key, lower, upper, title in (("repeat_sb","sb_lo","sb_hi","corrected"), ("r","r_lo","r_hi","raw")):
                    interval = (v[lower],v[upper]) if None not in (v[lower],v[upper]) else None
                    rows.append(cell(f"{label} / subsample {i} / {title} repeat", v[key], v["n"], "people", interval))
        rows.append(cell("People with the required paired days", counts["people_with_k"], counts["total_people_with_pair"], "people", reading="support"))
        ref = reference_rows(k)
        for value in ref:
            rows.append(cell("Constructed one-need diary / carry / "+value["setting"]+" / corrected repeat",
                             value["repeat_sb"], value["N_REP"], "simulation replicates", reading="control"))
        singular = readings.get("undefined_correction_draws", [])
        if singular:
            rows.append(cell("Draws with an undefined correction", len(singular), len(draws), "day subsamples", reading="support"))
        record = dict(unit=unit, block=block, card="SET8", terminal_at=end["at"], terminal_sha256=filehash(folder/"COMPLETE.json"),
                      result_sha256=result, review_sha256=end["review_sha256"], cost_sha256=filehash(folder/"COST.json"),
                      reservation_sha256=cost["reservation_sha256"], charged_cpu_seconds=cost["charged_cpu_seconds"],
                      counts=counts, control=data["control"], full_diary_floor=readings["full_diary_floor"],
                      plain_description_only=readings["plain_description_only"], matched_reference=bool(ref))
        path = PUBLIC/(unit+".json")
        save_json(path,record)
        pair = {"0039":"depressed feeling and loneliness", "0072":("parent sadness" if fields[0]=="parent_sad" else fields[0].replace("_", " "))+" and parenting disagreements", "0064":fields[0]+" feeling and loneliness"}[member]
        sample = f"{counts['people_with_k']} of {counts['total_people_with_pair']} people supplied at least {k} complete paired days. The source supplied {counts['complete_prompts']} complete prompts across {counts['valid_days']} person-days."
        spec = dict(week=9, status="released aggregates", record=path.relative_to(ROOT).as_posix(),
                    question=f"How well do the level and slope for {pair} repeat with {k} observed days per person?",
                    short=f"Diary {member}, {k} days: how well do the level and slope repeat?",
                    method="Sample distinct paired days without replacement within each person 20 times and retain original day parity. Rank people across odd and even halves and apply the Spearman-Brown correction. The table gives the median across supported samples and each sample's whole-person bootstrap interval. In a single-predictor fit the dial and event slope coincide.",
                    sample=sample, source=f"openESM diary {member}, registered daily fields for {pair}.",
                    prediction="The analyst expected repeat below the constructed middle-spread curve at every count.",
                    verdict="descriptive" if draws else "insufficient days",
                    basis=(f"The operator returned no estimates for {len(singular)} subsamples with an undefined correction. Medians use only supported draws. " if singular else "")+
                          ("The parent diary crosses the one-fifth floor threshold. " if readings["plain_description_only"] else "")+
                          ("The table includes the equal-count, one-need SET1 middle-spread simulation with a carry predictor. The human predictor uses the current day." if ref else "SET1 has no one-need reference at this exact count."),
                    limit="Selecting observed days also selects people who continued answering. Random day removal cannot reproduce unasked or missed days.",
                    withheld="No joint confidence interval for the median was registered. Only aggregate statistics are returned.",
                    headline=rows[0]["quantity"])
        specs["W9-"+unit] = dict(spec, **{"class":"P"})
        save_csv(r48_reports.OUT/("W9-"+unit+".csv"), r48_reports.FIELDS, rows)
    save_json(r48_reports.SPECS, specs)
    r48_reports.build()
    r48_reports.build(check=True)


if __name__ == "__main__":
    file_block(int(sys.argv[1]))
