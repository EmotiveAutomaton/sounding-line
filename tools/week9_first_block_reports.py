"""Project verified Block 1 aggregate receipts into the R48 report register."""
import csv
import io
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from runners.drive.cards import week_gear as gear
from runners.stage14.common import filehash, read
from tools import r48_reports as reports

PUBLIC = ROOT / "results/phase_2_4_stage_15/WEEK9"
STATE = ROOT / ".agent-state/drive-20261129/week9"
QUESTIONS = {
    "FAD1": "Does shame after criticism fade more slowly than pride after admiration?",
    "FAD2": "Does sadness fade at different rates after different need shortfalls?",
    "BND1": "Do dating choices favour partners close to the rater's own ambition?",
    "ADP2": "Does a bad play carry further into the next opening mood?",
    "TRT1": "Can five comment rounds return five comparisons on the same writer roster?",
    "SHP1": "Can the sealed panel release the registered complete-case roster counts?",
}
PREDICTIONS = {
    "FAD1": "Shame after criticism persists longer than pride after admiration.",
    "FAD2": "No direction was registered. The one-rate assumption would be challenged by a clear difference.",
    "BND1": "Intelligence predicts a yes. Greater ambition distance in either direction predicts fewer yes decisions. The equivalence margin is ±0.03.",
    "ADP2": "An unexpectedly bad play carries further than an equally good one into the next opening rating.",
    "TRT1": "A single common roster can support the five registered comparisons through the installed release path.",
    "SHP1": "Complete-case counts at each wave and across waves can pass a registered reporting form.",
}
LIMITS = {
    "FAD1": "Events are the rater's own report at the same prompt, and prompts are hours apart. Most shame ratings sit at the lowest step. An unanswered prompt may lengthen a gap nonrandomly.",
    "FAD2": "A day is the step, and a shortfall is her own rating. Two needs that fall together cannot be told apart.",
    "BND1": "Ambition as shown on a four-minute date stands in for status. Raters may use their own scale differently from the scale they use for others.",
    "ADP2": "The time between two plays is not bound, and players who came back after a bad play differ from those who did not.",
    "TRT1": "Writers chose to post their scores from different tests. Five comments an author measure the release path and nothing about a trait.",
    "SHP1": "A scale stands in for a need by its name and items. The check shows what can be asked of this panel, and measures nothing.",
}
TRAITS = ("Extraversion / respect", "Agreeableness / connection", "Openness / curiosity",
          "Conscientiousness / order, savings and serenity", "Neuroticism / worry")


def cell(label, value, n, unit, interval=None, observations=None, reading="descriptive"):
    low, high = interval if interval is not None else ("", "")
    return dict(quantity=label, estimate=value, lower=low, upper=high, size=n, unit=unit,
                observations="" if observations is None else observations, reading=reading)


def scalar(table, key):
    return table[key], (table[key + "_lo"], table[key + "_hi"])


def lag_rows(label, side):
    n, count = side["n_people"], side["n_rows"]
    rows = [cell(f"{label} / lag {i}", v, n, "people", (lo, hi), count)
            for i, (v, lo, hi) in enumerate(zip(side["w"], side["w_lo"], side["w_hi"], strict=True))]
    for key, name in [("rho", "fading rate"), ("keep1", "lag-one to same-prompt ratio")]:
        value, band = scalar(side, key)
        rows.append(cell(f"{label} / {name}", value, n, "people", band, count))
    rows.append(cell(f"{label} / bootstrap share at rate boundary", side["rho_bound_share"],
                     n, "people", observations=count))
    return rows


def comparison(label, table, side_labels, bootstrap_n, prediction):
    rows = []
    for side, desc in zip("ab", side_labels):
        rows.extend(lag_rows(f"{label} / {desc}", table[side]))
        rows.append(cell(f"{label} / {desc} / floor share", table["floor_" + side],
                         bootstrap_n, "people in draw roster"))
    for key, name in [("diff_rho", "rate difference"), ("diff_keep1", "ratio difference")]:
        value, band = scalar(table, key)
        rows.append(cell(f"{label} / {name}", value, bootstrap_n, "people in draw roster", band,
                         reading=prediction if key == "diff_rho" else "descriptive"))
    return rows


def diary(card, source, data):
    count, readings = data["counts"], data["readings"]
    rows = []
    if card == "FAD1":
        for window in ("all", "short"):
            for event, name in [("beh_criticism", "criticism"), ("status_upstaged", "upstaging")]:
                table = readings[window + "_" + event]["table"]
                rows.extend(comparison(f"{window} / {name}", table, ("shame", "pride"),
                                       count["ordered_people"], "positive"))
            pride = readings[window + "_pride"]
            for time, stat in zip(("next", "current", "previous"), pride["slopes"], strict=True):
                rows.append(cell(f"{window} / pride and {time} admiration", stat["estimate"],
                                 pride["support"]["people"], "people", stat["interval"], pride["support"]["rows"]))
        headline = "all / criticism / rate difference"
        verdict = readings["beh_criticism_reading"]
        basis = "The interval includes zero with all eligible gaps and with the cap of twice the diary's median gap. The upstaging comparison is also undecided."
        sample = f"{count['people']:,} people and {count['occasions']:,} original reports. {count['ordered_people']:,} people entered the draw roster. Each side lists its own analyzable sample."
        method = "The registered two-rate operator fitted within-person lag weights at the current and previous two prompts. Whole-person draws gave the intervals. The second reading restricts the gap. The report also gives the descriptive pride regression on past, concurrent and future admiration."
        key = "concurrent_pride_admiration"
        n = count["ordered_people"]
    else:
        single = set(readings) == {"belonging"}
        if single:
            rows.extend(lag_rows("belonging", readings["belonging"]))
            headline, verdict = "belonging / lag 0", "descriptive"
            basis = "This diary binds belonging alone. Its current-day and two lagged associations are reported."
        else:
            for family, table in readings.items():
                rows.extend(comparison(f"belonging minus {family}", table, ("belonging", family),
                                       count["daily_people"], "descriptive"))
            headline = "belonging minus autonomy / rate difference"
            undecided = all(t["diff_rho_lo"] <= 0 <= t["diff_rho_hi"] for t in readings.values())
            if not undecided:
                raise ValueError("Reassess the multi-need reading")
            void = any(t["void_a"] or t["void_b"] for t in readings.values())
            verdict = "could not say" if void else "undecided"
            basis = ("The same-day weight failed the positive lower-bound check in every comparison. The fitted weights are descriptive."
                     if void else "Each of the three rate-difference intervals includes zero. Equal rates remain possible.")
        sample = f"openESM {source} provided {count['people']:,} people, {count['occasions']:,} reports and {count['days']:,} person-days. Per-side sizes count people with usable lags."
        method = "Reports were averaged by person and day. A need shortfall required a full step below that person's average satisfaction, with adverse items oriented first. The unchanged two-rate operator fitted within-person lag weights and resampled whole people 2,000 times. Draw-roster sizes can exceed the usable sample of either side."
        key = "concurrent_belonging_shortfall_sadness"
        n = count["daily_people"]
    rows.append(cell(key.replace("_", " "), data["control"][key], n, "people in source analysis roster",
                     reading="control"))
    return rows, dict(source=f"openESM member {source}, the version pinned by the Week 9 source review.",
                      sample=sample, method=method, verdict=verdict, basis=basis, headline=headline)


def human(card, unit, data):
    if card.startswith("FAD"):
        return diary(card, unit.rsplit("-", 1)[1], data)
    v, c = data["readings"], data["counts"]
    rows = []
    if card == "BND1":
        for key, name in [("dist", "absolute ambition distance"), ("above", "partner above self"),
                          ("below", "partner below self"), ("c_int", "consensus intelligence"),
                          ("c_attr", "consensus attractiveness"), ("amb_linear", "linear ambition")]:
            for group, suffix, n in [("raters", "r", v["n_raters"]), ("partners", "p", v["n_partners"])]:
                x = v[key]
                rows.append(cell(f"{name} / {group}", x["est"], n, group,
                                 (x["lo_" + suffix], x["hi_" + suffix]), v["n_dates"],
                                 {"dist": "negative", "c_int": "positive"}.get(key, "descriptive")))
        rows.append(cell("attractiveness binding control", data["control"]["within_rater_attractiveness_slope"],
                         c["people"], "raters", observations=c["occasions"], reading="control"))
        return rows, dict(source="Columbia keyed speed-dating distribution, original reviewed edition.",
            sample=f"{c['source_rows']:,} source rows, {v['n_dates']:,} dates, {v['n_raters']} raters and {v['n_partners']} partners. {c['excluded_rows']} rows excluded.",
            method="Other people's ratings of a partner form the consensus. The linear probability fits compare dates within rater, with separate whole-rater and whole-partner intervals. The registered band requires a negative distance term in both resamplings and negative point estimates on both arms.",
            verdict="intelligence met, band undecided", basis="Both intelligence intervals are positive. Both distance intervals include zero, the above-self arm is positive at its point estimate, and the intervals extend beyond the equivalence margin.",
            headline="absolute ambition distance / raters")
    for key, stat in v.items():
        rows.append(cell(key.replace("_", " "), stat["estimate"], c["people_with_pairs"], "players",
                         stat["interval"], c["consecutive_pairs"],
                         {"bad_minus_good": "positive", "previous_first": "control"}.get(key, "descriptive")))
    return rows, dict(source="Rutledge phone task, verified actual repeat plays from TR1.",
        sample=f"{c['people_with_pairs']:,} players supplied {c['consecutive_pairs']:,} consecutive play pairs. {c['operator']['clusters_with_variation']:,} players supplied within-player variation.",
        method="The next play's opening rating was regressed within player on the previous play's signed positive and negative surprise totals and its opening rating. Intervals use 2,000 whole-player draws.",
        verdict="undecided", basis="The bad-minus-good interval includes zero. The positive-control point estimate passed the sign check, but its interval also includes zero. The data do not establish a stronger carry-over after bad plays.",
        headline="bad minus good")


def sealed(unit, terminal, folder):
    if unit.startswith("SHP1"):
        if terminal.get("reason") != "Sealed exit 4" or read(STATE / "block-1" / (unit+".exit.json"))["native"] != 12:
            raise ValueError("Unrecognized survey stop")
        if list((folder / "gated-return").glob("*")):
            raise ValueError("Unexpected files on withheld release")
        return [], dict(source="MIDUS three-wave panel, read through the approved three-survey mount.",
            sample="The selector released no analytical counts.",method="Three wave-specific complete-case rosters and their intersection were submitted to the predeclared reporting forms.",
            verdict="withheld", basis="Native exit 12. The launcher returned 4. No public field name was identified by this outcome.",
            no_headline="No roster count released")
    raw = folder / "gated-return/comparisons.csv"
    if terminal["aggregates"] != {"comparisons.csv": filehash(raw)}:
        raise ValueError("Gate release differs from the verified terminal")
    with raw.open(newline="") as f:
        table = list(csv.DictReader(f))
    invented = "invented" in unit
    n = 48 if invented else 868
    if [(int(r["cell"]), int(r["n"])) for r in table] != [(i,n) for i in range(1,6)]:
        raise ValueError("Unexpected released roster or form")
    rows = []
    for name, r in zip(TRAITS, table, strict=True):
        rows.append(cell(name, r["estimate"], n, "people", (r["lower"], r["upper"])))
        rows.append(cell(name+" / rotation reference", "", n, "people", (r["rotation_lower"], r["rotation_upper"]), reading="control"))
        for key in ("split_half", "ceiling"):
            rows.append(cell(name+" / "+key.replace("_"," "), r[key], n, "people"))
    return rows, dict(source=("Entirely invented histories in the target CPU-only image." if invented else
                               "PANDORA, Gjurković et al. (2021), original pinned archives and frozen TP72 reader."),
        sample=f"{n} {'invented ' if invented else ''}writers contributed five comments each, {n*5:,} comments in total. The five comparisons share all writers.",
        method="The reader took hash-ordered comments in whole rounds. Spearman correlations were resampled by whole writer. A 200-rotation reference, odd/even split reliability and its derived ceiling accompany each cell.",
        verdict="rehearsal passed" if invented else "pilot released", basis="The installed gate released all five comparisons. The fourth reader output measures order, savings and serenity. Its validity as a measure of Meaning remains open. This pilot qualifies the release path for the cumulative study.",
        headline=TRAITS[0])


def build():
    specs, locks = read(reports.SPECS), read(reports.SEALED)
    plan = read(STATE / "block-1/plan.json")
    outputs = {}
    for item in plan["units"]:
        unit, card = item["unit"], item["card"]
        if card not in QUESTIONS or unit.endswith("replay"):
            continue
        folder = gear.ROOT / unit
        private = item["lane"] == "Spark"
        marker = "FAILED" if card == "SHP1" else "COMPLETE"
        terminal = read(folder / (marker+".json"))
        cost = read(folder/"COST.json")
        if filehash(folder/"RESERVATION.json") != cost["reservation_sha256"] or filehash(ROOT/item["review"]) != item["review_sha256"]:
            raise ValueError("Review or resource receipt changed for "+unit)
        if marker == "COMPLETE" and (not terminal["verified"] or terminal.get("review",terminal.get("review_sha256")) != item["review_sha256"]):
            raise ValueError("Terminal review differs for "+unit)
        receipt = dict(unit=unit, card=card, terminal=marker, terminal_at=terminal["at"],
            terminal_sha256=filehash(folder/(marker+".json")), review_sha256=item["review_sha256"],
            cost_sha256=filehash(folder/"COST.json"), charged_cpu_seconds=cost["charged_cpu_seconds"], basis=cost["basis"])
        if private:
            rows, spec = sealed(unit, terminal, folder)
            exit_record = read(folder/"EXIT.json")
            receipt.update(native_exit=12 if card=="SHP1" else 0, launcher_exit=exit_record["code"],
                           elapsed_seconds=exit_record["elapsed_seconds"], aggregates=terminal.get("aggregates",{}))
        else:
            original, replay = [filehash(folder/(m+"_SUMMARY.json")) for m in ("execute","verify")]
            if original != replay or terminal["results"] != {"execute_SUMMARY.json":original,"verify_SUMMARY.json":replay}:
                raise ValueError("Independent replay differs for "+unit)
            data = read(folder/"execute_SUMMARY.json")
            rows, spec = human(card,unit,data)
            receipt.update(execute_sha256=original, replay_sha256=replay, counts=data["counts"],
                           control=data["control"], aggregate_readings=data["readings"])
        record = PUBLIC / (unit+".json")
        record.write_bytes((json.dumps(receipt,ensure_ascii=False,indent=2,allow_nan=False)+"\n").encode())
        key = "W9-"+unit
        buf = io.StringIO(newline="")
        writer = csv.DictWriter(buf,reports.FIELDS,lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
        target = reports.OUT/(key+".csv")
        target.write_bytes(buf.getvalue().encode())
        if private:
            locks[key] = filehash(target)
        specs[key] = dict(spec, week=9, **{"class":"S" if private else "P"}, question=QUESTIONS[card],
            short=QUESTIONS[card], prediction=PREDICTIONS[card], limit=LIMITS[card],
            record=record.relative_to(ROOT).as_posix(),
            withheld=("All registered forms were withheld. An approved form must pass the installed selector before any count can be reported."
                      if marker=="FAILED" else "All numerical rows in the verified aggregate return are reported. Individual records stay at source."),
            status="withheld" if marker=="FAILED" else "released aggregates")
        outputs[unit] = (specs[key]["verdict"], len(rows))
    for path, value in ((reports.SPECS,specs),(reports.SEALED,locks)):
        path.write_bytes((json.dumps(value,ensure_ascii=False,indent=2)+"\n").encode())
    reports.build()
    reports.build(check=True)
    return outputs


if __name__ == "__main__":
    for key, (verdict, count) in build().items():
        print(key,verdict,count)
