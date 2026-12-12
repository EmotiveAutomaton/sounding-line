"""Assemble the three registered end-of-lattice tables from released aggregate cells."""
from pathlib import Path
import csv
import subprocess

from runners.stage14.common import atomic, filehash, read
from . import week11_gear as gear

ROOT = gear.REPO
REPORTS = ROOT / "docs/exchange/r48"
PUBLIC = gear.ROOT.parent.parent / "WEEK11"
SOURCES = {
    "LAT2-pooled-setting": {
        "ANG1-0056":"0056","ANG1-feelings":"0057",
        **{"LAT2-split-"+k:k for k in ("0014","0056","0062","0076")}},
    "LAT2-pooled-closing": {
        "RGE1-table-0056":"0056","RGE1-table-0057":"0057","RGE1-0057":"0057",
        "RGE1-forgiving-0060":"0060","RGE1-0062":"0062","RGE1-0072":"0072"},
    "LAT2-pooled-trait":{"TRC1-levels":"0057","LAT2-cells-0010":"0010","LAT2-cells-0056":"0056",
                         "CAL4-TRC1-0056":"0056"},
}


def design(unit):
    notes = Path(gear.AUTHORITY).parent / "LAT2_POOLED.md"
    sources = SOURCES[unit]
    inputs = [notes]
    expected = {}
    for name in sources:
        for ext in ("md","csv"):
            path=REPORTS/("W11-"+name+"."+ext)
            expected[path]=filehash(path)
        if name=="CAL4-TRC1-0056":
            record=PUBLIC/(name+".json")
            expected[record]=filehash(record)
    revision = "e2b81b74dde80ca99714bb1b6434b3b289daf00e"
    for path in expected:
        ref = revision + ":" + path.relative_to(ROOT).as_posix()
        released = subprocess.check_output(["git", "cat-file", "blob", ref], cwd=ROOT)
        if released.replace(b"\r\n", b"\n") != path.read_bytes().replace(b"\r\n", b"\n"):
            raise ValueError("Source differs from its released table: " + path.name)
    return dict(inputs=[*inputs,*expected],expected=expected,requires=["LAT2-census",*sources],
                operations=["execute","verify"],cap=600,peak=.4,
                source="Previously released Week 11 aggregate tables, counts, limits and calibrated readings")


def selected(kind, source, label):
    if kind=="setting":
        if source=="ANG1-0056":
            return label in ("setting_share","n_people_used","var_person_plus_setting")
        if source=="ANG1-feelings":
            return label.endswith((" / setting share"," / eligible people"," / combined stable variance"))
        return label.endswith((" / setting_share"," / n_people_used"," / observed occasions"," / var_person_plus_setting"," / mean of person means"))
    if kind=="closing":
        if source.startswith("RGE1-table-"):
            return " with " in label
        if source.startswith("RGE1-forgiving"):
            return label.endswith((" / next-day slope"," / change in carry"))
        # The registered four-item, complete-case fit and the broad adjacent-pair
        # table are separately identified, even where they refer to the same diary.
        return " / B / " in label or " / M / " in label
    if source=="CAL4-TRC1-0056":
        return label.endswith((" / registered margin", " / empirical raw", " / empirical corrected"))
    if source=="TRC1-levels":
        return label.startswith("Original / ") and ", " in label and label.endswith((" / raw"," / corrected"))
    return label.endswith((" / raw Neuroticism association"," / corrected Neuroticism association"))


def assemble(unit):
    kind=unit.rsplit("-",1)[1]
    cells=[]
    for source, diary in SOURCES[unit].items():
        path=REPORTS/("W11-"+source+".csv")
        with path.open(encoding="utf-8-sig",newline="") as stream:
            rows=[r for r in csv.DictReader(stream) if selected(kind,source,r["quantity"])]
        if not rows or len({r["quantity"] for r in rows})!=len(rows):
            raise ValueError("Empty or duplicate source cells in "+source)
        for row in rows:
            cells.append(dict(diary=diary,source=source,**row))
    result=dict(unit=unit,source_reports=list(SOURCES[unit]),diaries=sorted(set(SOURCES[unit].values())),cells=cells)
    if kind=="trait":
        result["calibrated_pairs"]=read(PUBLIC/"CAL4-TRC1-0056.json")["aggregate"]["empirical_readings"]
    return result


def fixture():
    assert selected("setting","LAT2-split-0014","well / n_people_used")
    assert not selected("setting","LAT2-split-0014","well / setting_bound shuffled intervals across margin")
    assert selected("closing","RGE1-0057","all / B / int_angry with respect")
    assert not selected("closing","RGE1-0057","all / angle")
    assert selected("trait","TRC1-levels","Original / Neuroticism, Stress / corrected")
    assert not selected("trait","TRC1-levels","Original / Neuroticism, Stress / upper permutation bound")
    return dict(retains_below_floor_support=True,excludes_shuffle_counts_from_shares=True,keys_source_specific_coefficients=True)


def run(unit, directory, mode):
    result=assemble(unit)
    if mode=="verify":
        if read(directory/"execute_SUMMARY.json")!=result:
            raise ValueError("The pooled record failed independent reconstruction")
        result=dict(unit=unit,matched=True,source_cells=len(result["cells"]))
    elif mode!="execute":
        raise ValueError(mode)
    atomic(directory/(mode+"_SUMMARY.json"),result)


def check(unit, directory):
    paths=[directory/(mode+"_SUMMARY.json") for mode in ("execute","verify")]
    original,verified=(read(p) for p in paths)
    if original["unit"]!=unit or verified["unit"]!=unit or not verified["matched"] or len(original["cells"])!=verified["source_cells"]:
        raise ValueError("Pooled record is incomplete")
    return {p.name:filehash(p) for p in paths}
