"""File the GEN1 robustness checks and the common-roster TRN2 matrix."""
import csv
import math
from tools.week10_file_block6 import (PUBLIC, STATE, gear, filehash, read, record,
                                      register, reports, row, save)


def game(unit):
    target, result = record(unit)
    halves = unit.startswith("HLF2")
    combined = unit.endswith("combined")
    question = ("Does the reward-history gain recur in both player halves?" if halves else
                "Does the reward-history gain survive the longer shuffle check?")
    question = question.replace("reward-history", "prediction-error") if not combined else question
    rows = []
    models = {"fixed":"Fixed rate", "selected_rate":"Training-selected rate", "two_rates":"Two rates"}
    for group, group_result in result["groups"].items():
        n = group_result["n_people"]
        assert set(group_result["bases"]) == set(models)
        for model, item in group_result["bases"].items():
            label = models[model] + (" / player half " + group if halves else " / all players")
            d = item["observed"]
            rows.append(row(label, d["diff"], n, d["lo"], d["hi"], kind="positive"))
            count = item["shuffles"]
            assert count["done"] == (200 if halves else 2000) and count["met"] == 0
            assert item["reading"] == "met"
            rows.append(row(label+" / shuffled passes", count["met"], n, kind="control", obs=count["done"]))
    assert sorted(result["groups"]) == (["0","1"] if halves else ["all"])
    register(unit, target, dict(question=question,
        prediction="Adding first and second differences increases held-out skill above the registered 0.002 margin with a positive interval.",
        sample="Two disjoint groups of 7,428 and 7,380 repeat players." if halves else "The original 14,808 repeat players.",
        source="Rutledge phone-game data, using the same players and repeat plays as GEN1.",
        method=("Split by a fixed hash of player ID. " if halves else "Repeat the parent estimates and extend the control to 2,000 shuffles. ")+
               ("Add first and second differences of reward histories to their levels." if combined else
                "Add first and second differences of the prediction-error history to its level.")+
               " Compare matched held-out ratings on all three baselines. Resample whole players and shuffle the difference columns together within each play.",
        verdict="met on all three bases",basis=("All three gains cleared the margin in both player groups. No shuffled copy met the rule." if halves else
             "All three estimates reproduced the parent. Zero of 2,000 shuffled copies met the rule for each baseline."),
        limit="The same game and players supplied the original finding. A repeat play provides twelve ratings, and changes are derived from the same reward histories.",
        withheld="All registered comparisons and control counts are included.",headline=rows[0]["quantity"]), rows)


def traits():
    unit = "TRN2-research"
    folder = gear.ROOT/unit
    terminal = read(folder/"COMPLETE.json")
    submission = read(folder/"SUBMITTED.json")
    review = STATE/"reviews"/(unit+".json")
    raw = folder/"gated-return/comparisons.csv"
    assert terminal["verified"] and terminal["unit"] == unit and terminal["review"] == filehash(review)
    assert terminal["aggregates"] == {raw.name:filehash(raw)}
    assert submission["entry"] == read(review)["r48"]["entry_sha256"] and read(folder/"EXIT.json")["code"] == 0
    with raw.open(newline="") as stream:
        cells = list(csv.DictReader(stream))
    assert [(int(c["cell"]),int(c["n"])) for c in cells] == [(i,868) for i in range(1,52)]
    traits = ["Openness", "Neuroticism", "Extraversion", "Agreeableness", "Conscientiousness"]
    needs = ["Competence", "Stress", "Respect", "Belonging", "Meaning"]
    head = "Proposed pairing rank among 120 assignments"
    rows = []
    for i,c in enumerate(cells):
        label = head if i==50 else ("Topic" if i<25 else "Direct")+" / "+traits[(i%25)//5]+" and "+needs[i%5]
        v,lo,hi,a,b = [float(c[k]) for k in ("estimate","lower","upper","rotation_lower","rotation_upper")]
        assert all(map(math.isfinite,(v,lo,hi,a,b))) and lo<=hi and a<=b
        rows.extend([row(label,v,868,lo,hi,obs=86800),
                     row(label+" / permutation band centre",(a+b)/2,868,a,b,"control",200)])
    target = PUBLIC/(unit+".json")
    save(target,dict(unit=unit, finished=terminal["at"], submitted=submission["at"],
                     terminal_sha256=filehash(folder/"COMPLETE.json"),review_sha256=filehash(review),
                     entry_sha256=submission["entry"],gated_table_sha256=filehash(raw),image=submission["image"],
                     form_released="fine",cells=51,people=868,cpu_seconds_charged=read(folder/"COST.json")["charged_cpu_seconds"]))
    register(unit,target,dict(question="How does the proposed pairing rank among all assignments of traits to needs?",
         prediction="The proposed five pairings should rank near the top. Rank one is highest.",
         source="PANDORA, Gjurković et al. (2021). Aggregate findings under the retained author terms.",
         sample="868 writers from TOP1, each with 100 comments on the same site.",
         method="Estimate all 25 trait–need rank correlations from held-out topic profiles, then the same 25 directly from marks. Rank the topic pairing among all 120 assignments. Resample whole writers 2,000 times and permute writer links 200 times.",
         verdict="descriptive rank",basis="The proposed assignment ranked 43rd of 120. The 95% whole-writer interval ran from 7th to 86th and the observed rank lay within the permutation band.",
         limit="The need variables are tag projections. Both routes use the same writers and texts, so their agreement cannot independently validate those tags.",
         withheld="The installed selector released all 51 cells. Only aggregate figures leave the seal.",headline=head),rows,True)


def main():
    for family in ("HLF2","NUL11"):
        for kind in ("combined","direct"):
            game(f"{family}-GEN1-{kind}")
    traits()
    reports.build()
    reports.build(check=True)


if __name__ == "__main__":
    main()
