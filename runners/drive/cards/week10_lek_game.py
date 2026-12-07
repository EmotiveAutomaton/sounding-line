"""Profile one common fading rate on SET3's signed surprises and actual play prefixes.

DESIGN CHECK (2026-12-06). Lessons read: held-out prediction and known-answer
controls in LESSONS sections 3 to 5. Under the null, a stable player mean can
predict ratings while a fitted drive gains nothing on the held-out plays.
Under the alternative, an implanted fading rate yields the lowest held-out
error at the planted grid value, including at either endpoint.
Failure direction: a lower bound above zero can falsely suggest predictive gain
when the held-out play has leaked into the training fit. This is upward bias from leakage
of a test rating. Reusing carry across a play boundary
could make an interior rate appear predictive. Test plants at 0, 0.5 and 1.
Verdict bands per arm, exhaustive: no opposing play or rank support is void.
An interval wholly inside (0.05, 0.95) describes an interior optimum. Other
intervals admit an endpoint region. A strong floor pile-up limits inference.
Reset carry at every play. Hold out entire odd or even plays of
each player and fit her base and dial on the opposing plays. A stable rating
level alone can appear predictable. Compare each rate with the training mean
on the identical held-out ratings. The one-play prefix cannot supply two folds.
A common rate for gains and losses is a narrower reading than two free rates.
A strong floor pile-up leaves this plain continuous profile descriptive only.
"""
from pathlib import Path

import numpy as np

from runners.stage14.common import atomic, filehash, read
from . import week9_set3 as parent

UNIT = "LEK1-game"
GRID = np.linspace(0, 1, 11)


def design(unit):
    if unit != UNIT:
        raise ValueError(unit)
    spec = parent.design("SET3-game-actual-prefixes-FM")
    return spec | dict(inputs=[*spec["inputs"], Path(parent.__file__)],
                       operations=["execute"], cap=20000, peak=3.0)


def loss_grid(op, ratings, surprise):
    """Input arrays are player by consecutive real play by rating."""
    people, plays, ticks = ratings.shape
    reset = np.zeros((people * plays, ticks), dtype=bool)
    reset[:, 0] = True
    x = surprise.reshape(people * plays, ticks, 1)
    y = ratings.reshape(people, -1)
    losses = np.zeros((people, len(GRID)))
    baseline = np.zeros(people)
    valid = np.ones(people, dtype=bool)
    parity = np.repeat(np.arange(plays) % 2, ticks)
    for i, rate in enumerate(GRID):
        drive = op._carry_fixed(x, reset, rate, rate).reshape(people, -1)
        features = np.stack((np.ones_like(drive), drive), axis=2)
        for fold in (0, 1):
            train = parity == fold
            coef, _, _, _, usable, _ = op._ols_person(
                y[:, train], np.ones_like(y[:, train], dtype=bool), features[:, train])
            valid &= usable
            prediction = np.einsum("ntp,np->nt", features[:, ~train], coef)
            losses[:, i] += ((y[:, ~train] - prediction) ** 2).sum(axis=1)
            if i == 0:
                baseline += ((y[:, ~train] - y[:, train].mean(axis=1)[:, None]) ** 2).sum(axis=1)
    return losses[valid], baseline[valid]


def summarize(loss, baseline, seed=41):
    people = len(baseline)
    if people < 2 or baseline.sum() <= 0:
        return dict(void=True, contributing=people, reason="Insufficient common held-out support")
    skill = 1 - loss.sum(axis=0) / baseline.sum()
    best = np.flatnonzero(np.isclose(skill, skill.max(), rtol=0, atol=1e-12))
    rng = np.random.default_rng(seed)
    profiles, lower_best, upper_best = [], [], []
    for _ in range(2000):
        pick = rng.integers(0, people, size=people)
        den = baseline[pick].sum()
        if den <= 0:
            continue
        profile = 1 - loss[pick].sum(axis=0) / den
        tied = np.flatnonzero(np.isclose(profile, profile.max(), rtol=0, atol=1e-12))
        profiles.append(profile)
        lower_best.append(GRID[tied[0]])
        upper_best.append(GRID[tied[-1]])
    ci = np.quantile(profiles, [.025, .975], axis=0)
    return dict(void=False, contributing=people, valid_draws=len(profiles),
                best_grid=GRID[best].tolist(),
                best_interval=[float(np.quantile(lower_best, .025, method="lower")),
                               float(np.quantile(upper_best, .975, method="higher"))],
                profile=[dict(rate=float(r), skill=float(s), lo=float(lo), hi=float(hi))
                         for r, s, lo, hi in zip(GRID, skill, *ci)])


def fixture():
    op = parent.local.bundle.operator("settings_inv")
    rng = np.random.default_rng(41)
    x = rng.normal(size=(12, 4, 12))
    for rate in (0., .5, 1.):
        drive = x.copy()
        for t in range(1, 12):
            drive[:, :, t] += rate * drive[:, :, t-1]
        y = 45 + np.arange(12)[:, None, None] + 3 * drive
        loss, base = loss_grid(op, y, x)
        got = summarize(loss, base)
        assert got["best_grid"] == [rate] and got["best_interval"] == [rate, rate]
    lost, base = loss_grid(op, y, np.zeros_like(x))
    assert summarize(lost, base)["void"]
    return dict(held_out_plays=True, reset_every_play=True, endpoints_and_midpoint=True,
                rank_deficient_fold_excluded_from_every_rate=True)


def run(unit, directory, mode):
    if unit != UNIT or mode != "execute":
        raise ValueError((unit, mode))
    op = parent.local.bundle.operator("settings_inv")
    plays, who, attempts, counts = parent.game.source()
    y, delta = parent.game.increments(plays)
    control = parent.game.control(y, delta)
    scale = delta.std()
    if not scale > 0 or not np.isfinite(delta).all():
        raise ValueError("Invalid signed surprise input")
    panels = {}
    for k in (1, 2, 4):
        mask = parent.prefixes(who, attempts, k)
        idx = np.flatnonzero(mask)
        idx = idx[np.lexsort((attempts[idx], who[idx]))]
        order = attempts[idx].reshape(-1, k)
        identities = who[idx].reshape(-1, k)
        if not (np.all(order == np.arange(1, k+1)) and np.all(identities == identities[:, :1])):
            raise ValueError("Missing or duplicate play in prefix")
        ratings = y[idx].reshape(-1, k, 12)
        floor = float((ratings == 0).mean())
        result = dict(void=True, reason="One play has no opposing held-out play", contributing=0)
        if k > 1:
            loss, base = loss_grid(op, ratings, (delta[idx]/scale).reshape(ratings.shape))
            result = summarize(loss, base)
        result.update(players=len(identities), plays=len(idx), ratings=int(ratings.size),
                      floor_share=floor, floor_limited=floor > .2)
        panels[str(k)] = result
    atomic(directory/"execute_SUMMARY.json", dict(unit=unit, panels=panels,
           surprise_control=control, roster=counts, common_rate=True,
           interpretation="A predictive profile for a shared fading rate. It does not identify a personal leak or distinguish carry from smoothing."))


def check(unit, directory):
    path = directory/"execute_SUMMARY.json"
    data = read(path)
    if data["unit"] != UNIT or set(data["panels"]) != {"1", "2", "4"} or not data["panels"]["1"]["void"]:
        raise ValueError("Incomplete prefix profile")
    for k in ("2", "4"):
        panel = data["panels"][k]
        if not panel["void"] and (len(panel["profile"]) != len(GRID) or panel["valid_draws"] < 1):
            raise ValueError("Incomplete fading-rate grid")
    return {path.name: filehash(path)}
