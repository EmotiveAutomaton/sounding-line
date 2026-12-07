"""File registered split and shuffle checks on the five qualifying diary pairs."""
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from runners.drive.cards import week10_gear as gear
from runners.stage14.common import filehash, read
from tools import r48_reports as reports
from tools.week10_file_block6 import PUBLIC, STATE, record, register, row, save

NAMES = {
    "beh_selfesteem":"self-esteem", "int_enthusiastic":"enthusiasm",
    "worry_childrenhealth":"worry about children's health", "comfort":"comfort",
    "parent_exhausted":"parental exhaustion", "status_admired":"admiration shortfall",
    "status_respected":"respect shortfall", "unappreciated":"feeling unappreciated"
}
FAILED = "HLF2-SNS1-0072-1"


def file_failure():
    raw = gear.ROOT / FAILED
    terminal = read(raw/"FAILED.json")
    usage = read(raw/"EXECUTE_JOB_USAGE.json")
    review = filehash(STATE/"reviews"/(FAILED+".json"))
    cost = read(raw/"COST.json")
    if (usage["exit_code"] != 1 or terminal["unit"] != FAILED or
            "invalid literal for int()" not in (raw/"execute.stderr.log").read_text() or
            filehash(raw/"LOCAL_REVIEW.json") != review or cost["reservation_sha256"] != filehash(raw/"RESERVATION.json")):
        raise ValueError("Failure evidence differs")
    target = PUBLIC / (FAILED+".json")
    save(target, dict(unit=FAILED, finished=terminal["at"], terminal_sha256=filehash(raw/"FAILED.json"),
                      review_sha256=review, diagnostic_sha256=filehash(raw/"execute.stderr.log"),
                      cpu_seconds=cost["charged_cpu_seconds"], disposition="participant-key conversion failed before fitting"))
    register(FAILED,target,dict(question="Did the parental-exhaustion interaction recur in both participant halves?",
             prediction="The positive interaction should recur in both halves.",
             source="openESM 0072 parent diary.",sample="No participant half reached fitting.",
             method="Assign each released participant key to one of two halves by hash, then repeat the registered fit.",
             verdict="engineering failure",basis="The numeric conversion rejected an alphanumeric key before splitting participants.",
             limit="This attempt estimates no effect. The registered repair hashes each original key as text.",
             withheld="No scientific table was produced by the failed attempt.",headline=None,
             no_headline="No estimate from this attempt"), [], status="no estimate")


def file_check(unit):
    target,s = record(unit)
    split = unit.startswith("HLF2")
    need, feeling = NAMES[s["need"]], NAMES[s["feeling"]]
    groups, evidence, rows = [], [], []
    for key, panel in s["readings"].items():
        label = "Half "+key if split else "All participants"
        result = panel["result"]
        counts = result["counts"]
        n, days = counts["n_people"], counts["n_rows"]
        decision = panel["decisions"]["product"]["verdict"]
        shuf = result["shuffles"]["product"]
        groups.append(f"{n} people with {days:,} eligible person-days in {label.lower()}")
        evidence.append(f"{label} {decision} ({shuf['met']}/{shuf['n']} shuffles met)")
        terms = {name:result[name] for name in ("interaction","interaction_rank","interaction_curved","interaction_top","gain")}
        for name, val in terms.items():
            if val and val["est"] is not None:
                rows.append(row(label+" / "+name,val["est"],n,val["lo"],val["hi"],obs=days))
        corners=result["corners"]
        for name,val in {**corners["means"], **{k:corners[k] for k in ("lift_high","lift_low","ratio")}}.items():
            if val and val["est"] is not None and not (name=="ratio" and corners["ratio_void"]):
                rows.append(row(label+" / "+name,val["est"],n,val["lo"],val["hi"],obs=days))
        for name,dec in panel["decisions"].items():
            rows.append(row(label+" / "+name+" / "+dec["verdict"]+" (indicator)",1,n,obs=days))
            ctl=result["shuffles"][name]
            rows.append(row(label+" / "+name+" in shuffled copies",ctl["met"],ctl["n"],unit="shuffled copies",kind="control"))
    num_met=sum(v["decisions"]["product"]["verdict"]=="met" for v in s["readings"].values())
    headline = "Participant halves meeting the interaction rule" if split else "All participants / interaction"
    if split:
        rows.insert(0,row(headline,num_met,len(groups),unit="participant halves"))
    member=unit.split("-")[2]
    register(unit,target,dict(question=f"Does the {need} interaction with {feeling} survive "+("a participant split?" if split else "the extended shuffle check?"),
          prediction="The primary, rank and curved interactions have lower bounds above zero and the product shuffle check passes.",
          source="openESM "+member+" on the exact qualifying SNS1 pair and seven-day clock.",
          sample=". ".join(groups)+".",method="Verify the original roster, eligible days and feeling scale. "+
          ("Hash the respondent key, fit each half separately and run 200 within-person shuffles per half." if split else
           "Refit the original people and use 2,000 within-person shuffles.")+
          " Use 2,000 participant resamples in each fit. Report the other two product criteria descriptively.",
          verdict=("met in both halves" if num_met==2 else "undecided across halves") if split else s["readings"]["all"]["decisions"]["product"]["verdict"],
          basis=". ".join(evidence)+".",limit="The pair was selected on its full-sample fit. These checks reuse the same diary, and half-samples have wider intervals.",
          withheld="Aggregate estimates and estimable intervals appear in the table. Undefined or void corner ratios have no usable estimate.",
          headline=headline),rows)


if __name__=="__main__":
    file_failure()
    units = [item["unit"] for item in read(STATE/"block-33/plan.json")["units"] if item["unit"] != FAILED]
    for unit in units + [FAILED+"-repair1"]:
        file_check(unit)
    reports.build()
    reports.build(check=True)
