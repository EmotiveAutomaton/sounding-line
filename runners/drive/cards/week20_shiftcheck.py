"""Independent replay of the registered item-mix perturbation.
DESIGN CHECK (2026-12-30)
Lessons read: LESSONS §§2–5 and CONTROLS §6.
Gates, null/alternative/direction:
Under the null, item and group imbalance can inflate false positives.
A null count above ten or planted recovery below 170 at .25 holds the arm.
Under the alternative, saturation can suppress recovery of a planted shift.
Off-center item mixtures can inflate the rate of false positives in
the fixed-reference rival even when the effect about the mean is zero.
A slope about a fixed external reference can mimic a response bias when
items are off center. Test both reference points. No selected arm.
Verdict bands per arm, exhaustive:
Invalidity or any replay mismatch holds the diagnostic. Excess null calls,
insufficient or nonmonotone recovery holds detection. Rival excess denies
specificity. All banks must pass for robustness within this simulation.
"""
import numpy as np
from . import week20_paircheck as second
from .week20_source import need


def generate(replay, index):
    rng = np.random.default_rng([20261230, 730, index])
    eps = rng.standard_normal(len(replay.b))
    raw = rng.standard_normal(int(replay.b.max()) + 1)[replay.b]
    offset = .8 * rng.standard_normal(replay.ng)[replay.c]
    rat = rng.standard_normal(replay.n)[replay.r]
    signs = np.random.default_rng([20261230, 730, index, 499]).choice(
        [-1., 1.], size=(replay.ng, 499))
    out = np.empty((3, 8, 4))
    for j in range(3):
        base = eps + .65 * (raw + (j - 1))
        group = base + offset
        worlds = [base, group, group + .15*rat, group + .25*rat, group + .4*rat,
                  group, group + .25*raw*rat, group + .25*(raw + (j - 1))*rat]
        for k, latent in enumerate(worlds):
            threshold = .3 * np.exp(rat * .25) if k == 5 else .3
            y = (latent >= threshold).astype(float) - (latent <= -threshold)
            out[j, k] = replay.statistic(replay.kernel(y, 0), signs)
    need(np.array_equal(out[1, 6], out[1, 7]), 'Centered slope')
    return out


def build():
    state = second.Replay(*second.graph())
    need(state.total == 44538410 and int(state.present.sum()) == 71913,
         'Coverage')
    return state


def tally(data):
    # Reconstruct decisions from numeric outputs and apply both specificity rules.
    need(data.shape == (200, 3, 8, 4), 'Missing reference')
    selected = (data[..., 0] > 1.96 * data[..., 1]) & (data[..., 2] <= .05)
    need(np.array_equal(data[..., 3] == 1, selected), 'Changed decision')
    calls = selected.sum(axis=0)
    out = {}
    for j, row in enumerate(calls.tolist()):
        a, b, lo, mid, hi, width, dev, fixed = row
        bad = (data[:, j, :, 3] < 0).sum(axis=0).tolist()
        ok = not any(bad) and max(a, b) <= 10 and a+b <= 18 and lo <= mid <= hi and mid >= 170
        def spec(x):
            return ok and max(width, x) <= 10 and width+x <= 18
        out[str(j-1)] = dict(calls=row, invalid=bad, detection=ok,
                             centered=spec(dev), fixed=spec(fixed))
    return out
