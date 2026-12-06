"""Verify and file the two registered MIDUS product returns and the TXT1 calibration."""
import csv
import math

from runners.drive.cards import week10_txt_cal
from tools.week10_check_mnp1 import planted
from tools.week10_file_block6 import PUBLIC, STATE, filehash, gear, read, record, register, reports, row, save

MEASURES = ("Interaction", "Interaction with squared terms", "Rank interaction",
            "Predictive gain", "Corner ratio", "Lift at low mastery or control")


def product(unit):
    folder = gear.ROOT / unit
    rehearsal = unit.endswith("rehearsal")
    terminal = read(folder / "COMPLETE.json")
    sub = read(folder / "SUBMITTED.json")
    review = STATE / "reviews" / (unit + ".json")
    raw = folder / "gated-return/comparisons.csv"
    cost = read(folder / "COST.json")
    assert terminal["unit"] == unit and terminal["verified"] and terminal["review"] == filehash(review)
    assert terminal["aggregates"] == {raw.name: filehash(raw)}
    assert sub["entry"] == read(review)["r48"]["entry_sha256"] and read(folder / "EXIT.json")["code"] == 0
    assert sub["source"] == ("sm-family-fixture-v2" if rehearsal else "midus-m2-joined")
    assert sub["image"] == "sha256:476cc5ecbafa4ed927fd4e1f5df8912125bcc8d8a7f78dbf8ee2032bd196676f"
    assert cost["reservation_sha256"] == filehash(folder / "RESERVATION.json")
    with raw.open(newline="") as stream:
        cells = list(csv.DictReader(stream))
    if rehearsal:
        planted(cells)
    else:
        assert [(int(c["cell"]), int(c["n"])) for c in cells] == [(1,805),(2,805)]
    rows = []
    for measure, cell in zip(MEASURES, cells):
        for prefix, proxy in [("", "Environmental mastery"), ("control_", "Sense of control")]:
            estimate, lo, hi = (float(cell[prefix + k]) for k in ("estimate","lower","upper"))
            met, shuffles = (int(cell[prefix + k]) for k in ("shuffle_met","shuffles"))
            assert all(map(math.isfinite,(estimate,lo,hi))) and lo <= hi and 0 <= met <= shuffles == 200
            if not rehearsal and measure == "Interaction":
                assert hi < .138 and met <= 20
            label = proxy + " and generativity / " + measure
            rows.append(row(label, estimate, 805, lo, hi))
            rows.append(row(label + " / shuffled passes", met, 805, kind="control", obs=shuffles))
    form = "fine" if rehearsal else "coarse"
    target = PUBLIC / (unit + ".json")
    save(target,dict(unit=unit,finished=terminal["at"],submitted=sub["at"],image=sub["image"],
         source_alias=sub["source"],terminal_sha256=filehash(folder/"COMPLETE.json"),review_sha256=filehash(review),
         entry_sha256=sub["entry"],gated_table_sha256=filehash(raw),form_released=form,cells=len(cells),
         people=805,cpu_seconds_charged=cost["charged_cpu_seconds"]))
    spec = dict(question="Does generativity predict more purpose when mastery is higher?",
         prediction="The positive interaction should reach 0.138 purpose standard deviations and survive curvature, ranks and controls.",
         method="Fit mastery and generativity jointly, then repeat with sense of control in place of mastery. Scale purpose by its standard deviation. Fill invalid scale values with the within-roster median. Use 2,000 whole-person draws and 200 shuffles.",
         headline=rows[0]["quantity"])
    if rehearsal:
        spec.update(source="Invented respondents on the reviewed Spark target image.",sample="805 invented people.",
            verdict="planted product recovered",basis="The positive product survived the quadratic and rank checks for both proxies. Both upper corner-ratio bounds were below one.",
            limit="The invented data use a strong product and identical underlying mastery and control. The rehearsal tests the calculation.",
            withheld="The installed selector released all six registered rows for both proxies.")
    else:
        spec.update(source="MIDUS 2 survey and National Study of Daily Experiences, wave two. See the edition citations and acknowledgements in the R48 source terms.",
            sample="The previously released 805-person wave-two diary roster, matched to their survey records.",
            verdict="missed the registered positive interaction for both proxies",
            basis="Both primary upper bounds fell below 0.138. The mastery interval was below zero in the plain fit and crossed zero after adding squared terms. The sense-of-control intervals included zero in both fits.",
            limit="The three questionnaires were collected in the same wave. This comparison concerns one diary cohort and cannot establish causal direction.",
            withheld="The installed selector released the two coarse rows. Rank, predictive gain, corner ratio and lift at low mastery or control were withheld. The corner predictions remain open.")
    register(unit,target,spec,rows,sealed=True)


def calibration():
    unit = "TXT1-cal"
    target, result = record(unit)
    week10_txt_cal.check(unit, gear.ROOT/unit)
    rows = []
    for label, margin in result["margins"].items():
        if margin is not None:
            rows.append(row(label + " / calibrated gain",margin["gain"],868,obs=6,unit="invented writers"))
    for cell in result["cells"]:
        label = f'{cell["k"]} topics / {cell["source"]} / size {cell["size"]}'
        for k, v in cell.items():
            if k not in {"k","source","size","W","T","N_REP","shape"}:
                rows.append(row(label+" / "+k,float(v),868,obs=6,unit="invented writers"))
    register(unit,target,dict(question="How large a gain can the joint topic and tag comparison detect?",
        prediction="Set each margin at the first planted size recovered in at least 80 percent of repetitions at 32 topics.",
        source="Round 41 supplied topic and tag simulator run at the actual writer and comment counts.",
        sample="868 invented writers, 100 comments per writer, six repetitions per condition.",
        method="Vary the source and size of the association at 16 and 32 topics. For each primary direction record the median gain at the smallest qualifying plant.",
        verdict="both primary margins fixed",basis="At 32 topics both directions first qualified at planted size 0.30. The gain margin was 0.2554 for adding tags and 0.2297 for adding topics.",
        limit="Six repetitions give coarse recovery rates. Simulated topics and tags can be easier to distinguish than those in real writing.",
        withheld="All simulator cells and both topic counts are reported.",headline=rows[0]["quantity"]),rows)


if __name__ == "__main__":
    product("MNP1-rehearsal")
    product("MNP1-research")
    calibration()
    reports.build()
    reports.build(check=True)
