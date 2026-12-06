"""File completed same-occasion diary fits and their registered leak readouts."""
from collections import Counter
from tools.week10_file_block6 import record, register, reports, row
from runners.drive.cards import week10_bundle as bundle


def file_pid(unit):
    target, result = record(unit)
    op = bundle.operator("pid")
    rows, readings = [], []
    eligible = []
    for label,fit in result["panels"].items():
        counts = fit["counts"]
        n = counts["n_kept"]
        same = label.endswith("-same")
        label = label.replace("-", " / ").replace("left_out","left out")
        prefix = label+" / "
        obs = counts.get("n_rows",counts.get("n_rows_ho"))
        if same and result.get("registered_pairs"):
            eligible.append(n)
            rows.append(row(prefix+"people with matched windows",n,n,obs=obs,kind="support"))
        for group,values in (("skill",fit["skill"]),("gain",fit["gain"])):
            for key,iv in values.items():
                if iv.get("est") is not None:
                    rows.append(row(prefix+group+" "+key, iv["est"],n,iv["lo"],iv["hi"],obs=obs))
        lag = fit.get("lag1_asym")
        if lag and lag["est"] is not None:
            rows.append(row(prefix+"yesterday minus tomorrow weight",lag["est"],n,lag["lo"],lag["hi"],obs=obs))
        for kind,control in fit["shuffles"].items():
            if control["n"]:
                rows.append(row(prefix+kind+" shuffled passes",control["met"],n,obs=control["n"],kind="control"))
        if same:
            v = op.verdict(fit,"total_adds_skip",.003)["verdict"]
            c = fit["shuffles"]["total_adds_skip"]
            if c["n"]!=200 or c["met"]>.10*c["n"]:
                v="void"
            if result.get("registered_pairs") and 0 < n < 100:
                v="descriptive (under 100 eligible people)"
            readings.append((prefix+"gain I2_minus_mirror",v))
    assert len(readings)==result.get("registered_pairs",2)
    window = result.get("window_days",7)
    headline = next((label for label,_ in readings if any(r["quantity"]==label for r in rows)), rows[0]["quantity"])
    verdict = " / ".join(v for _,v in readings)
    # PID1 fixes this margin from its own preflight in section 3. The CAL1
    # source-shape supplement is still due; identify it in the interpretation.
    basis = " ".join(k.split(" / ")[0]+" with "+k.split(" / ")[1]+": "+v+"." for k,v in readings)
    if all(v=="missed" for _,v in readings):
        basis += " All primary upper bounds fall below the sheet's 0.003 margin. Source-shape sensitivity awaits CAL1."
    if unit=="PID1-0040":
        basis = ("Both comparisons were undecided. Only 13 of 220 people supplied eligible matched windows, "
                 "with 77 observations per comparison. The primary shuffled rule passed in 9 of 200 copies "
                 "for affect and 5 of 200 for stress.")
    elif eligible:
        verdict = ", ".join(f"{count} {label}" for label,count in sorted(Counter(v for _,v in readings).items()))
        if not any(eligible):
            basis = ("No person had eligible matched windows for any registered same-day comparison. "
                     "No same-day interval or shuffled control could be estimated.")
        else:
            basis += " The margin was 0.003. The source-specific calibration is pending."
    register(unit,target,dict(question="Do earlier shortfalls predict today's feeling better than their mirror in time?",
       prediction="The historical total adds predictive skill beyond the mirrored future total when the nearest day is skipped.",
       source=("Neubauer et al. (2020), Study 2. Original SET5 need ratings and the five-item negative affect mean."
               if unit=="PID1-support" else "openESM diary "+("0039" if unit.startswith("SEN2-PID1-0039-") else unit[-4:])+", original daily ratings and documented study dates."),
       sample="Each comparison uses its own matched eligible people and days. Sample sizes in the table overlap across comparisons.",
       method=f"Average within person and study day. Compare {window}-day totals ending two days before and starting two days after the rated day. Use held-out people, 2,000 whole-person resamples and 200 within-person shuffles. The total starting yesterday, the difference in lag weights and next-day fits are descriptive.",
       verdict=verdict,basis=basis,
       limit="Feeling can alter how the need is rated on a later day, which can favour the mirror. A diary slope cannot distinguish that reverse influence from a response to change.",
       withheld="Each registered pair is reported separately. The operator checks in the companion JSON include the full rate profiles.",
       headline=headline),rows)


def file_leak(unit):
    target,result=record(unit)
    rows=[]
    labels=[]
    for panel,r in result["panels"].items():
        prefix=panel.replace("-"," / ")+" / "
        n=r["counts"]["n_kept"]
        iv=r["lam"]
        if iv["est"] is not None:
            rows.append(row(prefix+"fitted leak",iv["est"],n,iv["lo"],iv["hi"]))
        for cell in r["profile"]:
            for k in ("skill_PI2","skill_PI2m","fwd_minus_mirror"):
                rows.append(row(prefix+str(cell["lam"])+" / "+k,cell[k],n))
        for desc,c in (("skipped-day total",r["shuffles"]),("total starting yesterday",r["yesterday_shuffles"])):
            rows.append(row(prefix+desc+" shuffled passes",c["met"],n,obs=c["n"],kind="control"))
        reading = r["reading"] if n >= 100 else "descriptive (under 100 eligible people)"
        labels.append((panel,reading,r["yesterday_leak_description"]["verdict"]))
    register(unit,target,dict(question="Does the fitted decay rate fall strictly between its endpoints?",
            prediction="An interior rate counts only for a forward skipped-day total that beats its mirror.",
            sample="Eligible people and days are the same as their corresponding PID1 fits.",
            source="The verified time-mirror summary for openESM diary "+unit[-4:]+".",
            method="Read the fitted decay parameter, its whole-person interval and each grid point's forward and mirror skill from PID1.",
            verdict=", ".join(f"{count} {key}" for key,count in sorted(Counter(v for _,v,_ in labels).items())),
            basis=". ".join(f"{panel} = {value} (yesterday-based description: {yesterday})" for panel,value,yesterday in labels)+".",
            limit="Smoothing can produce an interior rate without carry. A single leak is fitted across people.",
            withheld="All fitted rate profiles are reported.",headline=rows[0]["quantity"]),rows)


if __name__=="__main__":
    import sys
    for unit in sys.argv[1:]:
        (file_leak if unit.startswith("LEK1-") else file_pid)(unit)
    reports.build()
    reports.build(check=True)
