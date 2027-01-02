"""Full-size synthetic tests of the second reader for Week 20 acoustics.
DESIGN CHECK (2026-12-30)
Lessons read: LESSONS §§2–5 and CONTROLS §6.
Gates, null/alternative/direction:
Under the null the two calculations agree. Under the alternative, leakage
or duplication inflates support, missing speakers or a sign change can
erase real signal. Require a corruption witness for both directions.
Verdict bands per arm, exhaustive:
Pass only for exact membership and finite differences strictly below 1e-8.
All other outcomes hold the affected check. No release or admission follows.
"""
import numpy as np

from . import week20_acoustic as voice
from . import week20_acoustic_reader as check
from .week20_source import need, tick, freeze, sha

g = voice.g
FILES = voice.FILES + ['week20_acoustic.py', 'week20_acoustic_reader.py',
    '../../../docs/design/stage-15/week20/REPLAY.md',
    '../../../docs/design/stage-15/week20/GEOMETRY.md',
    '../../../docs/design/stage-15/week20/ACOUSTIC_READOUT_TEST.md']
HUMAN = False
PEAK = 3
FOLDS = {'c3': 11, 'c3b': 25, 'ravdess': 12, 'crema': 10, 'a2': 1}


def review(args):
    need(len(args) == 1 and args[0] in FOLDS, 'Constructed only')
    key = args[0]
    return dict(artificial=True, key=key, shape=list(g.SIZES[key]), folds=FOLDS[key],
                references=1000, resamples=2000, clip_only=key == 'a2')


def compare(a, b):
    need(np.size(a) > 0 and np.shape(a) == np.shape(b), 'Incomplete array')
    err = float(np.max(np.abs(np.subtract(a, b))))
    need(np.isfinite(err) and err < 1.e-8, 'Numerical discrepancy')
    return err


def intervals(a, b, seed):
    old = voice.interval(a, g.stream(*seed))
    new = check.interval(b, g.stream(*seed))
    need(old['n'] == len(b), 'Population change')
    err = compare([old['estimate'], old['lower'], old['upper'], old['directional']], new)
    return err, old['directional'], new[-1]


def verify_fold(k, j, data, train, test, n):
    x, z, a, c = data
    r = g.stream('readout rays', k, j)
    order = g.RANKS[j % len(g.RANKS)] if k != 'a2' else 20
    rays = g.unit(r.normal(size=(order, 16)))
    copy = g.unit(r.permutation(rays) + .035*r.normal(size=rays.shape))
    need(np.array_equal(g.match(rays, copy), check.assignment(rays, copy)), 'Ray matching')
    f, y = g.erase(x[train], z[train], x[test], z[test])
    alt, held = check.residual(x[train], z[train], x[test], z[test])
    errors = [compare(f, alt), compare(y, held)]
    rank = 3 + (j % 2)
    gain = g.score(g.choose_mix(f, rays), y) - g.density0(f, y, rank)
    replay = check.predictive(alt, held, rays, rank)
    errors.append(compare(gain, replay))
    ids, centers = g.midpoints(rays)
    ok = np.nonzero((rays[ids[:, 0]]*rays[ids[:, 1]]).sum(1) > -.95)[0]
    choice = ok[np.argsort(g.angular(f, centers)[ok])[:6]]
    m = centers[choice]
    pairs, mid = check.sparse(alt, rays)
    need(np.array_equal(ids[choice], pairs), 'Training edge selection')
    errors.append(compare(m, mid))
    speakers = a[test]
    uu = np.unique(speakers)
    views = [(f, y, held)]
    if k != 'a2':
        trmean = g.features(f, c[train])[0]
        temean = g.features(y, c[test])[0]
        starts = np.r_[0, np.where(np.diff(c[test]))[0]+1]
        counts = np.diff(np.r_[starts, len(y)])
        views.append((trmean, temean, np.add.reduceat(held, starts, axis=0)/counts[:, None]))
    for view, (pool, target, other) in enumerate(views):
        seed = ('readout controls', k, j, view)
        ratio, _, expected = g.controls(pool, target, m, g.stream(*seed), n=n)
        # Share the exact training bytes only for the covariance eigenframe.
        corner, ref = check.expectation(pool, other, mid, g.stream(*seed), n)
        errors += [compare(ratio, corner), compare(expected, ref), compare(target, other)]
        deficit = np.mean((expected - g.angular(target, m))/np.log(2.))
        other_gap = check.gap(other, ref, mid)
        errors.append(compare(deficit, other_gap))
        if view == 0:
            burst, repeat = deficit, other_gap
            gaps = [np.mean((expected - g.angular(y[speakers == p], m))/np.log(2.)) for p in uu]
            repeat_gaps = [check.gap(held[speakers == p], ref, mid) for p in uu]
            errors.append(compare(gaps, repeat_gaps))
        else:
            errors.append(compare(burst-deficit, repeat-other_gap))
    return max(errors), gain, replay, uu, gaps, repeat_gaps


def construct(key):
    who, ns, n, total = g.SIZES[key]
    r = g.stream('W20-synthetic-readout', key)
    # Each clip has at least one observation. Deliberately uneven lengths.
    counts = 1 + r.multinomial(total-n, np.full(n, 1/n))
    c = np.repeat(np.arange(n), counts)
    a = c % who + int(key == 'a2')
    s = (c // who) % ns
    z = np.ones((total, 1))
    if key != 'a2':
        raw = r.normal(size=(total, 3))
        z = np.c_[raw, raw[:, 1] - raw[:, 0], np.eye(ns)[s]]
    x = r.standard_normal((total, 16)) + z @ r.normal(size=(z.shape[1], 16))
    return (x, z, a, c), s


def fixture():
    r = g.stream('acoustic reader known')
    x = r.normal(size=(144, 16))
    a = np.arange(len(x)) % 12
    z = r.normal(size=(len(x), 3))
    test = a < 4
    verify_fold('c3', 0, (x, z, a, np.arange(len(x))), ~test, test, 4)
    v = np.arange(11.) - 5.
    intervals(v, v, ['zero'])
    need(check.interval(v+20, r)[-1] < .05 and check.interval(v-20, r)[-1] > .95, 'Orientation')
    for bad in (lambda: compare([0., 1.], [0., -1.]), lambda: compare([1.], [np.nan]),
                lambda: check.grouped(v, np.arange(11), list(range(10)) + [9]),
                lambda: check.grouped(v, np.arange(11), list(range(12))),
                lambda: compare([0.], [1.e-8])):
        try:
            bad()
        except ValueError:
            continue
        raise ValueError('Negative check passed')
    return True


def execute(d, rec):
    k, = rec['args']
    params = review([k])
    need(rec['parameters'] == params and rec['human_fold'] is False, 'Unreviewed scope')
    data, scripts = construct(k)
    x, z, speakers, clips = data
    crossing, mask = voice.crossed(k, x, z, speakers, scripts, clips)
    need(len(crossing) == params['folds'], 'Unexpected crossing')
    ledger = {}
    gain = np.full(len(x), np.nan)
    replay = np.full(len(x), np.nan)
    gaps, people, gap_replay = [], [], []
    errors = []
    for j, (tr, te) in enumerate(crossing):
        tick(d, 'readout fold ' + str(j+1), j)
        err, ga, gb, labels, da, db = verify_fold(k, j, data, tr, te, params['references'])
        need(np.isnan(gain[te]).all(), 'Target reused')
        gain[te], replay[te] = ga, gb
        gaps.extend(da)
        gap_replay.extend(db)
        people.extend(labels)
        errors.append(err)
        p = d / 'work' / f'fold{j:02}.json'
        freeze(p, dict(fold=j, observations=int(te.sum()), speakers=len(labels),
                       clip_only=params['clip_only'], max_error=err))
        ledger[str(j)] = sha(p)
    need(np.array_equal(np.isfinite(gain), mask) and np.array_equal(np.isfinite(replay), mask),
         'Target coverage')
    roster = np.unique(speakers[mask])
    need(len(roster) == (179 if k == 'a2' else params['shape'][0]), 'Roster')
    primary = g.burden(gain[mask], 0., speakers[mask])
    alt = check.grouped(replay[mask], speakers[mask], roster)
    persons = np.asarray(people)
    base = np.asarray([np.mean(np.asarray(gaps)[persons == who]) for who in roster])
    other = check.grouped(np.asarray(gap_replay), persons, roster)
    errors += [compare(primary, alt), compare(base, other)]
    a1, p1, q1 = intervals(primary, alt, ['gain', k])
    a2, p2, q2 = intervals(base, other, ['deficit', k])
    errors += [a1, a2, compare(max(p1, p2), max(q1, q2))]
    tick(d, 'checked readout and both intervals', len(ledger))
    return dict(source=k, artificial=True, human_fold=False, release=False, verified=True,
                registered_panels=0, folds=ledger, contributors=len(roster), held=int(mask.sum()),
                references=len(ledger)*params['references']*(1 if k == 'a2' else 2),
                interval_draws=2*params['resamples'], max_abs_error=max(errors))
