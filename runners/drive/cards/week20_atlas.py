"""Private Week 20 geometric display checks, executable on artificial inputs only.
DESIGN CHECK (2026-12-30)
Lessons read: LESSONS §§2–5 and CONTROLS §6.
Gates, null/alternative/direction:
Under the null equal densities give no deficit. Under the alternative,
a supported halving gives one bit. A reversed axis or denominator hides
a deficit. Missing assignments or rare intersections can create false ones.
Verdict bands per arm, exhaustive:
Require complete folds, defined projection, finite coordinates, exact joint
support and absolute reconstruction error below 1e-8. Otherwise hold. No
case, including a successful test, creates release or scoring permission.
"""
from collections import Counter
import numpy as np

from . import week20_geometry as g
from .week20_source import BASE, gate, history, need, tick

FILES = BASE + ['week20_geometry.py',
    '../../../docs/design/stage-15/week20/VOICE_READOUT.md',
    '../../../docs/design/stage-15/week20/TRANSFER_REHEARSAL.md']
HUMAN = False
PEAK = 2


def review(args):
    need(args == ['synthetic'], 'No data route')
    return dict(artificial=True, groups=[11, 20, 24, 91, 357], floor=11)


def nomination(folds, expected):
    need(len(folds) == expected and expected > 0, 'Incomplete fold set')
    # 'rank' belongs to the competing smooth model. 'order' counts the rays.
    winners = Counter((f['method'], f['order']) for f in folds)
    need(all(m in g.METHODS and type(k) is int and k in g.RANKS for m, k in winners),
         'Unknown nomination')
    return min(winners, key=lambda x: (-winners[x], g.METHODS.index(x[0]), x[1]))


def plane(training):
    need(training.ndim == 2 and training.shape[1] >= 3 and len(training) > 3
         and np.isfinite(training).all(), 'Plane input')
    x = training - training.mean(axis=0)
    vals, vec = np.linalg.eigh(x.T @ x)
    desc = vals[::-1]
    # An unidentified axis or boundary would make a coordinate incomparable.
    tol = max(1.e-12, desc[0] * 1.e-10)
    need(desc[2] > tol and np.all(-np.diff(desc[:4]) > tol), 'Unidentified axes')
    frame = vec[:, -3:][:, ::-1]
    idx = np.argmax(abs(frame), axis=0)
    return frame * np.sign(frame[idx, np.arange(3)])


def coordinates(directions, frame):
    need(frame.shape == (directions.shape[1], 3) and np.isfinite(frame).all()
         and np.max(abs(frame.T @ frame - np.eye(3))) < 1.e-8, 'Frame')
    xy = g.lambert(directions, frame)
    radius2 = np.sum(xy ** 2, axis=1)
    need(np.isfinite(xy).all() and np.max(radius2) < 4, 'Disk')
    # Independent inverse of the equal-area projection.
    back = np.column_stack((xy * np.sqrt(1 - radius2[:, None] / 4), 1 - radius2 / 2))
    true = directions @ frame
    true /= np.linalg.norm(true, axis=1)[:, None]
    need(np.max(abs(back - true)) < 1.e-8, 'Projection inversion')
    return xy


def assignments(observed, speakers, vertices):
    need(len(observed) == len(speakers) and np.asarray(speakers).ndim == 1
         and np.issubdtype(np.asarray(speakers).dtype, np.integer)
         and len(vertices) >= 3, 'Missing speaker assignment')
    rays = g.unit(vertices)
    need(np.max(abs(rays @ rays.T - np.eye(len(rays)))) < 1 - 1.e-7, 'Coincident or antipodal rays')
    sim = g.unit(observed) @ rays.T
    best = np.argsort(-sim, axis=1, kind='stable')[:, :3]
    top = np.take_along_axis(sim, best, axis=1)
    # Tied best rays can still support their pair. Ties for the pair
    # boundary cannot invent support for either possible ridge.
    nodes, edges = {}, {}
    for who, (i, j, _), (a, b, c) in zip(speakers, best, top):
        if a - b > 1.e-12:
            nodes.setdefault(int(i), set()).add(int(who))
        if b - c > 1.e-12 and rays[i] @ rays[j] > -.95:
            edges.setdefault(tuple(sorted((int(i), int(j)))), set()).add(int(who))
    return nodes, edges


def supported(universe, prior, groups):
    """Eligibility diagnostic for private candidates, never a multi-cell release."""
    if prior is None or not groups:
        return False
    u = frozenset(universe)
    old = tuple(map(frozenset, prior))
    sets = tuple(dict.fromkeys(map(frozenset, groups)))
    if not gate.strict(u, old, sets):
        return False
    # A summary is one pooled entry. Test each proposed group against
    # the entire remaining history, including the other proposed groups.
    return all(history(u, old + sets[:i] + sets[i+1:], [group])
               for i, group in enumerate(sets))


def deficit(observed_log, expected_log):
    need(np.isfinite([observed_log, expected_log]).all(), 'Undefined density')
    return float((expected_log - observed_log) / np.log(2.))


def rejected(fn):
    try:
        fn()
    except ValueError:
        return True
    raise ValueError('Expected refusal')


def fixture():
    folds = [dict(method=m, order=k, rank=4) for m, k in
             [('XRAY', 6), ('SPA', 10), ('SPA', 8)]]
    need(nomination(folds, 3) == ('SPA', 8)
         and nomination(folds + [folds[0]], 4) == ('XRAY', 6), 'Frequency or tie')
    rejected(lambda: nomination(folds, 4))
    rejected(lambda: nomination([dict(method='SPA', order=4, rank=6)], 1))
    frame = np.eye(3)
    need(np.max(abs(coordinates(frame, frame) - np.sqrt(2.) * frame[:, :2])) < 1.e-8, 'Axes')
    rejected(lambda: plane(np.eye(4)))
    rejected(lambda: coordinates(-frame, frame))
    rejected(lambda: coordinates(np.zeros((1, 3)), frame))
    rejected(lambda: assignments(frame, [1, 2, 3], np.vstack((frame, -frame[1]))))
    rejected(lambda: assignments(frame, [1], frame))
    rejected(lambda: deficit(-np.inf, 0.))
    need(deficit(0., 0.) == 0 and abs(deficit(np.log(.25), np.log(.5)) - 1) < 1.e-8
         and abs(deficit(np.log(.5), np.log(.25)) + 1) < 1.e-8, 'Density orientation')
    u = set(range(48))
    a, b = set(range(12)), set(range(11, 23))
    need(supported(u, [u], [a]) and supported(u, [u], [b])
         and not supported(u, [u], [a, b]) and not supported(u, [a], [b])
         and not supported(u, None, [u]) and not supported(u, [], [set()])
         and not supported(u, [u], [u - set(range(10))])
         and supported(u, [u], [set(range(11)), u - set(range(11))]), 'Joint support')
    return True


def execute(d, rec):
    need(rec['parameters'] == review(rec['args']) and rec['human_fold'] is False, 'Scope')
    need(fixture(), 'Examples')
    count = 0
    for j, n in enumerate(rec['parameters']['groups'], 1):
        rng = g.stream('W20-atlas-drill', n)
        training = rng.normal(size=(n * 8, 16))
        frame = plane(training)
        u = set(range(n))
        prior = [u] if n != 357 else [u, set(range(0, n, 2)), set(range(1, n, 2))]
        need(supported(u, prior, [u]), 'Whole-cohort example')
        for k in g.RANKS:
            rays = g.unit(rng.normal(size=(k, 16)))
            ij, mid = g.midpoints(rays)
            need(len(ij) == k * (k - 1) // 2, 'Missing midpoint')
            vertices = coordinates(rays, frame)
            coords = coordinates(mid, frame)
            need(len(vertices) == k and len(coords) == len(ij), 'Coordinates')
            count += len(vertices) + len(coords)
        # Many repeated windows from ten speakers must still fail.
        rays = np.eye(16)[:3]
        for people in (10, 11, n):
            who = np.repeat(np.arange(people), 3)
            sample = np.tile(np.array([1., .5, 0.] + [0.] * 13), (len(who), 1))
            nodes, edges = assignments(sample, who, rays)
            need(nodes == {0: set(who)} and edges == {(0, 1): set(who)}, 'Speaker support')
            need(supported(set(who), [], list(nodes.values()) + list(edges.values()))
                 == (people >= 11), 'Distinct speakers')
        # Kernel smoothing can create a numerical density where nobody
        # contributed. A finite density alone must not create a polygon.
        nodes, edges = assignments(np.tile(rays[0], (n, 1)), np.arange(n), rays)
        need(not edges and not supported(u, prior, [edges.get((1, 2), set())]), 'Unobserved edge')
        offset = np.array([[1., 1., 0.] + [0.] * 13])
        q = g.unit(offset)
        logs = g.angular(np.tile(rays[0], (n, 1)), q)
        need(np.isfinite(logs).all() and logs[0] < 0 and not edges, 'Missing support')
        tick(d, 'projection and contributor checks', j)
    return dict(artificial=True, layouts=j, ranks=len(g.RANKS), roundtrips=count,
                verified=True, registered_panels=0, human_fold=False, release=False)
