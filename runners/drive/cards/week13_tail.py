"""Exploratory signed response contrasts. Generated observations only.

DESIGN CHECK (December 19). LESSONS sections 2–5 and CONTROLS section 1.
Null: stable, ramp and uncertain permanent shifts should not look transient.
Alternative: a signed three-day decay remains after removing step directions.
A delayed jump or short plateau can create a false positive. Excess removal
can hide a real decay. Hold on >20/200 per rival, <160 useful recoveries or
a material reversal. Report >=180 separately. Stop on broken known answers.
No causal or human classification, including on a clean synthetic layout.
"""
from pathlib import Path
from time import perf_counter

import numpy as np
from scipy.stats import binomtest

from . import week13 as w, week13_learn as parent


def inputs(u):
    return {w.DESIGN/'TAIL_CLOCK.md': None, Path(parent.__file__): None}


def pulse(t, onset):
    return np.where(t >= onset, np.exp(-(t-onset)/3), 0.)


def contrast(t, radius):
    x = np.column_stack([np.ones(len(t)), t] +
                        [t >= i for i in range(-radius, radius+1)])
    target = pulse(t, 0)
    beta, _, rank, _ = np.linalg.lstsq(x, target, rcond=None)
    residual = target - x @ beta
    scale = np.linalg.norm(residual)
    w.require(rank == x.shape[1] and scale > 1e-8, 'Unidentified contrast')
    return residual / scale


def fixture(u):
    t = parent.LAGS if u == 'LEARN-tail' else np.arange(-8., 20.)
    for radius in ([2] if u == 'LEARN-tail' else [2, 4]):
        v = contrast(t, radius)
        w.require(abs(v.sum()) < 1e-10 and abs(v @ t) < 1e-10, 'Trend leak')
        for step in range(-radius, radius+1):
            w.require(abs(v @ (t >= step)) < 1e-10, 'Step leak')
        # Independently fit the same slope and two levels on retained days.
        keep = (t < -radius) | (t >= radius)
        z = np.column_stack([np.ones(keep.sum()), t[keep], t[keep] >= radius])
        h = pulse(t[keep], 0)
        r = h - z @ np.linalg.solve(z.T @ z, z.T @ h)
        w.require(np.allclose(v[keep], r/np.linalg.norm(r), atol=1e-10, rtol=0)
                  and max(abs(v[~keep])) < 1e-10, 'Retained-day check')
        w.require(v @ pulse(t, 0) > 0 and v @ -pulse(t, 0) < 0, 'Reversed sign')
    return dict(days=len(t), projected=True, independent_fit=True, signed=True)


def noise(u, n, coverage, rho, t, arm, stage, k):
    g = w.rng(u, n, coverage, rho, arm, stage)
    counts = g.binomial(n, coverage, (k, len(t)))
    w.require(counts.min() > 0, 'Empty day')
    e = g.standard_normal(counts.shape)
    if rho:
        for i in range(1, len(t)):
            e[:, i] = rho*e[:, i-1] + np.sqrt(1-rho**2)*e[:, i]
    y = .16*e/np.sqrt(counts)
    scale = np.sqrt(n*coverage*44)
    y += .16*g.normal(size=(k, 1))/scale
    y += .035*g.normal(size=(k, 1))*np.sin((t+4)*np.pi/6)/scale
    return y


def audit(u, n, coverage, rho, rows, sizes, intervals):
    short = u == 'LEARN-tail'
    t = parent.LAGS if short else np.arange(-8., 20.)
    span = 2 if short else 5
    onsets = [0] if short else [-2, 0, 2]
    levels = [.025, .05, .10]
    signals = {'stable': np.zeros_like(t), 'ramp': .10*np.clip((t+1)/3, 0, 1)}
    if not short:
        signals.update(trend=.005*t, plateau=.10*((t >= -1) & (t <= 4)))
    for s in range(-span, span+1):
        signals[f'jump {s:+d}'] = .10*(t >= s)
    rivals = list(signals)
    plants = {}
    for onset in onsets:
        plants[onset] = []
        for amp in levels:
            key = f'plant {amp:g} day {onset:+d}'
            signals[key] = amp*pulse(t, onset)
            plants[onset].append(key)

    def draw(key, stage, k=200):
        baseline = noise(u, n, coverage, rho, t, key, stage, k)
        y = baseline + signals[key]
        if key.startswith('plant'):
            # Held-case oracle knows the true onset and the noise realization.
            _, value, _, origin = key.split()
            h = pulse(t, int(origin))
            oracle = ((y-baseline) @ h)/(h @ h)
            w.require(max(abs(oracle-float(value))) < 1e-10, 'Plant scale')
        return y

    vectors = {f'guard {r}': contrast(t, r) for r in ([2] if short else [2, 4])}
    def score(y):
        scores = {name: y @ v for name, v in vectors.items()}
        if short:
            scores['original'] = parent.detect(y)[0]
        return scores

    pilot = {}
    for key in signals:
        start = perf_counter()
        score(draw(key, 'pilot', 20))
        pilot[key] = perf_counter()-start
    cal = score(draw('stable', 'calibration'))
    thresholds = {name: float(np.quantile(cal[name], .95, method='higher')) for name in vectors}
    if short:
        thresholds['original'], = [c['bound'] for c in w.result('LEARN-lengths')['cells']
                                    if c['shape'] == [n, 56, 3., .75, 0, 1.]]
    calls = {name: {} for name in thresholds}
    def evaluate(key, stage):
        y = draw(key, stage)
        scores = score(y)
        twin = score(y.copy())
        for name, bound in thresholds.items():
            w.require(np.isfinite(scores[name]).all() and np.array_equal(scores[name], twin[name]), 'Twin')
            hits = int(np.sum(scores[name] > bound))
            if stage == 'audit':
                calls[name][key] = hits
            label = f'{n} people {coverage:g} coverage {name} {stage} {key}'
            rows.append([label, hits, 'sets'])
            sizes[label] = 200
            intervals[label] = [float(z*200) for z in binomtest(hits, 200).proportion_ci()]

    for key in signals:
        evaluate(key, 'audit')
    cells = []
    repeat = set()
    for name, counts in calls.items():
        w.require(set(counts) == set(signals), 'Missing cell')
        failed = [k for k in rivals if counts[k] > 20]
        reversals = []
        for onset, keys in plants.items():
            x = np.array([counts[k] for k in keys])
            se = np.sqrt(x*(1-x/200))
            if np.any(np.diff(x) < -2*np.hypot(se[1:], se[:-1])):
                reversals.append(onset)
                repeat.update(keys)
        useful = min(counts[keys[1]] for keys in plants.values())
        radius = max((r for r in range(span+1) if all(counts[f'jump {i:+d}'] <= 20
                      for i in range(-r, r+1))), default=None)
        clean = not failed and not reversals
        cells.append(dict(method=name, threshold=thresholds[name], failed=failed, reversals=reversals,
                          useful_min=useful, symmetric_days=radius, ordinary=clean and useful >= 160,
                          strict=clean and useful >= 180))
    for key in sorted(repeat):
        evaluate(key, 'repeat')
    return dict(people=n, coverage=coverage, rho=rho, pilot_seconds=pilot, cells=cells)


def run(u, directory):
    short = u == 'LEARN-tail'
    rows, sizes, intervals = [], {}, {}
    designs = [(.75, 0.)] if short else [(.75, 0.), (.50, .55)]
    layouts = [audit(u, n, p, rho, rows, sizes, intervals)
               for n in (300, 1678) for p, rho in designs]
    guards = [c for layout in layouts for c in layout['cells'] if c['method'] != 'original']
    headline = 'Guarded layouts meeting all tested requirements'
    rows.insert(0, [headline, sum(c['ordinary'] for c in guards), 'layouts'])
    sizes[headline] = len(guards)
    info = []
    for layout in layouts:
        for c in layout['cells']:
            radius = c['symmetric_days']
            scope = 'none' if radius is None else str(radius)
            info.append(f"{layout['people']} at {layout['coverage']:.0%}, {c['method']}: "
                        f"minimum useful hits {c['useful_min']}/200, symmetric jump range {scope} days, "
                        f"failed rivals {', '.join(c['failed']) or 'none'}, "
                        f"reversals {c['reversals'] or 'none'}, ordinary {c['ordinary']}, strict {c['strict']}.")
    return w.report('Can the response tail separate a decay from nearby permanent jumps?' if short else
                    'How much timing error can a later observation window tolerate?',
                    'Generated 56-day diaries at 300 and 1,678 people. ' +
                    ('Thirteen event days, 75% observed.' if short else
                     'Twenty-eight event days, 75% independent or 50% with lag-one correlation .55.'),
                    'Project a signed three-day decay off level, drift and every step within the named radius. '
                    'Exclude 20 pilots per arm. Calibrate at the higher 95th percentile of 200 stable draws. '
                    + ('Compare the unchanged original boundary on paired draws. ' if short else
                       'Use onsets at days −2, 0 and +2. ') +
                    'Audit 200 fresh sets per arm. Exact 95% binomial bounds are in counts. '
                    'Hold above 20 calls for any rival, below 160 at .05 for any onset or on reversal. Strict requires 180.',
                    rows, 'Exploratory simulation only. A matching reporting effect is indistinguishable. '
                    'A symmetric range describes only tested jumps. No human inference or revision of the parent.',
                    headline=headline, sizes=sizes, intervals=intervals, layouts=layouts,
                    basis=' '.join(info), rival='permanent shifts bracketing the event')
