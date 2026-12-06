"""File verified open-lane results from the first Week 10 block in R48 format."""
import csv
import io
import json
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from runners.drive.cards import week10_gear as gear
from runners.stage14.common import read,filehash
from tools import r48_reports as reports


def save(path,value):
    path.write_bytes((json.dumps(value,indent=2,ensure_ascii=False)+"\n").encode("utf8"))


def record(unit):
    raw=gear.ROOT/unit
    terminal=read(raw/"COMPLETE.json")
    review=ROOT/".agent-state/drive-20261205/week10/reviews"/(unit+".json")
    if (not terminal["verified"] or terminal["unit"]!=unit or
        terminal["review_sha256"]!=filehash(review) or filehash(raw/"execute_SUMMARY.json")!=terminal["results"]["execute_SUMMARY.json"]):
        raise ValueError("Terminal and inputs do not match")
    target=ROOT/"results/phase_2_4_stage_15/WEEK10"/(unit+".json")
    target.parent.mkdir(exist_ok=True,parents=True)
    observed=read(raw/"execute_SUMMARY.json")
    if observed["unit"]!=unit:
        raise ValueError("Unexpected summary")
    save(target,dict(unit=unit,completed=terminal["at"],summary=observed,
        terminal_sha256=filehash(raw/"COMPLETE.json"),review_sha256=filehash(review),
        cpu_seconds=read(raw/"COST.json")["charged_cpu_seconds"]))
    return target,observed


def land(unit):
    target,observed=record(unit)
    key="W10-"+unit
    buf=io.StringIO()
    w=csv.DictWriter(buf,fieldnames=reports.FIELDS,lineterminator="\n")
    w.writeheader()
    def add(label,est,n,lo="",hi="",obs="",kind="descriptive"):
        w.writerow(dict(quantity=label,estimate=est,lower=lo,upper=hi,size=n,unit="people",observations=obs,reading=kind))
    if unit.startswith("GEN1-"):
        readings=[]
        headline=None
        for group,p in observed["panels"].items():
            res=p["observed"]
            if res["void"]:
                readings.append(group+" lacked supported comparisons")
                continue
            for pair,delta in res["diff"].items():
                label=group+" / "+pair.replace("|"," over ")
                n=res["n_people"]
                add(label,delta["diff"],n,delta["lo"],delta["hi"],res["n_obs_used"])
                if pair in p["readings"]:
                    if headline is None:
                        headline=label
                    readings.append(group+" "+pair.replace("|"," over ")+": "+p["readings"][pair])
                    add(label+" / shuffles passing",p["shuffles"]["met"][pair],n,obs=p["shuffles"]["done"],kind="control")
        question="Do slope terms improve held-out happiness predictions on the phone game?"
        spec=dict(question=question,short=question,prediction="Adding slope terms improves held-out skill by at least 0.002, with a positive interval, across the three registered bases.",
            sample="Repeat players with observed ratings in both chronological parity halves. Counts are reported for each fit.",
            source="The original Rutledge phone-game release, using the SET4 roster and its fixed development rate.",
            method="Whole-player intervals use 2,000 draws. Each of 200 controls permutes the added columns together within the eligible trials of the same play. A comparison passing more than 20 shuffles is void.",
            verdict="fixed-rate comparison filed",basis=". ".join(readings)+". The broader GEN1 conclusion requires the rate controls.",
            limit="Twelve ratings in a short gambling game give a narrow measure of the slope of a need. The preflight did not include a second fading rate.",
            withheld="This open-source release reports model contrasts and support. The nearest prior model predicts momentary happiness from fading rewards and expectations (Rutledge et al., 2014).",headline=headline)
        if unit=="GEN1-rate":
            nested=read(target.parent/"GEN1-nested.json")["summary"]["panels"]["all"]["readings"]
            direct=read(target.parent/"GEN1-direct.json")["summary"]["panels"]["all"]["readings"]
            fixed={"both|standard":nested["standard_plus_both|standard"],
                   "slope|standard":nested["standard_plus_slope|standard"],
                   "derivatives|level":direct["derivatives|level"]}
            controls=[observed["panels"][k]["readings"] for k in ("selected_rate","two_rates")]
            labels={"both|standard":"First and second differences together",
                    "slope|standard":"First differences alone",
                    "derivatives|level":"Derivatives against the prediction-error level"}
            outcomes=[]
            for pair,label in labels.items():
                states=[fixed[pair],*(p[pair] for p in controls)]
                if all(v=="met" for v in states):
                    reading="met on all three bases"
                elif states[0]=="missed":
                    reading="missed on the fixed base"
                else:
                    reading="did not meet the criterion on all three bases"
                outcomes.append(f"{label} {reading} ({', '.join(states)}).")
            rates=observed["selected_by_training_half_and_fold"]
            spec.update(source="Original Rutledge phone-game release, on the SET4 repeat-player roster.",
                        verdict="; ".join(x.split(" (")[0] for x in outcomes),
                        basis=" ".join(outcomes)+" The contrast between the two expanded models is descriptive.",
                        method=spec["method"]+" Both held-out comparisons use the same trials. Each training half and fold selected its rate from 0.1 to 0.9 using only training players. The second base also includes the three sums at half that rate. Rates by training half and fold: "+", ".join(k+" = "+str(v) for k,v in sorted(rates.items()))+".",
                        headline="two_rates / both over standard")
        if unit=="GEN1-bands":
            spec["method"]+=" Band labels 2 and 3 refer to exact repeat-play counts; 4 means 4–5, 6 means 6–7 and 8 means at least 8."
    elif unit=="BRS1-intake-ms":
        n=observed["writers"]
        for label,count in observed["eligible_intervals"].items():
            add(label+" / eligible intervals",count,n,obs=observed["sessions"],kind="support")
        question="Do the original writing logs reproduce the timing cohort?"
        spec=dict(question=question,short=question,prediction="All 1,399 authenticated sessions link to their original event clocks.",
            sample="61 writers, 1,399 sessions.",source="The CoAuthor event release and the authenticated WLG pause records.",
            method="Verify raw hashes and writer ownership, then recompute each eligible interval from its two original timestamps.",
            verdict="timing intake passed",basis="All sessions reproduced the registered timing inputs.",
            limit="The writing study has 61 writers and its comparisons are descriptive under the Week 10 support rule.",
            withheld="Only counts are reported. Earlier studies find that pause lengths depend on position and writing fluency.",
            headline="before_sentence / eligible intervals")
    else:
        raise ValueError("Unknown report")
    (reports.OUT/(key+".csv")).write_bytes(buf.getvalue().encode("utf8"))
    specs=read(reports.SPECS)
    specs[key]=dict(week=10,**{"class":"P"},record=target.relative_to(ROOT).as_posix(),status="released aggregates",**spec)
    save(reports.SPECS,specs)


if __name__=="__main__":
    for name in sys.argv[1:]:
        if name not in ("GEN1-nested","GEN1-direct","GEN1-bands","GEN1-rate","BRS1-intake-ms"):
            raise ValueError("Unknown unit")
        land(name)
    reports.build()
    reports.build(check=True)
