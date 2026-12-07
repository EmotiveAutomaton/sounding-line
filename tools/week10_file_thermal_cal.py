"""File the source-sized thermal calibrations beside their observed comparisons."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from runners.stage14.common import read
from tools.week10_file_block6 import record, register, reports, row, save
from runners.drive.cards.week10_thm1 import GROUPS


def count(world, metric):
    n = int(world["N_REP"])
    value = float(world[metric])
    cases = round(n * value)
    if not 0 <= cases <= n or abs(cases / n - value) > .000001:
        raise ValueError("Reported fraction differs from the replicate count")
    return cases


def file_unit(parent):
    unit = "CAL1-" + parent
    path, summary = record(unit)
    worlds = {r["world"]: r for r in summary["rows"]}
    if len(worlds) != 9 or any(int(r["N_REP"]) != 30 for r in worlds.values()):
        raise ValueError("Incomplete thermal calibration")
    flat = worlds["FLAT"]
    mixed = worlds["COMPOSITION"]
    steep = count(worlds["STEEP_1.2"], "steep_met")
    dull = count(worlds["DULL_0.8"], "dull_met")
    label = GROUPS[parent] or "all buildings"
    basis = (f"With the {label} counts, the rule detected the 1.2 steepening setting in "
             f"{steep}/30 simulations and the 0.8 dulling setting in {dull}/30. "
             f"On flat slopes it called steepening in {count(flat,'steep_met')}/30 and "
             f"dulling in {count(flat,'dull_met')}/30. With different building slopes but "
             f"no bend inside a building, the corresponding counts were "
             f"{count(mixed,'steep_met')}/30 and {count(mixed,'dull_met')}/30.")
    sensitivity = ("Both directions fell below the sheet's one-half recovery threshold."
                   if max(steep,dull) < 15 else
                   "Both directions exceeded the sheet's one-half recovery threshold."
                   if min(steep,dull) > 15 else "Recovery varies by direction.")
    method = ("Preserve the number of responses in each source building and simulate nine conditions, "
              "with 30 repetitions each. Use the supplied within-building ordered fit, a hinge at "
              "2.5 degrees, 200 building bootstraps and 20 within-building shuffles on an estimable fit.")
    limit = ("The simulation preserves vote counts. It generates temperatures and votes, so it can retain "
             "a different number of informative buildings from the survey. One repetition represents "
             "3.3 percentage points. Where fitted, all 20 shuffled copies were void on average. "
             "The narrow-range and no-signal conditions were void throughout. "
             "Schweiker et al. (2017) found that people interpret thermal sensation scale steps unequally.")
    rows = []
    for name, world in worlds.items():
        for metric, val in world.items():
            if metric not in ("world", "N_REP"):
                rows.append(row(name + " / " + metric, "" if val == "NA" else val,
                                int(world["N_REP"]), unit="simulated repetitions", kind="control"))
    register(unit, path, dict(question=f"At the observed building sizes ({label}), how often does the thermal fit detect a bend?",
             prediction="Flat slopes should seldom meet either directional rule. The registered steepening and dulling settings should be distinguishable.",
             source="Round 41 pf_sensor_gap.py, using building counts from the ASHRAE Global Thermal Comfort Database II, version 2.1.0 (Földváry Ličina et al., 2018).",
             sample=f"{summary['source_buildings']} buildings and {summary['source_votes']:,} votes define each simulated roster. Nine conditions, 30 repetitions per condition.",
             method=method, verdict="constructed sensitivity check", basis=basis+" "+sensitivity, limit=limit,
             withheld="All native numerical columns are filed. An empty estimate indicates an undefined simulation summary. The files contain aggregate statistics.",
             headline="STEEP_1.2 / steep_met"), rows)
    specs = read(reports.SPECS)
    specs["W10-"+unit]["short"] = f"Can these building sizes detect a thermal bend ({label})?"
    real = specs["W10-"+parent]
    note = f" {basis} {sensitivity} [Source-sized calibration](W10-{unit}.md)."
    if note not in real["limit"]:
        real["limit"] += note
    save(reports.SPECS, specs)


if __name__ == "__main__":
    for parent in GROUPS:
        file_unit(parent)
    reports.build()
    reports.build(check=True)
