"""File the two source-shaped diary simulations and annotate the real comparisons."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from runners.stage14.common import read
from tools import r48_reports as reports
from tools.week10_file_block6 import record, register, row, save

PARAMETERS = {"N_REP", "P_people", "T_days", "shape", "world", "share", "lam_planted", "window"}
WORLD = {"P": "Current need only", "FORM": "More persistent current need", "REVERSE": "Feeling feeds back",
         "TOTAL": "Past total", "SLOPE": "Change only", "PID": "Total and change", "NONE": "Unrelated feeling"}


def file_member(member):
    unit = "CAL1-PID1-" + member
    target, s = record(unit)
    tables = s["tables"]
    skip = tables["pf_pid_skip"]["rows"]
    no_carry = [r for r in skip if r["world"] in ("P", "FORM", "REVERSE")]
    plants = [r for r in skip if r["world"] in ("PID", "TOTAL")]
    def counts(cells):
        return (sum(round(int(r["N_REP"]) * float(r["skip_met"])) for r in cells),
                sum(int(r["N_REP"]) for r in cells))
    false, n = counts(no_carry)
    detected, nplant = counts(plants)
    current, ncurrent = counts([r for r in no_carry if r["world"] == "P"])
    shuffled = sum(int(r["shuf_skip_met"]) for r in skip)
    tries = sum(int(r["shuf_n"]) for r in skip)
    headline = "Days nearest the rating omitted / false calls across three no-carry settings"
    rows = [row(headline, false/n, n, unit="invented worlds", kind="control"),
            row("Days nearest the rating omitted / recovery across six planted-total settings",
                detected/nplant, nplant, unit="invented worlds")]
    for program, table in tables.items():
        route = "Omit adjacent days" if program == "pf_pid_skip" else "Include adjacent days"
        for cell in table["rows"]:
            prefix = f"{route} / {WORLD[cell['world']]} / planted share {cell['share']}"
            if cell["lam_planted"] != "NA":
                prefix += " / retention " + cell["lam_planted"]
            worlds = int(cell["N_REP"])
            for metric, value in cell.items():
                if metric in PARAMETERS:
                    continue
                size = worlds
                label = "invented worlds"
                if metric.startswith("shuf_"):
                    size, label = int(cell["shuf_n"]), "shuffled copies"
                if metric in ("lam_cover_met", "lam2_cover_met"):
                    trigger = "tot_met" if metric == "lam_cover_met" else "skip_met"
                    size = round(worlds*float(cell[trigger]))
                    label = "worlds meeting the total rule"
                rows.append(row(prefix+" / "+metric, "" if value=="NA" else value, size, unit=label))
    basis = (f"The skipped-day rule passed in {false}/{n} no-carry worlds, including {current}/{ncurrent} "
             f"with a persistent current need only. It recovered {detected}/{nplant} worlds containing a planted "
             f"total and passed in {shuffled}/{tries} shuffled copies.")
    limitation = ("The simulations match the source roster and median day count. They simulate regular days with 10% "
                  "missing and use a decision margin of 0.005. Sensitivity at the real margin of 0.003 was unmeasured.")
    if member == "0040":
        limitation += " Only 13 of the 220 real people contributed eligible windows. The current-need control exceeded the 10% warning threshold."
    else:
        current_only = [r for r in tables["pf_pid"]["rows"] if r["world"] == "P"]
        denom = sum(int(r["N_REP"]) for r in current_only)
        calls = sum(round(int(r["N_REP"]) * float(r["tot_met"])) for r in current_only)
        limitation += f" With adjacent days included, the original total rule passed in {calls}/{denom} current-need-only worlds."
    register(unit, target, dict(question=f"Can the running-total test distinguish present from past shortfalls in diary {member}?",
            prediction="Recovery where a total was planted and few positive calls where no total was planted.",
            source="Round 41 invented diaries. Only respondent and day counts came from openESM "+member+".",
            sample=f"{s['people']} invented people and {s['median_observed_days']:,} days per person before simulated missingness. "
                   f"The original program ran {tables['pf_pid']['rows'][0]['N_REP']} replicates per setting and the skipped-day program ran ten.",
            method="Run both supplied programs at the observed roster size and median number of distinct days. Compare past "
                   "with mirrored future ratings. Rates are raw verdicts, with pooled shuffle counts shown separately. "
                   "The med_ fields are medians across worlds, including medians of individual interval endpoints. "
                   "The cover fields report coverage of a planted decay rate. A blank estimate means the quantity was undefined.",
            verdict="constructed calibration", basis=basis, limit=limitation,
            withheld="All 17 original settings and ten skipped-day settings are reported.", headline=headline), rows)
    specs = read(reports.SPECS)
    parent = specs["W10-PID1-"+member]
    parent["basis"] = parent["basis"].replace(" Source-shape sensitivity awaits CAL1.", "")
    note = f" [Source-shaped calibration](https://github.com/EmotiveAutomaton/sounding-line/blob/main/docs/exchange/r48/W10-{unit}.md). "+basis+" "+limitation
    if note not in parent["limit"]:
        parent["limit"] += note
    save(reports.SPECS, specs)


if __name__ == "__main__":
    for member in ("0039", "0040"):
        file_member(member)
    reports.build()
    reports.build(check=True)
