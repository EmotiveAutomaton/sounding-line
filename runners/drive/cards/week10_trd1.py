"""TRD1 direct comparison on matched EMOTIONS baseline and diary ratings.

DESIGN CHECK (2026-12-07). Lessons read: LESSONS sections 2 and 3 on source
joins, scale direction, and known-answer tests.
Gates, null/alternative/direction: under the null the designated association
does not exceed its alternatives beyond the writer-permutation band. Under
the alternative the planted pairings exceed their competitors in all four
rows. Failure direction: reversing a trait twice can reverse the intended
contrast; an incorrect person link can attenuate it. Check the source key,
item polarity and baseline support before fitting the diary.
Verdict bands per arm, exhaustive: void for missing support or failed shuffle
control; descriptive under 100 people; met above the band with a positive
interval; otherwise undecided in the absence of a diary-specific miss margin.
"""
from pathlib import Path

import numpy as np
import pandas as pd

from runners.stage14.common import atomic, filehash, read
from . import week10_bundle as bundle

DOMAINS = {
    "Openness": (5, -10, 15, -20, 25, -30),
    "Extraversion": (-1, 6, 11, 16, -21, -26),
    "Agreeableness": (2, -7, 12, -17, 22, -27),
    "Neuroticism": (4, 9, -14, -19, -24, 29),
    "Conscientiousness": (-3, -8, 13, 18, 23, -28),
}
NEEDS = ("Competence", "Respect", "Belonging", "Stress")
PAIRED = list(DOMAINS)[:4]
WORRIES = ["worry_" + item for item in (
    "ownhealth", "ownsoclife", "ownstudies", "healthsystem", "soclife", "economy",
    "cullife", "parentshealth", "grandparentshealth", "siblingshealth", "childrenhealth",
    "partnerhealth", "friendshealth", "peoplehealth")]
RATINGS = ["int_success", "occup_success", "status_admired", "status_respected",
           "status_criticised", "status_ignored", "int_lonely", "occup_lonely",
           "int_anxious", *WORRIES]
BASELINE = ["bfi2s_" + str(i) for i in range(1, 31)]
GEAR = bundle.gear
PRIOR = GEAR.ROOT.parent / "drive-week7-20261122/TRX1-status-0057-heal2-20261123"
NOTE = GEAR.AUTHORITY.parent / "TRD1_BINDING.md"
CODEBOOK = "Codebook_EMOTIONS_Study2_Wave1.pdf"
CODEBOOK_HASH = "09f26c94225083f7c2c2f846e64b4128ba90bcfff49ff7e26a61fb09900c063a"


def sources():
    pins = read(PRIOR / "LOCAL_REVIEW.json")["pins"]
    baseline, = [Path(p) for p in pins if "BothWaves_Traitdata" in p]
    diary, = [Path(p) for p in pins if p.endswith("0057_ryvkina_ts.tsv")]
    return baseline, diary, {p: pins[str(p)] for p in (baseline, diary)}


def design(unit):
    if unit != "TRD1-levels-routing1":
        raise ValueError("Unregistered TRD1 unit")
    baseline, diary, pins = sources()
    pins[baseline.parent / CODEBOOK] = CODEBOOK_HASH
    operator_files = bundle.materialize()
    for name in ("op_trait_need.py", "op_topics.py"):
        path = bundle.BASE / "ops" / name
        pins[path] = operator_files[path]
    return dict(inputs=[*pins, NOTE, PRIOR / "LOCAL_REVIEW.json", Path(bundle.__file__)],
                expected=pins, operations=["execute"], peak=10., cap=24000,
                source="EMOTIONS Study 2 baseline BFI-2-S and openESM 0057 interaction ratings")


def bounded(frame, cols, top):
    x = frame[cols].apply(pd.to_numeric, errors="raise")
    if (x.notna() & ~x.isin(range(1, top + 1))).any().any():
        raise ValueError("Stored rating outside the provider key")
    return x


def traits(frame):
    if not frame.index.is_unique or frame.index.hasnans:
        raise ValueError("Ambiguous baseline key")
    x = bounded(frame, BASELINE, 5)
    scored = {}
    for domain, items in DOMAINS.items():
        cols = []
        for num in items:
            item = x["bfi2s_" + str(abs(num))]
            cols.append(6 - item if num < 0 else item)
        scored[domain] = pd.concat(cols, axis=1).mean(axis=1, skipna=False)
    return pd.DataFrame(scored, index=frame.index)


def marks(frame):
    x = bounded(frame, RATINGS, 6)
    ctx = pd.to_numeric(frame["interaction"], errors="raise")
    if not ctx.dropna().isin([1, 2]).all():
        raise ValueError("Unknown interaction code")
    return pd.DataFrame({
        "Competence": x.int_success.where(ctx.eq(1), x.occup_success).where(ctx.notna()),
        "Respect": ((x.status_admired + x.status_respected - x.status_criticised - x.status_ignored) / 2).where(ctx.eq(1)),
        "Belonging": 7 - x.int_lonely.where(ctx.eq(1), x.occup_lonely).where(ctx.notna()),
        "Stress": (x.int_anxious.where(ctx.eq(1)) + x[WORRIES].mean(axis=1)) / 2,
    })


def fixture():
    assert sorted(abs(i) for ns in DOMAINS.values() for i in ns) == list(range(1, 31))
    raw = pd.DataFrame(3., index=["a", "b"], columns=BASELINE)
    for ns in DOMAINS.values():
        for i in ns:
            raw.loc["a", "bfi2s_" + str(abs(i))] = 1 if i < 0 else 5
    raw.loc["b", "bfi2s_1"] = np.nan
    score = traits(raw)
    assert score.loc["a"].eq(5).all() and pd.isna(score.loc["b", "Extraversion"])
    assert score.loc["b", "Openness"] == 3
    frame = pd.DataFrame(3., index=range(3), columns=RATINGS)
    frame["interaction"] = [1, 2, 1]
    frame.loc[0, ["int_success", "status_admired", "status_respected", "int_anxious"]] = 5
    frame.loc[0, "int_lonely"] = 1
    frame.loc[2, WORRIES] = np.nan
    checked = marks(frame)
    assert checked.loc[0].tolist() == [5, 2, 6, 4]
    assert pd.isna(checked.loc[1, "Respect"]) and pd.isna(checked.loc[2, "Stress"])
    try:
        marks(frame.assign(interaction=0))
    except ValueError:
        pass
    else:
        raise ValueError("Undocumented routing value accepted")
    op = bundle.operator("trait_need")
    rng = np.random.default_rng(435)
    planted = rng.normal(size=(64, 4))
    marks_toy = np.repeat(planted, 4, axis=0) + rng.normal(scale=.03, size=(256, 4))
    fit = op.run(marks_toy, np.repeat(np.arange(64), 4), planted, marks=marks_toy,
                 pairing=(0, 1, 2, 3), k=8, direct=True, B=20, n_perm=8, n_shuffle=2, seed=41)
    assert min(fit["direct"]["contrast"]) > .5 and fit["direct"]["n"] == [64]*4
    extra = unpaired(op, np.asarray(fit["direct"]["shares"]), planted[:, 0])
    assert len(extra["cells"]) == 4 and extra["cells"][0]["interval"][0] > .9
    return dict(all_30_items=True, reversal_and_missing=True, branches_and_missing_worry=True,
                recovered_four_planted_pairs=True)


def unpaired(op, means, c):
    present = np.isfinite(c)
    n = int(present.sum())
    if n < 10:
        return dict(people=n, cells=[])
    values = c[present, None]
    picks = np.random.default_rng([41, 2]).integers(0, n, size=(2000, n))
    weights = np.bincount((picks + n*np.arange(2000)[:, None]).ravel(),
                          minlength=2000*n).reshape(2000, n).astype(float)
    cells = op._Cells(means[present], weights)
    estimates = cells.point(values)[0]
    draws = cells.boot(values)[:, 0]
    return dict(people=n, cells=[
        dict(need=need, estimate=op._f(estimates[j]), interval=list(op._pi(draws[:, j])))
        for j, need in enumerate(NEEDS)])


def run(unit, directory, mode):
    if unit != "TRD1-levels-routing1" or mode != "execute":
        raise ValueError("Unregistered TRD1 operation")
    base, diary, _ = sources()
    static = pd.read_csv(base, usecols=["id_for_merging", *BASELINE],
                         dtype={"id_for_merging": str}).set_index("id_for_merging")
    trait = traits(static)
    prompts = pd.read_csv(diary, sep="\t", usecols=["id", "interaction", *RATINGS],
                          dtype={"id": str}, low_memory=False)
    if prompts.id.isna().any():
        raise ValueError("Missing diary person key")
    ids = pd.Index(prompts.id.unique())
    if not ids.isin(trait.index).all() or trait.reindex(ids).Neuroticism.count() != 1647:
        raise ValueError("Baseline overlap or complete-score count differs from the verified TRX1 binding")
    levels = marks(prompts)
    use = levels.notna().all(axis=1) & prompts.id.isin(trait[PAIRED].dropna().index)
    ids_int, roster = pd.factorize(prompts.loc[use, "id"], sort=True)
    x = levels.loc[use].to_numpy(dtype=float)
    scores = trait.loc[roster]
    result = dict(unit=unit, diary_people=len(ids), diary_prompts=len(prompts),
                  complete_prompt_people=int(prompts.loc[levels.notna().all(axis=1), "id"].nunique()),
                  complete_paired_scores=int(trait.reindex(ids)[PAIRED].dropna().shape[0]),
                  people=len(roster), complete_prompts=len(x), traits=PAIRED, needs=list(NEEDS))
    if len(roster) < 10:
        result.update(void=True, reason="Fewer than ten people have the linked trait scores and complete prompt ratings")
    else:
        op = bundle.operator("trait_need")
        fit = op.run(x, ids_int, scores[PAIRED].to_numpy(), marks=x, pairing=(0, 1, 2, 3),
                     direct=True, k=8, B=2000, n_perm=200, n_shuffle=200, seed=41,
                     trait_names=PAIRED, need_names=NEEDS)
        direct = fit["direct"]
        if direct is None:
            raise ValueError("Direct route missing")
        direct_input = dict(fit, void=min(direct["n"]) < 10)
        decisions = {k:op.verdict(direct_input, k, route="direct") for k in ["diagonal", *["pair_"+str(i) for i in range(4)]]}
        if len(roster) < 100:
            for decision in decisions.values():
                if decision["verdict"] != "void":
                    decision.update(verdict="descriptive", reason="Fewer than 100 contributing people")
        result.update(void=direct_input["void"], reason="Insufficient direct support" if direct_input["void"] else "",
                      decisions=decisions, contrasts=direct["release5"], cells=direct["release25"],
                      diagonal={k:direct[k] for k in ("contrast_all","contrast_all_lo","contrast_all_hi","contrast_all_band_lo","contrast_all_band_hi")},
                      shuffles=direct["shuffles"], conscientiousness=unpaired(op,np.asarray(direct["shares"]),scores.Conscientiousness.to_numpy()))
    atomic(directory / "execute_SUMMARY.json", result)


def check(unit, directory):
    path = directory / "execute_SUMMARY.json"
    record = read(path)
    if record["unit"] != unit or record["people"] > record["diary_people"]:
        raise ValueError("Inconsistent source support")
    if not record["void"] and (len(record["cells"]) != 16 or len(record["contrasts"]) != 4):
        raise ValueError("Incomplete direct comparison")
    return {path.name:filehash(path)}
