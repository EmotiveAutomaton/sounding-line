"""File verified Week 10 set-point calibrations and their diary comparisons."""
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import r48_reports as reports
from tools.week10_file_open import record
from tools.week10_file_block6 import register, row


def calibration(unit, path, result):
    shape = result["shape"]
    n = shape["writers"]
    rows = []
    notes = []
    for key, label in (("obs","stranger"), ("obc","dated community")):
        margin = result["margins"][key]
        if margin is None:
            notes.append("No planted share reached four-in-five recovery against the "+label+".")
        else:
            rows.append(row("Calibrated gain against "+label,margin["gain"],n,unit="invented people"))
            notes.append(f"Against the {label}, the calibrated gain was {margin['gain']} at a standing share of {margin['share']}.")
    for part, cells in result["tables"].items():
        for cell in cells:
            label = f"{part}, {cell['world']}, block {cell['block']}, "
            label += ("return rate "+cell["return_rate"] if part=="drift" else "standing share "+cell["own_share"])
            for code in (("ret_met","dri_met","med_growth") if part=="drift" else ("obs_met","obc_met","med_oms","med_omc")):
                if cell.get(code) not in (None,"","nan","NA","None"):
                    rows.append(row(label+" / "+code,float(cell[code]),n,obs=cell["N_REP"],unit="invented people"))
    half, = [c for c in result["tables"]["drift"] if c["world"]=="SETPOINT" and float(c["return_rate"])==.5]
    notes.append(f"The planted half-persistence return was detected in {round(float(half['ret_met'])*int(half['N_REP']))} of {half['N_REP']} worlds.")
    register(unit,path,dict(
        question="What personal-mix gain and return toward a set point can the registered diary design detect?",
        prediction="Select the median gain at the first standing share with at least 80% recovery. Drift needs at least 80% recovery at half persistence.",
        source="The original Round 41 set-point simulator at the eligible openESM "+unit[5:9]+" roster dimensions.",
        sample=f"{n} invented people with {shape['median_complete_days']} days each. The source supplied {shape['complete_days']} complete person-days.",
        method="Run all three supplied tables, including length-matched strangers, the shared-community and walk worlds. Each simulated world preserves the registered generator and scoring settings.",
        verdict="margins filed; drift descriptive" if float(half["ret_met"])<.8 else "margins filed; drift qualified",
        basis=" ".join(notes),limit="The simulated mixes do not have the runs of similar days that real diaries can have.",
        withheld="The table and linked original record contain simulation aggregates. These rows set sensitivity for the real studies.",
        headline=rows[0]["quantity"]),rows)


def diary(unit, path, result):
    stretch = result.get("stretch_days", 10)
    member = "0040" if unit.startswith("SEN2-SPM1-0040-") else unit[-4:]
    scores = result["scores"]
    count = scores["counts"]
    n = count["n_writers_target"]
    notes = []
    rows = []
    for kind, field in (("own_beats_stranger","own_minus_stranger"), ("own_beats_community","own_minus_community")):
        decision = result["readings"][kind]
        notes.append(kind.replace("_"," ")+": "+decision["verdict"]+(" ("+decision["reason"]+")" if decision.get("reason") else "")+".")
        value = scores.get(field)
        if value is not None:
            rows.append(row(field, value["est"], n, value["lo"], value["hi"], obs=count.get("n_targets_community" if field=="own_minus_community" else "n_targets","")))
            sh = scores["shuffles"][kind]
            rows.append(row(field+" / shuffled copies passing",sh["met"],n,obs=sh["n"],kind="control"))
    drift = result["drift"]
    if drift.get("growth"):
        growth=drift["growth"]
        rows.append(row("Drift growth, "+result["drift_reading"],growth["est"],drift["counts"]["n_writers_used"],growth["lo"],growth["hi"]))
    for name,decision in result["drift_checks"].items():
        notes.append(name.replace("_"," ")+": "+decision["verdict"]+" ("+result["drift_reading"]+").")
    if not rows:
        rows.append(row("Eligible people",n,n,kind="support"))
    pair=[result["readings"][k]["verdict"] for k in ("own_beats_stranger","own_beats_community")]
    outcome=("own history beat both comparisons" if pair==["met","met"] else
             "missed against dated community" if pair[1]=="missed" else "combined prediction undecided")
    register(unit,path,dict(question="Does personal history predict the next diary stretch better than strangers and the dated community?",
        prediction="Require both the matched-stranger and same-date community comparisons. Apply the independently calibrated margins.",
        source="The openESM "+member+" diary and its dictionary, original release.",
        sample=f"{result['admissible_people']} eligible people with {result['admissible_days']} complete days; {result['days_with_other_people']} days had another participant for drift adjustment.",
        method=f"Average daily observations, standardize each item within person, subtract each day's mean across items and compare {stretch}-observation stretches using the supplied operator. Drift subtracts the mean of other people observed on the same calendar date. The original operator resamples whole people and shuffles histories.",
        verdict=outcome,basis=" ".join(notes),limit="A few rated items stand in for needs. A consistent response style can produce a person's usual mix. Scaling over each person's full record centers every item at zero and uses the target days in that scaling. These comparisons concern fluctuations. They cannot recover stable differences in average item levels. The simulations used the eligible roster dimensions but did not apply that centering to their planted levels.",
        withheld="Only aggregate study and simulation figures are reported. Personal set points in well-being are previously described.",
        headline=rows[0]["quantity"]),rows)


if __name__=="__main__":
    for unit in sys.argv[1:]:
        if unit not in {"SEN2-SPM1-0040-days5","SEN2-SPM1-0040-days20","SPM1-0039","SPM1-0040","SPM1-0039-cal","SPM1-0040-cal"}:
            raise ValueError(unit)
        path, result = record(unit)
        (calibration if unit.endswith("-cal") else diary)(unit,path,result)
    reports.build()
    reports.build(check=True)
