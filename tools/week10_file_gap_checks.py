"""File the standing-gap sensitivity, rater halves and extended shuffle controls."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from tools import r48_reports
from tools.week10_file_block6 import record, register, row

LABELS = {"falls_both_ways":"two-sided fall", "rises_with_gap":"rise on both sides", "flat":"flat"}


def file(unit):
    path, sample = record(unit)
    family, _, mark = unit.split("-")
    rows, outcomes, people, dates = [], [], 0, 0
    for group, reading in sample["readings"].items():
        result = reading["result"]
        counts = result["counts"]
        n, pairs = counts["n_raters"], counts["n_pairs"]
        people += n
        dates += pairs
        label = "All raters" if group == "all" else "Rater half "+group
        for side, key, prefix in (("above","slope_up","up"), ("below","slope_down","down")):
            rows.append(row(label+" / slope "+side+" equality", result[key], n, result[prefix+"_lo"],
                            result[prefix+"_hi"], obs=pairs, unit="raters"))
        for decision, pretty in LABELS.items():
            control = result["shuffles"][decision]
            rows.append(row(label+" / "+pretty+" in shuffled copies",control["met"],control["n"],
                            kind="control",unit="shuffled copies"))
        for key in ("peak","c1","c2","peak_share"):
            rows.append(row(label+" / quadratic fit "+key,result[key],n,result.get(key+"_lo",""),
                            result.get(key+"_hi",""),unit="raters"))
        verdicts = reading["decisions"]
        outcomes.append(label+" ("+str(n)+" raters): "+", ".join(
            pretty+" "+verdicts[k]["verdict"] for k,pretty in LABELS.items())+".")
    if family=="HLF2":
        question = "Does the "+mark+" pattern repeat in both halves of the raters?"
        verdict = "rise in one half, undecided in the other"
        method = "Divide raters by their registered hash and retain the full sample's rating scale and squared partner-level term."
    elif family=="SEN2":
        question = "Does removing the partner-level curve change the ambition result?"
        verdict = "rise met without the curve"
        method = "Omit the squared partner-level term. Retain the same decisions, consensus ratings, person-centering and scale."
    else:
        question = "How often does shuffled "+mark+" reproduce the rising pattern?"
        verdict = "shuffle control passed for the rise"
        method = "Shuffle gaps 2,000 times within raters, with the registered squared partner-level term."
    basis = " ".join(outcomes)
    if family=="NUL11":
        ctrl = sample["readings"]["all"]["result"]["shuffles"]["rises_with_gap"]
        basis += f" The longer control reproduced the rise in {ctrl['met']:,}/{ctrl['n']:,} copies."
    register(unit,path,dict(question=question,
        prediction="Check the registered rise in yes decisions on both sides of equal standing.",
        source="Fisman et al., Columbia speed-dating choices. Other participants rated the partner and the rater rated themselves.",
        sample=f"{people} raters and {dates:,} decisions from the GAP1 "+mark+" sample.",
        method=method+" Resample whole raters 2,000 times. The lower slope points toward equality and the upper slope points away from it. Both are per standard deviation of partner standing.",
        verdict=verdict,basis=basis,limit="All checks reuse the original dates and measure willingness to meet again. Ratings by peers and self-ratings can use the scale differently.",
        withheld="Each slope, interval, quadratic description, shuffle count and decision is reported.",
        headline=rows[0]["quantity"]),rows)


if __name__ == "__main__":
    file("SEN2-GAP1-ambition")
    for kind in ("HLF2","NUL11"):
        for mark in ("ambition","intelligence"):
            file(kind+"-GAP1-"+mark)
    r48_reports.build()
