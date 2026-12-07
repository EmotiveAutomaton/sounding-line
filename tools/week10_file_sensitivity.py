"""File registered diary interaction fits and their source-sized invented-world calibrations."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import r48_reports
from tools.week10_file_block6 import record, register, row


def thresholds(sample):
    output = {}
    for code, label in (("CONT","continuous"),("SCALE7","seven-point")):
        cells = [c for c in sample["cells"] if c["response"]==code]
        mixtures = sorted((c for c in cells if c["world"].startswith("MIX")), key=lambda c:float(c["planted_share"]))
        crossing = next((c for c in mixtures if float(c["prod_met"])>=.8),None)
        null, = [c for c in cells if c["world"]=="NONE"]
        output[label] = crossing, null
    return output


def calibration(member):
    unit = "CAL1-SNS1-"+member
    path,s = record(unit)
    rows, findings = [], []
    for label,(crossing,null) in thresholds(s).items():
        n = int(null["N_REP"])
        false = round(float(null["prod_met"])*n)
        if crossing:
            margin = float(crossing["m_used"])
            size = float(crossing["planted_share"])
            met = round(float(crossing["prod_met"])*n)
            rows.append(row(label+" / calibrated interaction margin",margin,n,unit="invented worlds"))
            findings.append(f"At the smallest tested crossing on the {label} scale, the planted share was {size:.0%}, the rule met in {met}/{n} and the median interaction was {margin:.5f}.")
        else:
            findings.append("The "+label+" response never reached four-in-five recovery in the mixtures tested.")
        findings.append(f"The {label} no-effect condition passed in {false}/{n}.")
    for c in s["cells"]:
        label = c["response"]+" / "+c["world"]
        for k,v in c.items():
            if k in {"shape","world","response","N_REP"}:
                continue
            rows.append(row(label+" / "+k,"" if v=="NA" else v,c["N_REP"],unit="invented worlds",
                            kind="control" if k.startswith("sh_") else "descriptive"))
    register(unit,path,dict(question=f"What size of interaction can diary {member}'s design detect?",
        prediction="Locate the first tested mixture with at least 80% positive verdicts, separately for continuous and seven-point ratings.",
        source="The registered Round 41 product simulator with two source dimensions replaced.",
        sample=f"{s['people']} invented people by {s['days']:,} occasions, 25 worlds per condition, {s['complete_replicates']} worlds total.",
        method="Keep the supplied generators, mixture sizes and two response scales. Run 200 resamples and 20 shuffles per world. The margin is the median interaction at the first qualifying mixture. In the table, prod denotes the product rule, nsa the test against a sum alone, and lowa the low-first-term comparison.",
        verdict="constructed calibration",basis=" ".join(findings),
        limit="Matching the respondent count and median number of occasions does not reproduce missing weeks or establish coverage for either real rating scale.",
        withheld="All 17 settings and their control and decision summaries are filed.",headline=rows[0]["quantity"]),rows)
    return s


def fit(member,cal):
    unit = "SNS1-"+member
    path,s = record(unit)
    rows, decisions, samples = [], [], []
    for key,p in s["panels"].items():
        n,days = p["people"],p["eligible_days"]
        samples.append(f"{key}: {n} people, {days:,} days")
        r = p["result"]
        def add(label, value, kind="descriptive"):
            if isinstance(value,dict):
                rows.append(row(key+" / "+label,value["est"],n,value["lo"],value["hi"],kind=kind,obs=days))
            else:
                rows.append(row(key+" / "+label,value,n,kind=kind,obs=days))
        decisions.append(key+": "+", ".join(k+" "+v["verdict"] for k,v in p["decisions"].items())+".")
        if r["void"]:
            add("eligible people",n,"support")
            continue
        for k in ("interaction","interaction_rank","interaction_curved","interaction_top","gain"):
            if r.get(k) and r[k].get("est") is not None:
                add(k,r[k],"positive" if k=="interaction" else "descriptive")
        add("within-person feeling standard deviation",p["within_feeling_sd"])
        for name,value in r["corners"]["means"].items():
            add("corner "+name,value)
        for name in ("lift_high","lift_low","ratio"):
            val=r["corners"][name]
            if val and val["est"] is not None: add(name,val)
        for name,ctl in r["shuffles"].items():
            rows.append(row(key+" / "+name+" in shuffled copies",ctl["met"],ctl["n"],kind="control",unit="shuffled copies"))
    void = all(p["result"]["void"] for p in s["panels"].values())
    source = ("Loneliness or feeling left out against depressed mood." if member=="0039" else
              "Social-contact shortfall against low-valence affect or stress.")
    basis = ("Neither pair supplied an eligible person. " if void else
             "Both primary interaction intervals included zero. Neither panel met the registered increase or showed a clear negative primary interaction. ")
    basis += " ".join(decisions)
    register(unit,path,dict(question=f"Does a week of shortfall amplify today's feeling in diary {member}?",
        prediction="A steeper within-person association with today's shortfall after a worse preceding week. A negative interaction whose interval is below zero describes dulling.",
        source="openESM "+member+". "+source,sample="; ".join(samples)+". The same person may contribute to both pairs.",
        method="Use the source's PID1 pairs and daily means. Require all seven preceding calendar days for the historical mean and at least two eligible days per person. Divide feeling by its pooled within-person spread. Fit the registered product operator with no imposed margin. Only the product rule bears on amplification. The other two readings describe a pure product.",
        verdict="void" if void else "undecided",basis=basis,
        limit="Missing daily ratings exclude whole histories. The continuous and seven-point simulations have regular observations. Their margins may not transfer to these responses. A curve in how two ratings are used together can resemble an interaction.",
        withheld="All estimable panels, intervals and control counts are filed. A pair without enough repeated histories has no fitted interval.",
        headline=rows[0]["quantity"]),rows)


if __name__=="__main__":
    for member in ("0039","0040"):
        fit(member,calibration(member))
    r48_reports.build()
    r48_reports.build(check=True)
