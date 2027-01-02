"""Week 20 synthetic transfer rehearsal. No human frames or real nominations.
DESIGN CHECK (2026-12-30)
Lessons read: LESSONS §§2–5, CONTROLS §6.
Gates, null/alternative/direction:
Under the null of correct routing all eligible windows appear once and the
two scores agree. Under the alternative, duplication or leakage inflates
coverage and missing or reversed values hide valid signals.
Verdict bands per arm, exhaustive:
Exact identities, positive support and finite absolute error below 1e-8
pass. All other outcomes fail the operational check without a study result.
"""
import numpy as np

from . import week20_transfer as transfer
from .week20_source import freeze, need, sha, tick, read

g = transfer.g
FILES = transfer.FILES + ['week20_transfer.py',
    '../../../docs/design/stage-15/week20/TRANSFER_REHEARSAL.md',
    '../../../docs/design/stage-15/week20/TRANSFER.md']
HUMAN = False
PEAK = 2
# speakers, sentences, speaker folds, sentence folds
LAYOUT = {'c3': (11, 1, 11, 1), 'c3b': (20, 10, 5, 5),
          'ravdess': (24, 2, 6, 2), 'a2': (357, 1, 2, 1), 'crema': (91, 12, 5, 2)}
ORDERS = tuple(range(6, 21))


def review(args):
    need(len(args) == 1 and args[0] in LAYOUT and set(LAYOUT) == set(g.SIZES), 'Scope')
    need(all(g.SIZES[k][:2] == v[:2] for k, v in LAYOUT.items()), 'Layout change')
    return dict(artificial=True, source=args[0], targets=list(LAYOUT),
                ranks=list(ORDERS), starts=16, references=500, check=[6, 20], method='SPA')


def artificial(key, clip):
    """The projection uses one-based, speaker-consistent codes and no bursts."""
    count, ns, _, groups = LAYOUT[key]
    r = g.stream('rehearse', key, clip)
    # Cover both carrier groups for every actor, rotating the full 12-script inventory.
    size = {'crema': 2, 'c3': 8, 'ravdess': 4}.get(key, ns)
    a = np.repeat(np.arange(count), size)
    s = (np.arange(len(a)) % size + 2 * a) % ns
    need(len(set(s)) == ns and size >= groups, 'Carrier coverage')
    if key == 'a2':
        need(clip, 'No burst representation')
        a += 1
    windows = np.ones(len(a), dtype=int) if clip else r.integers(1, 4, len(a))
    c = np.repeat(np.arange(len(a)), windows)
    z = np.ones((len(c), 1)) if clip else r.normal(size=(len(c), 4))
    x = r.normal(size=(len(c), 16)) + z @ r.normal(size=(z.shape[1], 16))
    return x, z, a[c], s[c], c


def verify_plan(k, t, src, dst, plans):
    a, s = src[2:4]
    b, u = dst[2:4]
    na, ns = LAYOUT[k][2:]
    diagonal = k == t and k != 'a2'
    need(len(plans) == (na * ns if diagonal else 1), 'Fold count')
    covered = np.zeros(len(b), dtype=int)
    for i, (j, train, test) in enumerate(plans):
        if diagonal:
            f, h = divmod(i, ns)
            wanted = (b % na == f) & (u % ns == h)
            allowed = (a % na != f) & ((s % ns != h) if ns > 1 else True)
        else:
            wanted = b % 2 == 1 if t == 'a2' else np.ones(len(b), bool)
            allowed = a % 2 == 0 if k == 'a2' else np.ones(len(a), bool)
        need(j == i and np.array_equal(train, allowed) and np.array_equal(test, wanted)
             and train.sum() >= 20 and test.sum() >= 3, 'Fold membership')
        covered += test
    target = b % 2 == 1 if t == 'a2' else np.ones(len(b), bool)
    need(np.array_equal(covered, target), 'Window coverage')
    need(len(set(b[target])) == (179 if t == 'a2' else LAYOUT[t][0]), 'Speaker coverage')
    return target


def discrepancy(first, second):
    need(np.shape(first) == np.shape(second) and np.size(first), 'Score dimensions')
    error = float(np.max(abs(np.subtract(first, second))))
    need(np.isfinite(error) and error < 1.e-8, 'Score disagreement')
    return error


def replay(src, dst, tr, te, rank, rng, n):
    """Share the production transform and fitted dictionary, replay readout separately."""
    x, z, a, s, c = (q[tr] for q in src)
    y, h, b = (q[te] for q in dst[:3])
    # No training carrier is present in the target in *any* tested route
    # except on a single-carrier diagonal, whose centered indicator is zero.
    carriers = np.equal.outer(s, np.unique(s))
    f, v = g.erase(x, np.column_stack((z, carriers)), y,
                   np.column_stack((h, np.zeros((len(y), carriers.shape[1])))))
    rays = g.directions(f, c, a, s, 'SPA', rank, rng, starts=16, steps=150)
    centers, kappa, bias = g.choose_mix(f, rays)
    vhat = v / np.linalg.norm(v, axis=1)[:, None]
    fitted = np.logaddexp.reduce((vhat @ centers.T) * kappa + bias, axis=1)
    eig, vec = np.linalg.eigh(f.T @ f / len(f))
    eig[:-4] = np.mean(eig[:-4])
    cov = (vec * np.maximum(eig, 1.e-6)) @ vec.T
    quadratic = np.sum(vhat * np.linalg.solve(cov, vhat.T).T, axis=1)
    rival = -.5 * (np.linalg.slogdet(cov)[1] + v.shape[1] * np.log(quadratic))

    pairs = [(i, j) for i in range(rank) for j in range(i+1, rank) if rays[i] @ rays[j] > -.95]
    mid = np.array([rays[i] + rays[j] for i, j in pairs])
    mid /= np.linalg.norm(mid, axis=1)[:, None]

    def density(block):
        unit = block / np.linalg.norm(block, axis=1)[:, None]
        return np.exp((unit @ mid.T - 1) / .0144).mean(0)

    mid = mid[np.argsort(density(f))[:6]]
    # Replay the same Gaussian and t6 draws. Average ordinary densities
    # before taking logs, whereas production combines log densities.
    t = f - f.mean(0)
    e, p = np.linalg.eigh(t.T @ t / len(t))
    root = np.sqrt(np.maximum(e, 1.e-9))[:, None] * p.T
    reference = np.zeros(len(mid))
    for i in range(n):
        draw = rng.standard_normal(v.shape) @ root
        if i % 2:
            draw *= np.sqrt(4 / rng.chisquare(6, size=(len(v), 1)))
        reference += density(draw)
    return fitted - rival, [np.log2(reference / n / density(v[b == who])).mean()
                             for who in sorted(set(b))]


def compare(k, t, src, dst, plans, eligible, rank, n):
    b = dst[2]
    gain = np.full(len(b), np.nan)
    by_speaker = {}
    err = 0.
    for j, train, test in plans:
        seed = ('W20-transfer-engineering', k, t, rank, j)
        values, people, gaps = transfer.one(src, dst, train, test, k == t, 'SPA',
                                           rank, g.stream(*seed), n=n)
        need(np.array_equal(people, sorted(set(b[test]))) and len(people) == len(gaps)
             and len(values) == test.sum() and np.isfinite(gaps).all(), 'Incomplete speaker fold')
        if rank in (6, 20):
            ev, eg = replay(src, dst, train, test, rank, g.stream(*seed), n)
            err = max(err, discrepancy(values, ev), discrepancy(gaps, eg))
        gain[test] = values
        for who, val in zip(people, gaps):
            by_speaker.setdefault(who, []).append(val)
    need(np.array_equal(np.isfinite(gain), eligible) and set(by_speaker) == set(b[eligible]),
         'Missing target or wrong parity')
    need(all(len(values) == (LAYOUT[k][3] if k == t else 1)
             for values in by_speaker.values()), 'Duplicate speaker')
    expected = [gain[b == who].mean() for who in sorted(by_speaker)]
    err = max(err, discrepancy(g.burden(gain[eligible], 0., b[eligible]), expected))
    return dict(rank=rank, speakers=len(expected), windows=int(eligible.sum()),
                folds=len(plans), references=n * len(plans), endpoint=rank in (6, 20),
                max_abs_error=err)


def complete(items, keys):
    need(list(items) == list(keys) and len(items) > 0, 'Incomplete matrix')


def fixture():
    src = artificial('c3b', True)
    dst = artificial('a2', True)
    plans = list(transfer.plan('c3b', 'a2', src, dst))
    mask = verify_plan('c3b', 'a2', src, dst, plans)
    compare('c3b', 'a2', src, dst, plans, mask, 6, 4)
    for invalid in (lambda: discrepancy([1.], [-1.]), lambda: discrepancy([np.nan], [0.]),
                    lambda: verify_plan('c3b', 'a2', src, dst, [(0, plans[0][1], ~mask)]),
                    lambda: complete([6, 8], ORDERS)):
        try:
            invalid()
        except ValueError:
            continue
        raise ValueError('Corruption undetected')
    return True


def execute(d, rec):
    k, = rec['args']
    params = review([k])
    need(rec['parameters'] == params and rec['human_fold'] is False, 'Unreviewed job')
    index = {}
    fits = checks = 0
    worst = 0.
    for t in LAYOUT:
        clip = 'a2' in (k, t)
        src = artificial(k, clip)
        dst = src if k == t else artificial(t, clip)
        plans = list(transfer.plan(k, t, src, dst))
        mask = verify_plan(k, t, src, dst, plans)
        records = {}
        for rank in ORDERS:
            value = compare(k, t, src, dst, plans, mask, rank, params['references'])
            path = d / 'work' / f'{t}-{rank:02}.json'
            freeze(path, value)
            need(value == read(path), 'Rank readback')
            records[str(rank)] = sha(path)
            fits += len(plans)
            checks += len(plans) if value['endpoint'] else 0
            worst = max(worst, value['max_abs_error'])
            tick(d, f'{k} to {t} rank {rank}', len(index) * len(ORDERS) + len(records))
        complete(records, map(str, ORDERS))
        path = d / 'work' / f'{t}.json'
        freeze(path, records)
        index[t] = sha(path)
    complete(index, LAYOUT)
    return dict(artificial=True, source=k, targets=index, cells=len(index) * len(ORDERS),
                fits=fits, matched_references=fits * params['references'],
                endpoint_checks=checks, max_abs_error=worst, verified=True,
                human_fold=False, release=False, registered_panels=0)
