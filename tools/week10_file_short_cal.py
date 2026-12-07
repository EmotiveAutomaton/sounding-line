"""Report the two-day ordinary history calibration and scope its transfer."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from tools.week10_file_block6 import record, register, reports, row


def file_unit(unit):
    path, q = record(unit)
    people, days = q["people"], q["median_observed_days"]
    rows = []
    for c in q["rows"]:
        tag = f"{c['world']} share {c['share']} leak {c['lam_planted']}"
        for k, v in c.items():
            if k not in ("world","share","lam_planted","P_people","T_days","N_REP","window","shape"):
                rows.append(row(f"{tag} / {k}", "" if v == "NA" else v, int(c["N_REP"]), unit="simulated repetitions",kind="control"))
    cells = {(c["world"],c["share"],c["lam_planted"]):c for c in q["rows"]}
    null = cells["NONE","0.00","NA"]
    plants = [round(10*float(cells["TOTAL","0.05",rate]["tot_met"])) for rate in ("0.50","0.80")]
    register(unit,path,dict(question="How often does an ordinary carried total register in a short diary?",
        prediction="The ordinary earlier total should beat its time mirror more often with planted carry.",
        source="Round 41 pf_pid.py, supplied short-diary settings, sized from the verified source calendar.",
        sample=f"{people:,} invented people observed for {days} days. Ten repetitions in each of 17 conditions.",
        method="Use the original two-day forward and mirrored windows, the original missingness generator, one shuffle per repetition and 200 bootstrap draws per fit. Preserve every supplied world and planted size.",
        verdict="constructed ordinary-total calibration only",
        basis=f"With no signal the total met in {round(10*float(null['tot_met']))}/10. At a five-percent planted variance share it met in {plants[0]}/10 with a leak of 0.5 and {plants[1]}/10 with a leak of 0.8.",
        limit="The real primary skips the immediately preceding occasion. The supplied skip simulator needs seven-day windows on both sides and cannot fit this calendar. Its sensitivity remains unknown. The ordinary simulator uses a gain margin of 0.005 and the observed analysis uses 0.003.",
        withheld="All simulated panel statistics are filed. Undefined quantities are blank.",
        headline="NONE share 0.00 leak NA / tot_met"),rows)


if __name__ == "__main__":
    for member in ("0057","support"):
        file_unit("CAL1-PID1-"+member)
    reports.build()
    reports.build(check=True)
