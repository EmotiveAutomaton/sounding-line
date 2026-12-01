"""Publish checked Round 39 calibration and extended simulation tables."""
import csv
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from runners.stage14.common import filehash, read
from tools import r48_reports, week9_queue as queue
from tools.week9_first_block_reports import PUBLIC, cell
from tools.week9_set10_reports import save_csv, save_json

WORLDS = {"SET1-slopes-ext-reference": "slopes_ext", "SET1-plain-slopes-ext-hundred": "slopes_ext",
          "SET1-plain-slopes-hundred": "slopes", "SHP5-shape-reference": "shape"}
LIMIT = "The made people react by the model's own lines. Real people may not, and a setting recovered here can still fail there."


def project(block):
    specs = read(r48_reports.SPECS)
    plan = read(queue.STATE/f"block-{block}/plan.json")
    for item in plan["units"]:
        unit = item["unit"]
        if unit not in WORLDS:
            continue
        folder = queue.gear.ROOT/unit
        world = WORLDS[unit]
        name = "pf_"+world+".txt"
        term = read(folder/"COMPLETE.json")
        costs = read(folder/"COST.json")
        assert term["unit"] == unit and term["verified"] and term["card"] == item["card"]
        assert term["review_sha256"] == item["review_sha256"] == filehash(ROOT/item["review"]) == filehash(folder/"LOCAL_REVIEW.json")
        assert costs["reservation_sha256"] == filehash(folder/"RESERVATION.json")
        assert costs["charged_cpu_seconds"] == sum(read(f)["cpu_seconds"] for f in folder.glob("*_JOB_USAGE.json"))
        assert term["results"] == {k:filehash(folder/k) for k in term["results"]}
        assert read(folder/"REPLAY.json")["files"][name] == term["results"][name]
        reference = unit.endswith("-reference")
        if reference:
            comparator = (folder/(world+".log")).read_text("utf8").splitlines()[-1]
            assert comparator == "identical" or comparator.startswith("within one run:")
            if comparator == "identical":
                assert (folder/name).read_text("utf8").splitlines() == (queue.STATE/"bundle"/name).read_text("utf8").splitlines()
        with (folder/name).open(encoding="utf8", newline="") as stream:
            data = list(csv.DictReader(stream, delimiter="\t"))
        labels = {"source","K","count","spread","variant","setting","world","version","claim"}
        rows = []
        missing = 0
        counts = sorted({int(r["N_REP"]) for r in data})
        days = sorted({int(r["count"]) for r in data if r.get("source")=="DIARY"})
        if not reference:
            assert counts == [100] and {21,45,90}.issubset(days)
        for number, row in enumerate(data, 1):
            label = " / ".join([str(number), *(str(v) for k,v in row.items() if k in labels)])
            for key, raw in row.items():
                if key in labels or key == "N_REP":
                    continue
                value = float(raw)
                if math.isfinite(value):
                    rows.append(cell(label+" / "+key, value, row["N_REP"], "simulation replicates", reading="control"))
                else:
                    missing += 1
        assert rows
        path=PUBLIC/(unit+".json")
        record=dict(unit=unit,card=item["card"],terminal="COMPLETE",block=block,terminal_at=term["at"],
                    terminal_sha256=filehash(folder/"COMPLETE.json"),review_sha256=term["review_sha256"],
                    result_sha256=term["results"],cost_sha256=filehash(folder/"COST.json"),reservation_sha256=costs["reservation_sha256"],
                    charged_cpu_seconds=costs["charged_cpu_seconds"],settings=len(data),replicate_counts=counts,
                    diary_days=days,undefined=missing)
        if reference:
            record["native_comparator"] = comparator
        save_json(path,record)
        question = ("Does the registered shape reference reproduce in constructed panels?" if world=="shape" else
                    "Does the extended plain-slope simulation reproduce its reference?" if reference else
                    "How consistently do personal slopes recover across the larger simulated samples?")
        basis = (f"The comparator reported {comparator}. All {len(data):,} reference rows were checked." if reference else
                 f"The full grid returned {len(data):,} settings at 100 replicates each. Diary lengths included {', '.join(map(str,days))} days.")
        key="W9-"+unit
        info=dict(week=9,short=question,question=question,prediction="The registered replay must pass its supplied comparator." if reference else
                  "This extension describes recovery and false detections as the simulated sample changes. It carries no separate directional verdict.",
                  source="Round 39 constructed reference program and operators from the pinned preflight bundle.",
                  sample=f"{len(data):,} configuration rows. Replicates per configuration: {', '.join(map(str,counts))}. Several estimates use the same replicates.",
                  method="The original script generated the table. "+("The supplied comparator checked row labels and numerical entries." if reference else
                  "The registered constants raised replication to 100 and included the additional diary lengths. The operator and generated populations otherwise followed the reference script."),
                  basis=basis,verdict="reproduced" if reference else "constructed description",
                  limit=LIMIT if item["card"]=="SET1" else "This calibration uses invented people. Checking the empirical panel requires its source and admission.",
                  withheld=f"All finite simulation summaries are in the table. {missing:,} undefined values have no numerical estimate. These summaries have no separate interval.",
                  record=path.relative_to(ROOT).as_posix(),headline=rows[0]["quantity"],status="constructed table")
        specs[key]={**info,"class":"P"}
        save_csv(r48_reports.OUT/(key+".csv"),r48_reports.FIELDS,rows)
    save_json(r48_reports.SPECS,specs)
    r48_reports.build()
    r48_reports.build(check=True)


if __name__=="__main__":
    project(int(sys.argv[1]))
