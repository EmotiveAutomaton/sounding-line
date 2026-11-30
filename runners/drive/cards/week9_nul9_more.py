"""The Week 9 shuffle controls for the status diaries and need-support episodes.

DESIGN CHECK. Preserve both feelings on the same occasion, their missing
positions and the diary person's roster. Across independent people, permute
whole episode score vectors. Compare the unshuffled estimates with the parent
before counting a single null draw. Every returned share is descriptive.
"""
from collections import Counter
from pathlib import Path

import numpy as np
import pandas as pd

from . import week9_diaries as diary, week9_local as local, week9_nky2 as episode

PARENTS = {
    "NUL9-FAD1-diary-0056": "FAD1-diary-0056",
    "NUL9-FAD1-diary-0057": "FAD1-diary-0057",
    "NUL9-NKY2-episodes": episode.STUDY,
}


def design(unit):
    parent = PARENTS[unit]
    if parent == episode.STUDY:
        info = episode.design(parent)
        module = episode
        extra = [Path(episode.source.__file__)]
    else:
        info = diary.design("FAD1", parent)
        module = diary
        extra = [Path(diary.clocks.__file__)]
    files = [*info["inputs"], *extra, Path(module.__file__), Path(__file__)]
    return local.design("NUL9", info["source"], files, info["expected"], 24000, info["peak"], [parent])


def exchange_groups(values, people):
    # Equal observation masks retain the outcome support at every position.
    keys = pd.DataFrame(np.isfinite(values))
    keys["person"] = people
    return list(keys.groupby(list(keys), sort=False).indices.values())


def shuffle(values, groups, rng):
    result = values.copy()
    for idx in groups:
        result[idx] = values[rng.permutation(idx)]
    return result


def fixture():
    y = np.array([[1., 8.], [2., 9.], [3., np.nan], [5., 12.], [6., 13.]])
    people = np.array([1, 1, 1, 2, 2])
    moved = shuffle(y, exchange_groups(y, people), np.random.default_rng(39))
    np.testing.assert_array_equal(np.isfinite(y), np.isfinite(moved))
    for person in (1, 2):
        np.testing.assert_array_equal(np.sort(y[people == person], axis=0),
                                     np.sort(moved[people == person], axis=0))
    np.testing.assert_allclose(moved[:, 1] - moved[:, 0], y[:, 1] - y[:, 0], equal_nan=True)
    return "joint outcome permutation preserves person, co-occurrence, and missing positions"


def status_arrays(member, previous):
    f, support, counts = diary.prompts(member)
    people = pd.factorize(f.id)[0]
    y = f[["int_ashamed", "int_proud"]].to_numpy()
    events = {key: f[key].to_numpy() for key in ("beh_criticism", "status_upstaged")}
    admired = f.status_admired.to_numpy()
    orders = {key: np.cumsum(np.where(ok, 1, 4)) for key, ok in
              [("all", f.gap.notna()), ("short", f.gap.le(support["cap_minutes"]))]}
    op = local.bundle.operator("tworates")

    def evaluate(values, verify=False):
        decisions = {}
        for key, event in events.items():
            directions, readings = [], []
            for rule, order in orders.items():
                table = op.run(values[:, 0], event, values[:, 1], admired, people, order, scale_min=1, seed=39)
                reading = op.verdict(table, "a_fades_slower_floorguard")["verdict"]
                if verify:
                    ref = previous[rule + "_" + key]
                    for stat in ("diff_rho", "diff_rho_lo", "diff_rho_hi"):
                        np.testing.assert_allclose(table[stat], ref["table"][stat], rtol=1e-10, atol=1e-12)
                    assert reading == ref["reading"]["verdict"]
                directions.append((np.sign(table["diff_rho"]), table["diff_rho_lo"] > 0 or table["diff_rho_hi"] < 0))
                readings.append(reading)
            decisions[key] = readings[0] if directions[0] == directions[1] else "undecided"
            if verify:
                assert decisions[key] == previous[key + "_reading"]
        return decisions
    return y, exchange_groups(y, people), counts, evaluate


def episode_arrays(previous):
    f, counts = episode.source.episodes()
    # One score vector per person. Shuffle the need profile as a unit across people.
    needs = np.column_stack([f[[f"{n}f{i}" for i in range(1, 4)]].mean(axis=1, skipna=False) for n in "rac"])
    mood = np.column_stack([f[["depressed", "unhappy"]].mean(axis=1, skipna=False), f.worried,
                            f[["angry", "frustrated"]].mean(axis=1, skipna=False)])
    study = f.study.eq("2b").to_numpy()[:, None].astype(float)
    pairs = [(0, 0), (1, 2)]
    op = local.bundle.operator("own_cross")

    def evaluate(values, verify=False):
        table = op.run(values, mood, pairs, np.arange(len(f)), covariates=study, B=2000, seed=39)
        decisions = {}
        for i, (pair, name) in enumerate(zip(pairs, ["relatedness_depressed", "autonomy_angry"], strict=True)):
            decision = op.verdict(table, pair, "above")["verdict"]
            if verify:
                ref = previous["f"]
                assert ref["decisions"][i]["verdict"] == decision
                for stat in ("own", "own_lo", "own_hi", "margin_row_lo", "margin_row_hi"):
                    np.testing.assert_allclose(table["pairs"][i][stat], ref["table"]["pairs"][i][stat],
                                               rtol=1e-10, atol=1e-12)
            decisions[name] = decision
        return decisions
    return needs, exchange_groups(needs, np.zeros(len(f), dtype=int)), counts, evaluate


def run(unit, directory, mode):
    parent = PARENTS[unit]
    previous = local.read(local.bundle.gear.ROOT / parent / "execute_SUMMARY.json")["readings"]
    if parent == episode.STUDY:
        values, groups, counts, evaluate = episode_arrays(previous)
    else:
        values, groups, counts, evaluate = status_arrays(parent[-4:], previous)
    original = evaluate(values, verify=True)
    tally = {key: Counter() for key in original}
    rng = np.random.default_rng(20261129)
    for _ in range(200):
        for key, decision in evaluate(shuffle(values, groups, rng)).items():
            tally[key][decision] += 1
    shares = {key: c["met"] / 200 for key, c in tally.items()}
    local.summary(directory, mode, dict(counts, shuffles=200), dict(unshuffled=original),
                  dict(verdict_counts=tally, met_share=shares, flagged={k: v > .10 for k, v in shares.items()}))
