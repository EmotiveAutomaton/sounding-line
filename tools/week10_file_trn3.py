"""File the fine-form TRN3 return from the installed gate's released table."""
import csv
import math
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools.week10_file_block6 import BASIS, PUBLIC, STATE, filehash, gear, read, register, reports, row, save
from tools.week10_study_package import gate
from tools.week10_sealed import verified_target


def file_return():
    unit = "TRN3-research"
    folder = gear.ROOT / unit
    review_path = STATE / "reviews" / (unit + ".json")
    review = read(review_path)
    verified_target(review)
    terminal_path = folder / "COMPLETE.json"
    terminal = read(terminal_path)
    submission = read(folder / "SUBMITTED.json")
    cost = read(folder / "COST.json")
    table = folder / "gated-return/comparisons.csv"
    if (terminal["unit"] != unit or not terminal["verified"] or terminal["review"] != filehash(review_path)
            or submission["entry"] != review["r48"]["entry_sha256"] or submission["source"] != review["source"]
            or read(folder / "EXIT.json")["code"] != 0 or terminal["aggregates"] != {table.name: filehash(table)}
            or cost["reservation_sha256"] != filehash(folder / "RESERVATION.json")):
        raise ValueError("TRN3 release or cost receipt differs from the reviewed run")
    gate(table.parent)
    with table.open(newline="") as stream:
        cells = list(csv.DictReader(stream))
    if [(int(c["cell"]), int(c["n"])) for c in cells] != [(i, 868) for i in range(1, 6)]:
        raise ValueError("Expected the five released common-roster cells")
    pooled = {k.removeprefix("diagonal_"): v for k, v in cells[0].items() if k.startswith("diagonal_")}
    if any(c["diagonal_" + k] != v for c in cells for k, v in pooled.items()):
        raise ValueError("Inconsistent released pooled contrast")
    calibration = PUBLIC / "TRN1-cal-margin.json"
    margin = read(calibration)["primary"]["contrast"]
    headline = "Mean paired-minus-other contrast"
    rows, verdicts = [], {}
    for label, c in [(headline, pooled), *zip(BASIS, cells)]:
        estimate, low, high, band_low, band_high = (
            float(c[k]) for k in ("estimate", "lower", "upper", "rotation_lower", "rotation_upper"))
        passes, draws = int(c["shuffle_met"]), int(c["shuffles"])
        if (not all(math.isfinite(float(v)) for v in c.values()) or low > high or band_low > band_high
                or draws != 200 or not 0 <= passes <= draws):
            raise ValueError("Unexpected interval or permutation count")
        if passes > .1 * draws:
            verdict = "void"
        elif low > 0 and estimate > band_high:
            verdict = "met"
        elif high < margin:
            verdict = "missed"
        else:
            verdict = "undecided"
        verdicts[label] = verdict
        rows.extend([row(label, c["estimate"], 868, c["lower"], c["upper"], obs=86800),
                     row(label + " / permutation band centre", (band_low + band_high) / 2, 868,
                         c["rotation_lower"], c["rotation_upper"], "control", draws),
                     row(label + " / shuffled passes", passes, 868, kind="control", obs=draws)])
        if "split_half" in c:
            rows.extend([row(label + " / split-half agreement", c["split_half"], 868),
                         row(label + " / reliability ceiling", c["ceiling"], 868)])
    record = PUBLIC / (unit + ".json")
    save(record, dict(unit=unit, finished=terminal["at"], submitted=submission["at"],
                      review_sha256=filehash(review_path), terminal_sha256=filehash(terminal_path),
                      entry_sha256=submission["entry"], image=submission["image"], gated_table_sha256=filehash(table),
                      atlas_sha256=read(STATE / "atlas41/ENCODER_BINDING.json")["atlas_sha256"],
                      form_released="fine", margin_sha256=filehash(calibration), margin=margin,
                      verdicts=verdicts, cpu_seconds_charged=cost["charged_cpu_seconds"]))
    pair_readings = ", ".join(f"{label} ({verdicts[label]})" for label in BASIS)
    register(unit, record, dict(
        question="Do readers’ need marks recover the proposed trait pairings in writers’ topics?",
        prediction=f"The pooled paired advantage clears zero and the writer-permutation band. An upper interval below the registered margin of {margin:.4f} misses.",
        source="PANDORA (Gjurković et al., 2021). The retained terms permit public aggregate findings. ToMpathy TP157 supplies 256 aggregate topic profiles from open writing.",
        sample="868 writers on the TOP1 roster, with 100 comments each (86,800 comments).",
        method="Fit 32 topics in five writer folds using only base vectors. Four needs come from readers’ marks in the external atlas. Stress uses its mean worry score. For each trait, subtract the mean absolute correlation with its four other needs from its correlation with the proposed need. Average the five contrasts. Intervals use 2,000 whole-writer resamples. The null comparison uses 200 writer permutations. Schwartz et al. (2013) predicted traits from social-media vocabulary and topics. [Earlier study](https://doi.org/10.1371/journal.pone.0073791) · [Atlas and field binding](../../design/stage-15/week10/TRN3_ATLAS_BINDING.md).",
        verdict=verdicts[headline], basis=f"The pooled contrast was {float(pooled['estimate']):.4f}, with a 95% interval of [{float(pooled['lower']):.4f}, {float(pooled['upper']):.4f}]. {pooled['shuffle_met']} of {pooled['shuffles']} shuffled copies met the diagonal rule. The individual readings were {pair_readings}.",
        limit="The atlas assigns profiles from a different body of writing to one site's topics. Seven regions lack the four reader shares. Worry is model-scored. The same 868 writers contributed to TRN1 and TRN3.",
        withheld="The installed selector released the five contrasts and their shared pooled summary. Each released estimate represents 868 distinct writers.",
        headline=headline), rows, sealed=True)
    reports.build()
    reports.build(check=True)


if __name__ == "__main__":
    file_return()
