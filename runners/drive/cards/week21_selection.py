"""Constructed Week 20 acoustic selection replay under NR.
DESIGN CHECK (2026-12-31 UTC)
Lessons read: LESSONS §§2–5 and CONTROLS §6.
Gates, null/alternative/direction:
Under the null both implementations receive the same folds, landmarks
and noise, so their winning candidate and validation scores agree.
Under the alternative, a leaked speaker or overweighted clip can inflate
validation gains and dropping short clips can hide them. Require exact
fold disjointness, a known weighting reversal, and detection of a changed
winner, missing measurement or nonfinite discrepancy in either direction.
Verdict bands per arm, exhaustive:
Require all folds, exact winners and stream states, and finite errors
strictly below 1e-8. Anything else holds the check. No human admission.
"""
from pathlib import Path

import numpy as np
from scipy.special import hyp0f1, logsumexp

from . import week20_acoustic_drill as drill
from . import week20_acoustic_reader as reader
from . import week20_geometry as g
from .week21_run import atomic, freeze, need, now, sha

FILES = drill.FILES + ['week20_acoustic_drill.py', 'week20_run.py', 'week20_source.py',
                       '../../../docs/design/stage-15/week21/SELECTION_REPLAY.md']
HUMAN = False
PEAK = 3
SPLITS = {'c3b': (5, 5), 'crema': (5, 2), 'ravdess': (6, 2), 'c3': (11, 1), 'a2': (2, 1)}
TASKS = [(k, j) for k, (na, ns) in SPLITS.items()
         for j in range(1 if k == 'a2' else na * ns)]
ORDERS = (3, 5, 6, 8, 10, 12, 15, 20)
KERNEL = 'dc4c75cdd375a7e37495d865a8fc2aa43a0d8b111e97788c917261d98bc56a01'


def review(args):
    need(len(args) == 1 and args[0] in ('0', '1', '2'), 'One lane')
    need(sha(Path(g.__file__)) == KERNEL and len(set(g.METHODS)) == 24
         and ORDERS == g.RANKS and len(TASKS) == len(set(TASKS)) == 59, 'Kernel and grid')
    return dict(lane=int(args[0]), tasks=[list(v) for v in TASKS[int(args[0])::3]],
                candidates=192, starts=16, updates=150, artificial=True, registered_panels=0)


def deviation(left, right):
    a, b = np.asarray(left), np.asarray(right)
    need(a.size and a.shape == b.shape, 'Incomplete comparison')
    gap = float(np.max(np.abs(a - b)))
    need(np.isfinite(gap) and gap < 1.e-8, 'Selection disagreement')
    return gap


def split_check(a, s, clip, fit, valid):
    need(fit.dtype == valid.dtype == bool and fit.shape == valid.shape == a.shape
         and fit.sum() >= 20 and valid.any() and not (fit & valid).any(), 'Split support')
    for col in (a, clip) + ((s,) if np.unique(s).size > 1 else ()):
        need(not np.intersect1d(col[fit], col[valid]).size, 'Crossed holdout')


def layout(key):
    (x, z, a, c), s = drill.construct(key)
    roster, scripts, clips, total = g.SIZES[key]
    need(x.shape == (total, 16) and len(set(a)) == roster and len(set(s)) == scripts
         and len(set(c)) == clips and np.isfinite(x).all() and np.isfinite(z).all(), 'Layout')
    na, ns = SPLITS[key]
    folds = list(g.split(key, a, s))
    covered = np.zeros(len(a), int)
    need(len(folds) == drill.FOLDS[key], 'Outer count')
    for j, (tr, te) in enumerate(folds):
        i, h = (1, 0) if key == 'a2' else divmod(j, ns)
        need(np.array_equal(te, (a % na == i) & (s % ns == h))
             and np.array_equal(tr, (a % na != i) & ((ns == 1) | (s % ns != h))), 'Outer mask')
        split_check(a, s, c, tr, te)
        covered += te
    target = a % 2 if key == 'a2' else np.ones(len(a), int)
    need(np.array_equal(covered, target), 'Outer coverage')
    if key == 'a2':
        need(len(set(a[covered == 1])) == 179 and len(set(a[covered == 0])) == 178, 'Parity')
    return x, z, a, c, s, folds


def tuning(data, j):
    x, z, a, c, s, folds = data
    outer, _ = folds[j]
    x, z, a, c, s = (v[outer] for v in (x, z, a, c, s))
    train, valid = g.internal(a, s)
    third = np.isin(s, sorted(set(s))[::3])
    fourth = np.isin(a, sorted(set(a))[::4])
    expected = ~fourth if len(set(s)) == 1 else (~fourth & ~third)
    need(np.array_equal(train, expected) and np.array_equal(valid, fourth & third), 'Inner mask')
    split_check(a, s, c, train, valid)
    args = x[train], z[train], x[valid], z[valid]
    original = g.erase(*args)
    rebuilt = reader.residual(*args)
    error = max(deviation(u, v) for u, v in zip(original, rebuilt, strict=True))
    keep = train | valid
    v = valid[keep]
    mat = np.empty((len(v), 16))
    mat[~v], mat[v] = original
    return (mat, c[keep], a[keep], s[keep], ~v, v), error


def views(x, clips):
    """Rebuild the three derived views. Try every start for each segment."""
    need(len(clips) == len(x) and np.all(np.diff(clips) >= 0), 'Clip order')
    edges = np.r_[0, np.where(np.diff(clips))[0] + 1, len(x)]
    lengths = np.diff(edges)
    means = np.zeros((len(lengths), x.shape[1]))
    np.add.at(means, np.repeat(np.arange(len(lengths)), lengths), x)
    means /= lengths[:, None]
    norms = np.linalg.norm(x, axis=1)
    need(np.isfinite(norms).all() and norms.min() > 1.e-12, 'Direction')
    unit = x / norms[:, None]
    if lengths.max() == 1:
        return means, x, unit
    peaks, parts = [], []
    for start, stop in zip(edges[:-1], edges[1:]):
        peaks.append(x[start + norms[start:stop].argmax()])
        y = unit[start:stop]
        n = len(y)
        if n == 1:
            parts.append(y[0])
            continue
        sums = np.vstack([np.zeros(x.shape[1]), np.cumsum(y, axis=0)])
        best, prev = np.empty(n+1), np.empty(n+1, int)
        best[0] = -.85
        for end in range(1, n+1):
            size = np.arange(end, 0, -1)
            loss = size - np.sum((sums[end] - sums[:end])**2, axis=1) / size
            values = best[:end] + loss
            prev[end] = values.argmin()
            best[end] = values[prev[end]] + .85
        # Preserve the solver's reverse traceback order within each clip.
        while n:
            parts.append(y[prev[n]:n].mean(axis=0))
            n = prev[n]
    return means, np.asarray(peaks), np.asarray(parts)


def mixed(train, valid, rays):
    """Independent vMF mixture with the original top-two tie convention."""
    x, y = reader.normalize(train), reader.normalize(valid)
    pairs = np.sort(np.argpartition(-(x @ rays.T), 1, axis=1)[:, :2], axis=1)
    pair_id, counts = np.unique(pairs[:, 0] * len(rays) + pairs[:, 1], return_counts=True)
    i, j = divmod(pair_id[counts >= 3], len(rays))
    mid = rays[i] + rays[j]
    mid = mid[np.sum(mid**2, axis=1) > 1.e-14]
    basis = np.vstack([rays, reader.normalize(mid)]) if len(mid) else rays
    dots = x @ basis.T
    winners = dots.argmax(axis=1)
    n = np.bincount(winners, minlength=len(basis))
    avg = np.bincount(winners, weights=dots[np.arange(len(x)), winners],
                      minlength=len(basis)) / (n + 2.)
    d = x.shape[1]
    scale = np.clip(avg * (d - avg**2) / (1 - avg**2), .25, 100.)
    mass = (n + .5) / (n + .5).sum()
    return logsumexp((y @ basis.T) * scale, axis=1, b=mass/hyp0f1(d/2, (scale/2)**2))


def smooth_choice(train, valid):
    _, scale, axes = np.linalg.svd(train, full_matrices=False)
    squared = (reader.normalize(valid) @ axes.T)**2
    scores = []
    for rank in (3, 4):
        var = scale**2 / len(train)
        var[rank:] = np.mean(var[rank:])
        var = np.maximum(1.e-6, var)
        likelihood = -.5 * (np.log(var).sum() + train.shape[1]*np.log(squared @ (1/var)))
        need(np.isfinite(likelihood).all(), 'Smooth likelihood')
        scores.append((likelihood.mean(), rank))
    return max(scores)[1]


def balanced(values, speakers):
    need(len(values) == len(speakers) and np.isfinite(values).all(), 'Validation support')
    # Inverse frequencies give every validation speaker the same total vote.
    people, ids, freq = np.unique(speakers, return_inverse=True, return_counts=True)
    return float(np.sum(values / freq[ids.ravel()]) / len(people))


def propose(x, method, order, rng):
    ids = rng.choice(len(x), min(len(x), 128), replace=False)
    models = g.fit(x[ids], method, order, rng, starts=16, steps=150)
    need(models.shape == (16, order, 16) and np.isfinite(models).all(), 'Solver output')
    # Evaluate all starts, counting the whole training view, not the landmarks alone.
    target = reader.normalize(x)
    criteria = np.asarray([np.max(target @ m.T, axis=1).sum() for m in models])
    return models[criteria.argmax()]


def select(args, rng, progress):
    x, c, a, s, tr, va = args
    u, y, speaker = x[tr], x[va], a[va]
    means, peaks, blocks = views(u, c[tr])
    by_name = {'vMF-clip': means, 'vMF-peak': peaks, 'PELT-simplex': blocks}
    best = None
    count = 0
    for i, method in enumerate(g.METHODS):
        source = by_name.get(method, u)
        for order in ORDERS:
            rays = propose(source, method, order, rng)
            scores = mixed(source, y, rays)
            value = balanced(scores, speaker)
            if best is None or value > best[0]:
                best = value, method, order, rays, scores
            count += 1
        progress(i+1)
    need(count == 192, 'Grid size')
    return (*best, smooth_choice(u, y))


def same(reference, repeat, y):
    need(reference[1:3] == repeat[1:3] and reference[5] == repeat[5], 'Changed selection')
    return max(deviation(reference[0], repeat[0]), deviation(reference[3], repeat[3]),
               deviation(g.score(reference[4], y), repeat[4]))

def fixture():
    rng = g.stream('selection known answers')
    x = rng.normal(size=(104, 16))
    c = np.repeat(np.arange(26), 4)
    means, peaks, blocks = views(x, c)
    m, p = g.features(x, c)
    for u, v in [(means, m), (peaks, p), (blocks, g.pieces(x, c))]:
        need(np.array_equal(u, v), 'View ordering')
    x0 = np.vstack([np.eye(16)[0]]*3 + [np.eye(16)[1]]*2)
    need(np.array_equal(views(x0, np.zeros(5, int))[2], np.eye(16)[[1, 0]]), 'Known split')
    a = np.repeat(np.arange(26) % 5, 4)
    s = (a > 1).astype(int)
    train, valid = a > 1, a <= 1
    split_check(a, s, c, train, valid)
    labels = np.array([1, 1, 1, 2])
    values = np.array([1., 1., 1., -2.])
    need(balanced(values, labels) == -.5 and values.mean() > 0, 'Speaker weighting')
    for name in ('SPA', 'vMF-peak'):
        rays = propose(x[train], name, 5, g.stream('fixture', name))
        primary = g.directions(x[train], c[train], a[train], s[train], name, 5, g.stream('fixture', name))
        deviation(primary, rays)
        mod = g.choose_mix(x[train], primary)
        deviation(g.score(mod, x[valid]), mixed(x[train], x[valid], rays))
    need(smooth_choice(x[train], x[valid]) ==
         max((g.density0(x[train], x[valid], k).mean(), k) for k in (3, 4))[1], 'Smooth rank')
    for corrupt in [lambda: split_check(a % 2, s, c, train, valid),
                    lambda: split_check(a, c % 2, c, train, valid),
                    lambda: split_check(a, s, c % 2, train, valid),
                    lambda: same((0, 'SPA', 3), (0, 'SPA', 5), None),
                    lambda: deviation(0, np.nan), lambda: deviation(0, 1.e-8),
                    lambda: deviation([1.], [1., 1.])]:
        try:
            corrupt()
        except ValueError:
            continue
        raise ValueError('Corruption went undetected')
    return True


def execute(d, rec):
    jobs = rec['parameters']['tasks']
    done, worst, current = {}, 0., None
    for key, j in jobs:
        if current != key:
            data = layout(key)
            current = key
        args, error = tuning(data, j)
        name = f'{key}-{j:02d}'

        def tick(phase, index):
            atomic(d/'STEP.json', dict(at=now(), completed=len(done), fold=name,
                                      phase=phase, method=index, total=len(jobs)))

        tick('reference', 0)
        r1, r2 = (g.stream('selection check', key, j) for _ in range(2))
        ref = g.tournament(*args, r1, lambda i: tick('reference', i))
        check = select(args, r2, lambda i: tick('replay', i))
        need(r1.bit_generator.state == r2.bit_generator.state, 'Changed stream')
        error = max(error, same(ref, check, args[0][args[-1]]))
        worst = max(worst, error)
        path = d/'work'/(name+'.json')
        freeze(path, dict(layout=key, fold=j, candidates=192, starts=16, stream_match=True,
                          method=ref[1], order=ref[2], smooth=int(ref[5]), max_abs_error=error,
                          training=int(args[-2].sum()), validation=int(args[-1].sum())))
        done[name] = sha(path)
        tick('verified', 24)
    need(len(done) == len(jobs), 'Coverage')
    return dict(artificial=True, verified=True, human_fold=False, release=False,
                registered_panels=0, lane=rec['parameters']['lane'], folds=done,
                candidates=len(done)*192, starts=len(done)*192*16, max_abs_error=worst)
