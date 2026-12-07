"""File the four registered unweighted ATUS comparisons from their verified returns."""
from tools.week10_file_block6 import record, register, reports, row


SOURCE = "US Bureau of Labor Statistics, American Time Use Survey Well-Being Modules and Basic Activity and Who files, 2010, 2012, 2013 and 2021. US government public-domain data."
LIMIT = "Company is a proxy for passing something on, and activity family is a proxy for competence. Respondents usually rated three episodes. Scale curvature can change an interaction. Early activity selection was imperfect and 2021 covered March to December. Findings describe the unweighted sample."
KINDS = {"product": "interaction", "not_sum_alone": "low-to-high lift ratio", "low_a_still_high": "lift in low-scoring activities"}
QUANTITIES = {"interaction": "activity by company interaction", "interaction_curved": "interaction with squared terms",
              "interaction_rank": "interaction on within-person ranks", "interaction_top": "interaction for a top-third rating",
              "gain": "held-out gain over the sum"}


def panel_rows(title, panel):
    f = panel["fit"]
    n, obs = f["counts"]["n_people"], f["counts"]["n_rows"]
    values = [(label, f[key]) for key, label in QUANTITIES.items()]
    c = f["corners"]
    values.extend((k, c[k]) for k in ("lift_low", "lift_high", "ratio"))
    values.extend(c["means"].items())
    rows = [row(title+" / "+label, iv["est"], n, iv["lo"], iv["hi"], obs=obs)
            for label, iv in values if iv and iv["est"] is not None and iv["lo"] is not None]
    notes = []
    for k, label in KINDS.items():
        v, sh = panel["readings"][k], f["shuffles"][k]
        rows.append(row(title+" / "+label+" / shuffled passes", sh["met"], n, kind="control", obs=sh["n"]))
        notes.append(label+" "+v["verdict"]+" ("+v["reason"]+")")
    return rows, title+" — "+", ".join(notes)+"."


def file_unit(unit):
    target, value = record(unit)
    res = value["results"]
    hidden = value["company_missing"]
    sample = f"121,644 rated episodes in four survey years. Company information was absent or conflicting in {hidden:,} episodes. Each table gives the contributing respondents and episodes."
    spec = dict(source=SOURCE, sample=sample, limit=LIMIT)
    rows = []
    if "corners" in unit:
        coding = unit[-1]
        for c in res["corners"]:
            label = "competence "+("high" if c["a"] else "low")+", propagation "+("high" if c["b"] else "low")
            rows.append(row(label, c["estimate"], c["n"], c["lower"], c["upper"], obs=c["episodes"]))
        spec.update(question="How meaningful were activities in each of four coded groups?",
                    prediction="The pattern for care depends on whether care is assigned low or high competence.",
                    method=f"Subtract each person's mean from episode meaning on the original scale. Coding {coding} assigns care to "
                           +("low" if coding=="H" else "high")+" competence. Religion stays low under both codings. Company adds propagation. Intervals resample whole respondents 2,000 times.",
                    verdict="descriptive", basis="Under H, the highest mean belongs to low competence and high propagation. Under S, it belongs to high competence and high propagation.",
                    withheld=f"All four coded groups are reported. {res['uncoded']:,} episodes lacked a specified corner or usable company code. Respondent counts overlap across groups.",
                    headline=rows[1]["quantity"])
    else:
        notes = []
        for key, arms in res.items():
            for arm, panel in arms.items():
                if arm=="mean_half_interaction":
                    n = arms["joint"]["fit"]["counts"]
                    rows.append(row("Arithmetic mean of the two half interactions", panel, n["n_people"], obs=n["n_rows"]))
                    continue
                rr, note = panel_rows(key+" "+arm, panel)
                rows.extend(rr)
                notes.append(note)
        main = unit=="TUS1-product"
        spec.update(question="Does company add more meaning in activities that otherwise score higher?",
                    prediction="A positive interaction survives the rank and curvature checks, and the company lift is smaller in lower-scoring activities.",
                    method="Divide meaning by its standard deviation across the registered episodes. Learn activity and company scores on the other half of respondents. Fit the product within respondent with a 0.016 margin, 2,000 whole-respondent resamples and 200 shuffles. A joint positive reading requires both the interaction and the lift-ratio checks.",
                    verdict=res["pooled"]["joint"]["readings"]["product"]["verdict"] if main else "see survey years",
                    basis=" ".join(notes), withheld="All registered fits are reported. People with fewer than two usable episodes supplied no within-person contrast. The arithmetic half mean has no independent interval." if main else "All four survey years are reported separately.",
                    headline=("pooled joint" if main else "2010 joint")+" / activity by company interaction")
    register(unit, target, spec, rows)


if __name__ == "__main__":
    from runners.drive.cards.week10_tus1 import UNITS
    for unit in UNITS:
        file_unit(unit)
    reports.build()
    reports.build(check=True)
