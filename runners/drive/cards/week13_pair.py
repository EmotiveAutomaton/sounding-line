"""DESIGN CHECK · simultaneous control, LESSONS §3–5 and CONTROLS §1.
Shared shifts cancel under equal timing and scale. Only a focal decay should
remain. Mismatch can create a false positive. Hold at 21 false calls, below
160 useful recoveries or on reversal. Strict at 180. Broken checks stop.
"""
from pathlib import Path
from time import perf_counter
import numpy as np
from scipy.stats import binomtest
from . import week13 as w, week13_tail as tail, week13_learn as parent

T = parent.LAGS
LEVELS = (.025, .05, .10)
MODES = ('alone', 'matched', 'attenuated', 'late')


def inputs(u):
    return {p: None for p in (w.DESIGN/'PAIRED_CLOCK.md', w.DESIGN/'TAIL_CLOCK.md',
                              Path(tail.__file__), Path(parent.__file__))}


def weight():
    x = np.column_stack([np.ones(len(T)), T])
    s = tail.pulse(T, 0)
    residual = s - x @ np.linalg.lstsq(x, s, rcond=None)[0]
    return residual / np.linalg.norm(residual)


def shift(t, arm):
    if arm == 'stable' or arm in LEVELS:
        return np.zeros_like(t)
    if arm == 'ramp':
        return .10*np.clip((t+1)/3, 0, 1)
    if arm == 'plateau':
        return .10*((t >= -1) & (t <= 4))
    return .10*(t >= arm)


def score(first, second, arm):
    s = shift(T, arm)
    v = weight()
    return dict(alone=first @ v, matched=(first-second-s) @ v,
                attenuated=(first-second-.8*s) @ v, late=(first-second-shift(T-1, arm)) @ v)


def fixture(u):
    v = weight()
    y = shift(T, 0)[None, :]
    a = score(y, np.zeros_like(y), 0)
    w.require(abs(a['matched'][0]) < 1e-12 and a['alone'][0] > 0, 'Shared shift')
    w.require(abs(a['attenuated'][0]-.2*a['alone'][0]) < 1e-12, 'Scale')
    w.require(abs(a['late'][0]-.10*v[4]) < 1e-12, 'Timing')
    w.require(abs(v.sum()) < 1e-12 and abs(v @ T) < 1e-12 and v @ tail.pulse(T, 0) > 0, 'Sign')
    return dict(shared=True, scale=True, lag=True, drift=True)


def run(u, directory):
    rows, sizes, intervals, layouts, findings = [], {}, {}, [], []
    rivals = ('stable', 'ramp', 'plateau', -2, -1, 0, 1, 2)
    for n in (300, 1678):
        def sample(arm, stage, k=200):
            a, b = [tail.noise(u, n, .75, 0., T, [arm, channel], stage, k) for channel in (1, 2)]
            first = a + shift(T, arm)
            if arm in LEVELS:
                first += arm*tail.pulse(T, 0)
                w.require(np.max(abs(first[:, 4]-a[:, 4]-arm)) < 1e-12, 'Oracle scale')
            scores = score(first, b, arm)
            twin = score(first.copy(), b.copy(), arm)
            w.require(all(np.array_equal(twin[m], scores[m]) for m in MODES), 'Identical twin')
            return scores

        pilots = {}
        for arm in rivals+LEVELS:
            start = perf_counter()
            sample(arm, 'pilot', 20)
            pilots[str(arm)] = perf_counter()-start
        bounds = {m: float(np.quantile(a, .95, method='higher'))
                  for m, a in sample('stable', 'calibration').items()}
        w.require(len({bounds[m] for m in MODES[1:]}) == 1, 'Unequal stable pairs')
        counts = {m: {} for m in MODES}
        def audit(arm, stage):
            for m, scores in sample(arm, stage).items():
                hits = int((scores > bounds[m]).sum())
                if stage == 'audit':
                    counts[m][arm] = hits
                kind = f'jump {arm:+d}' if isinstance(arm, int) else str(arm)
                label = f'{n} {m} {stage} {kind}'
                rows.append([label, hits, 'sets'])
                sizes[label] = 200
                intervals[label] = [float(a*200) for a in binomtest(hits, 200).proportion_ci()]
        for arm in rivals+LEVELS:
            audit(arm, 'audit')
        repeat = False
        for m, count in counts.items():
            x = np.array([count[a] for a in LEVELS])
            se = np.sqrt(x*(1-x/200))
            reverse = bool(np.any(np.diff(x) < -2*np.hypot(se[1:], se[:-1])))
            repeat |= reverse
            failed = [str(k) for k in rivals if count[k] > 20]
            ok = not failed and not reverse
            layouts.append(dict(people=n, method=m, threshold=bounds[m], failed=failed,
                                pilot_seconds=pilots, reversal=reverse, ordinary=bool(ok and x[1]>=160),
                                strict=bool(ok and x[1]>=180)))
            findings.append(f"{n} {m} recovered {x[1]}/200 at .05. Worst rival {max(count[k] for k in rivals)}/200. "
                            f"Failed rivals (numbers are jump days) {', '.join(failed) or 'none'}. Reversal {reverse}.")
        if repeat:
            for amp in LEVELS:
                audit(amp, 'repeat')
    headline = 'Matched layouts meeting all requirements'
    rows.insert(0, [headline, sum(c['ordinary'] for c in layouts if c['method']=='matched'), 'layouts'])
    sizes[headline] = 2
    return w.report('Can a simultaneous comparison measure preserve a short response while cancelling permanent changes?',
        'Generated 13-day windows for 300 and 1,678 people at 75% observation. Two independent noise streams.',
        'Match a signed decay after removing level and trend. Compare one measure with subtraction of a matched, '
        '20% attenuated or one-day-late disturbance. Exclude 20 pilot sets per arm. Use the higher 95th percentile '
        'of 200 independent stable sets and 200 fresh sets per arm with exact 95% binomial bounds in counts. '
        'Require at most 20 false calls per rival, rising recovery and 160 hits at .05, strict at 180.',
        rows, 'An equally timed comparison free of the focal signal is assumed. A reporting artifact unique to the '
        'first measure can look identical to a response. This synthetic check does not establish a human mechanism.',
        headline=headline, sizes=sizes, intervals=intervals, layouts=layouts, basis=' '.join(findings),
        rival='a common disturbance measured on a different clock')
