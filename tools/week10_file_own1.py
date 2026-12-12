"""File the verified OWN1 comparison and registered follow-ups from their released aggregates."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools.week10_file_block6 import record, register, row
from tools import r48_reports

LABEL = "held back, not later"
LIMIT = ("The split is not in time, so this shows that her own choices tell her other choices "
         "and does not show that earlier ones tell later ones. A fingerprint identifies a browser. "
         "Four dimensions of one game are a narrow trace, and careless answering can contribute to a gain.")


def file_report(unit):
    path, data = record(unit)
    fit = data["fit"]
    counts = fit["counts"]
    n = counts["n_people"]
    assert data["label"] == LABEL
    rows = []

    def add(label, value, size, **kwargs):
        kwargs.setdefault("unit", "browser fingerprints")
        rows.append(row(LABEL + " / " + label, value, size, **kwargs))

    for kind, field in (("own_beats_crowd","own_over_crowd"),("own_beats_stranger","own_over_stranger")):
        result = fit[field]
        add(field + ", nats per choice", result["d"], n, lo=result["lo"], hi=result["hi"],
            kind="positive" if data["verdicts"][kind]["verdict"] == "met" else "descriptive", obs=counts["n_heldout"])
        shuffle = fit["shuffles"][kind]
        add(kind + ", shuffled traces meeting rule", shuffle["met"], shuffle["n"], unit="shuffles")

    pooled = fit["specific_over_pooled"]
    add("dimension-specific over general, nats per choice", pooled["d"], n, lo=pooled["lo"], hi=pooled["hi"])
    dimensions = data["dimensions"]
    guard = None
    for panel in fit["by_dim"]:
        d = panel["d"]
        name = dimensions[d]
        if name == data["closest_to_half"]:
            guard = panel
        add(name + ", crowd trace probability", data["crowd_trace_rates"][d], n, unit="roster browsers")
        for field,prefix in (("own_over_crowd","ooc"),("own_over_stranger","oos")):
            add(name + ", " + field + ", nats per choice", panel[field], panel["n_people"],
                lo=panel[prefix+"_lo"], hi=panel[prefix+"_hi"])
    for panel in fit["by_trace"]:
        add(panel["bin"]+" trace choices, gain over crowd", panel["own_over_crowd"], panel["n_cells"],
            unit="browser-dimension cells")
    both = all(v["verdict"] == "met" for v in data["verdicts"].values())
    guarded = guard["ooc_lo"] is not None and guard["ooc_lo"] > 0
    decision = "met" if both and guarded else ("missed" if data["verdicts"]["own_beats_crowd"]["verdict"] == "missed" else "undecided")
    group = ""
    if unit.startswith("HLF2"):
        group = " This is visitor hash half " + unit[-1] + ", selected by the first SHA-256 byte modulo two before fitting."
    if unit.startswith("NUL11"):
        group = " The extended control permutes whole traces 2,000 times."
    register(unit,path,dict(question="Did a browser’s own choices predict its held-back choices better?",
        prediction="Both gains must meet the registered rule, and crowd gain must clear zero on the nearest-even dimension. The margin is 0.000136 nats per choice.",
        source="Awad et al. (2018), Moral Machine. [Source archive](https://osf.io/3hvt2/).",
        sample=f"{n:,} returning browser fingerprints, {counts['n_trace']:,} trace and {counts['n_heldout']:,} held-back dimension records. One response can supply two dimensions."+group,
        method=LABEL+". Within each browser, sort distinct choice keys by seeded hash and hold back the lowest half, rounding down. Fit the registered shrinkage operator, compare whole-browser log-loss gains, and bootstrap 2,000 times. Crowd probabilities use the trace. The bands describe browser-dimension cells.",
        verdict=decision, basis=f"Own versus crowd {data['verdicts']['own_beats_crowd']['verdict']}. Own versus stranger {data['verdicts']['own_beats_stranger']['verdict']}. The nearest-even dimension was {data['closest_to_half']}, with crowd gain {guard['own_over_crowd']:.6f} [{guard['ooc_lo']:.6f}, {guard['ooc_hi']:.6f}].",
        limit=LIMIT, withheld="The per-dimension, count-band and specific-over-general readings are descriptive. Chronological inference requires the separate ordered unit.",
        headline=rows[0]["quantity"]),rows)


if __name__ == "__main__":
    file_report(sys.argv[1])
    r48_reports.build(False)
