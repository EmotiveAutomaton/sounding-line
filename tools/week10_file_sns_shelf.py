"""File the complete registered diary shelf with its source-specific calibration."""
from collections import Counter
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import r48_reports
from tools.week10_file_block6 import record, register, row
from tools.week10_file_sensitivity import calibration, thresholds

MEMBERS = ("0056","0057","0063","0064","0070","0072","support")


def file_member(member):
    cal = calibration(member)
    unit = "SNS1-"+member
    path, s = record(unit)
    counts = Counter()
    rows = []
    eligible = []
    for pair, panel in s["panels"].items():
        result = panel["result"]
        n, days = panel["people"], panel["eligible_days"]
        eligible.append(n)
        verdict = panel["decisions"]["product"]["verdict"]
        counts[verdict] += 1
        negative = verdict != "void" and result["interaction"]["hi"] is not None and result["interaction"]["hi"] < 0
        counts["negative"] += int(negative)
        for kind, decision in panel["decisions"].items():
            rows.append(row(pair+" / "+kind+" / "+decision["verdict"]+" (indicator)",1,n,obs=days))
        if result["void"]:
            rows.append(row(pair+" / "+result["reason"],n,n,kind="support",obs=days))
            continue
        for name in ("interaction","interaction_rank","interaction_curved","interaction_top","gain"):
            value=result.get(name)
            if value and value["est"] is not None:
                rows.append(row(pair+" / "+name,value["est"],n,value["lo"],value["hi"],obs=days,
                                kind="positive" if name=="interaction" else "descriptive"))
        corners=result["corners"]
        for k,v in {**corners["means"],**{k:corners[k] for k in ("lift_high","lift_low","ratio")}}.items():
            if v and v["est"] is not None:
                rows.append(row(pair+" / "+k,v["est"],n,v["lo"],v["hi"],obs=days))
        for k,v in result["shuffles"].items():
            rows.append(row(pair+" / "+k+" in shuffled copies",v["met"],v["n"],kind="control",unit="shuffled copies"))
    total=len(s["panels"])
    headline="Registered pairs meeting the positive interaction rule"
    rows.insert(0,row(headline,counts["met"],total,unit="registered pairs"))
    basis=(f"Of {total} registered pairs, {counts['met']} met, {counts['undecided']} were undecided "
           f"and {counts['void']} were void. A further descriptive reading found a wholly negative primary interval in "
           f"{counts['negative']} pairs with a valid product control.")
    for label,(crossing,null) in thresholds(cal).items():
        n=int(null["N_REP"])
        hits=round(float(null["prod_met"])*n)
        basis+=f" The {label} no-effect condition passed in {hits}/{n}."
        if crossing is None:
            basis+=f" No tested mixture reached four-in-five recovery on the {label} scale."
        else:
            basis+=f" On the {label} scale the first crossing had a {float(crossing['planted_share']):.0%} share and margin {float(crossing['m_used']):.5f}."
    register(unit,path,dict(question=f"Does recent shortfall amplify today's feeling in the {member} diary?",
        prediction="A positive within-person interaction surviving the rank, curvature and shuffle checks. A wholly negative primary interval with a valid control describes dulling.",
        source=("Neubauer Study 2 with the three registered SET5 shortfalls and the mean of five negative feelings." if member=="support"
                else "openESM "+member+", all previously bound INV5 pairs on the PID1 day clock, with the same shortfall polarity."),
        sample=f"{s['dated_days']:,} recorded person-days before seven-day matching. The {total} pairs have {min(eligible)} to {max(eligible)} eligible people each. Counts overlap across pairs.",
        method="Require today's ratings and all seven preceding calendar days of shortfall, with at least two eligible days per person. Scale the feeling by its pooled within-person spread. Fit 2,000 participant resamples and 200 shuffles per estimable pair without a margin. The two pure-product decisions are descriptive.",
        verdict="void" if counts["void"]==total else ("positive in some pairs" if counts["met"] else "undecided"),
        basis=basis,limit="Several feelings can be rated by the same people on the same days. The per-pair intervals are unadjusted. A positive interaction for a positively worded feeling has a different meaning from an increase in distress. Complete-week selection and calendar missingness can limit sensitivity.",
        withheld="The table records each pair's sample, decisions and estimable intervals. Void pairs have a reason in the numerical record.",
        headline=headline),rows)


if __name__=="__main__":
    for member in MEMBERS:
        file_member(member)
    r48_reports.build()
    r48_reports.build(check=True)
