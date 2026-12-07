"""File the registered standing-gap comparisons and their source-sized calibrations."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from runners.drive.cards import week10_gear as gear
from runners.stage14.common import read
from tools import r48_reports
from tools.week10_file_block6 import record, register, row

MARKS = {"ambition":"ambition", "intelligence":"intelligence", "income":"neighbourhood income"}
WORLD = {"TENT_YN":"Fall on both sides", "LOWER_ONLY_YN":"Fall below only",
         "MIDDLING_YN":"Preference for middling partners", "NONE_YN":"No standing effect"}
KINDS = {"fb":"two-sided fall", "rw":"rise across both sides", "flat":"flat"}
LIMIT = "A four-minute date measures willingness to meet again. Belonging is outside the measurement."


def calibration_counts(sample):
    null, = [c for c in sample["cells"] if c["world"]=="NONE_YN"]
    planted, = [c for c in sample["cells"] if c["world"]=="TENT_YN" and float(c["size"])==.03]
    def hits(c):
        return round(float(c["fb_met_m03"])*int(c["N_REP"]))
    return hits(null), hits(planted), int(planted["N_REP"])


def calibration(mark):
    unit = "CAL1-GAP1-" + mark
    path, s = record(unit)
    null, hit, n = calibration_counts(s)
    headline = "Recovery of the planted three-percentage-point fall on each side"
    rows = [row(headline,hit/n,n,unit="invented worlds")]
    for c in s["cells"]:
        label = f"{WORLD[c['world']]} / size {c['size']} / control for partner level {c['level']}"
        for k,val in c.items():
            if k in {"study","world","level","size","N_REP"}:
                continue
            if k.startswith(("fb_","rw_","flat_")):
                test,decision,margin = k.split("_")
                quantity = f"{KINDS[test]} / {decision} share / margin {int(margin[1:])/100:.2f}"
            else:
                quantity = k
            copies = k.startswith("sh_")
            rows.append(row(label+" / "+quantity, "" if val=="NA" else val,
                c["sh_n_total"] if copies else c["N_REP"], unit="shuffled copies" if copies else "invented worlds",
                kind="control" if copies else "descriptive"))
    method = ("Run the supplied binary-choice simulation at the source's eligible rater count and median number "
              "of distinct partners. Use all nine settings, 200 rater resamples and 50 shuffles in each world. "
              "The med_ columns are medians across worlds, including medians of individual interval endpoints.")
    basis = f"The two-sided rule met in {hit}/{n} worlds at the 0.03 margin and {null}/{n} with nothing planted."
    if hit < n/2:
        basis += " Sensitivity at the registered margin is below one half."
    register(unit,path,dict(question="Can the "+MARKS[mark]+" roster detect a fall on both sides?",
        prediction="Detect a three-percentage-point drop per standard deviation of gap on both sides.",
        source="Invented binary choices from the pinned Round 41 dyad simulator.",
        sample=f"{s['people']} invented raters with {s['median_distinct_partners']} dates each, 40 worlds per condition.",
        method=method,verdict="constructed calibration",basis=basis,
        limit="The simulated standing measures are clean. Income in the real data is a neighbourhood figure. "
              "The ambition and intelligence simulations have identical dimensions and seeds and provide one calibration at that size.",
        withheld="All nine settings, including the middling-partner controls, are filed.",headline=headline),rows)


def comparison(mark):
    unit = "GAP1-"+mark
    path, s = record(unit)
    r = s["result"]
    d = s["decisions"]
    n = r["counts"]["n_raters"]
    dates = r["counts"]["n_pairs"]
    headline = "Slope above the rater's own standing"
    rows = [row(headline,r["slope_up"],n,r["up_lo"],r["up_hi"],obs=dates,unit="raters"),
            row("Slope below the rater's own standing",r["slope_down"],n,r["down_lo"],r["down_hi"],obs=dates,unit="raters")]
    rows += [row("Gap below zero / dates",r["counts"]["n_down"],n,unit="raters"),
             row("Gap above zero / dates",r["counts"]["n_up"],n,unit="raters"),
             row("Gap exactly zero / dates",dates-r["counts"]["n_down"]-r["counts"]["n_up"],n,unit="raters"),
             row("Partner standard deviation in original units",s["partner_sd"],n,unit="raters"),
             row("Quadratic peak location",r["peak"],n,r["peak_lo"],r["peak_hi"],unit="raters")]
    for k in ("c1","c2","peak_share"):
        rows.append(row("Quadratic fit / "+k,r[k],n,unit="raters"))
    for k,q in r["shuffles"].items():
        rows.append(row(k+" / positive shuffled copies",q["met"],q["n"],kind="control",unit="shuffled copies"))
    cal = read(gear.ROOT/("CAL1-"+unit)/"execute_SUMMARY.json")
    null,hit,worlds = calibration_counts(cal)
    verdict = d["falls_both_ways"]["verdict"]
    rising = d["rises_with_gap"]["verdict"]
    basis = (f"The two-sided fall was {verdict}, the rise across both sides was {rising}, and the flat reading "
             f"was {d['flat']['verdict']}. The no-effect calibration met the two-sided rule in {null}/{worlds} worlds. "
             f"The planted three-point drop was detected in {hit}/{worlds}.")
    limit = LIMIT+" Arm slopes are fitted terms conditional on the partner-level curvature."
    if hit < worlds/2:
        limit += " Limited sensitivity at the margin. Income represents the home neighbourhood, and matching required figures for both people."
    else:
        limit += " Other people's assessments of the partner and the rater's self-assessment may use the rating scale differently."
    register(unit,path,dict(question="Is a yes less likely on either side of equal "+MARKS[mark]+"?",
        prediction="The upper-arm slope is negative and the lower-arm slope positive. The registered margin is 0.03 in probability per partner standard deviation.",
        source="Fisman et al., Columbia keyed speed-dating study. "+("Home-neighbourhood income for each member of the pair." if mark=="income" else
               "Other raters' consensus for the partner, excluding all the decision-maker's votes, and the decision-maker's own prior rating."),
        sample=f"{n} raters, {dates:,} decisions in the matched sample.",
        method="Fit separate within-rater slopes above and below equal standing on a common partner standard-deviation scale. "
               "On the lower side a positive slope means a higher probability of yes when approaching equality from below. "
               "The registered fit includes the square of the partner's scaled standing. Resample raters 2,000 times and shuffle gaps within raters 200 times.",
        verdict=verdict,basis=basis,limit=limit,withheld="Both arm intervals, all three shuffle counts and the quadratic description are filed.",headline=headline),rows)


if __name__ == "__main__":
    for name in MARKS:
        calibration(name)
        comparison(name)
    r48_reports.build()
    r48_reports.build(check=True)
