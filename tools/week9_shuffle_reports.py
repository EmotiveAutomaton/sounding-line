"""File completed Week 9 shuffle controls from matching native receipts."""
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from runners.stage14.common import filehash, read
from tools import r48_reports as reports, week9_queue as queue
from tools.week9_first_block_reports import PUBLIC, cell
from tools.week9_set10_reports import save_csv, save_json

LIMIT = "A shuffle shows what the operator returns when occasions carry nothing; it cannot show that a met verdict is true."
NAMES = {"beh_criticism":"criticism", "status_upstaged":"being upstaged",
         "autonomy_angry":"autonomy and anger", "relatedness_depressed":"relatedness and depressed mood",
         "na4":"hostility", "na5":"shame", "pa4":"inspiration", "bad_minus_good":"bad minus good",
         "competence":"competence", "autonomy":"autonomy", "respect":"respect"}


def project(block):
    specs = read(reports.SPECS)
    plan = read(queue.STATE/f"block-{block}/plan.json")
    for item in plan["units"]:
        if item["card"] != "NUL9":
            continue
        unit = item["unit"]
        key = "W9-"+unit
        path = queue.gear.ROOT/unit
        terminal = read(path/"COMPLETE.json")
        review = read(path/"LOCAL_REVIEW.json")
        expected = item["review_sha256"]
        assert filehash(ROOT/item["review"]) == filehash(path/"LOCAL_REVIEW.json") == expected
        assert terminal["unit"] == unit and terminal["card"] == "NUL9" and terminal["verified"]
        assert terminal["review_sha256"] == expected
        digests = {name:filehash(path/name) for name in ("execute_SUMMARY.json","verify_SUMMARY.json")}
        assert len(set(digests.values())) == 1 and digests == terminal["results"]
        cost = read(path/"COST.json")
        assert cost["reservation_sha256"] == filehash(path/"RESERVATION.json")
        assert cost["charged_cpu_seconds"] == sum(read(p)["cpu_seconds"] for p in path.glob("*_JOB_USAGE.json"))
        data = read(path/"execute_SUMMARY.json")
        readings, counts = data["readings"], data["counts"]
        assert counts["shuffles"] == 200 and data["control"]["unshuffled"].keys() == readings["met_share"].keys()
        parent, = review["requires"]
        prior = specs["W9-"+parent]
        rows, observations = [], []
        for k,share in readings["met_share"].items():
            tally = readings["verdict_counts"][k]
            met = tally.get("met",0)
            assert sum(tally.values()) == 200 and share == met/200 and readings["flagged"][k] == (share > .10)
            label = NAMES[k]
            observations.append(f"{label} met in {met} of 200")
            rows.append(cell(label+" / met share",share,200,"shuffles"))
            for status in ("met","missed","undecided","void"):
                rows.append(cell(label+" / "+status+" count",tally.get(status,0),200,"shuffles"))
        unitname = "occasions"
        roster = counts.get("people",counts.get("complete_varied_people"))
        occasions = counts.get("occasions",counts.get("complete_varied_days"))
        if "FAD1" in unit:
            roster,occasions = counts["ordered_people"],counts["ordered_occasions"]
            method = ("The two feeling ratings moved together within each person among prompts with the same missingness pattern. "
                      "Each shuffle repeated the all-gap and short-gap comparisons against both original events.")
        elif "FAD2" in unit:
            roster, occasions, unitname = counts["daily_people"], counts["days"], "person-days"
            method = ("The sadness ratings moved across complete days of each person. Need ratings stayed on their original days. "
                      "Each shuffle repeated the two-rate comparison and its support checks. Either direction clear of zero met the non-directional criterion.")
        elif "NKY2" in unit:
            method = "Each participant supplied one episode. The whole need profile moved across people with matching observed fields. The two mood comparisons retained their study adjustment."
            unitname = "episodes"
        elif "NKY3" in unit:
            method = "The ten feelings moved together across complete days of each person. Each shuffle repeated the same reliability correction and 2,000 whole-person draws."
            roster,occasions = counts["complete_varied_people"],counts["complete_varied_days"]
        elif "ADP2" in unit:
            method = "Next-play opening ratings moved among the same player's consecutive play pairs. Earlier-play predictors stayed fixed. Each shuffle repeated the within-player fit and its 2,000 whole-player draws."
            roster,occasions,unitname = counts["paired_players"],counts["pairs"],"consecutive play pairs"
        else:
            raise ValueError("Unregistered shuffle source "+unit)
        verdict = "flagged" if any(readings["flagged"].values()) else "below the shuffle flag"
        basis = ". ".join(s[:1].upper()+s[1:] for s in observations)+"."
        record = PUBLIC/(unit+".json")
        save_json(record,dict(unit=unit,card="NUL9",block=block,terminal="COMPLETE",terminal_at=terminal["at"],
                              terminal_sha256=filehash(path/"COMPLETE.json"),review_sha256=expected,
                              cost_sha256=filehash(path/"COST.json"),result_sha256=digests,
                              reservation_sha256=cost["reservation_sha256"],charged_cpu_seconds=cost["charged_cpu_seconds"],
                              aggregate_summary=data))
        specs[key] = dict(week=9,short="How often did the shuffled data meet each registered prediction?",
                          question="How often did the shuffled data meet each registered prediction?",
                          prediction="Flag any comparison that meets its registered criterion in more than 10% of shuffles.",
                          source=prior["source"],sample=f"{roster:,} people and {occasions:,} {unitname}.",
                          method="The intact data first reproduced the original comparisons. "+method,
                          verdict=verdict,basis=basis,limit=LIMIT,status="released aggregates",
                          withheld="The reported quantities are aggregate counts and shares.",
                          record=record.relative_to(ROOT).as_posix(),headline=rows[0]["quantity"])
        specs[key]["class"] = "P"
        save_csv(reports.OUT/(key+".csv"),reports.FIELDS,rows)
    save_json(reports.SPECS,specs)
    reports.build()
    reports.build(check=True)


if __name__ == "__main__":
    project(int(sys.argv[1]))
