"""
DESIGN CHECK (2026-12-26)
Lessons read: LESSONS sections 2 to 5 and CONTROLS sections 1 and 6.
Gates, null/alternative/direction: residual state or dominance can create false
positive contrasts under a null. Sparse pairs or excessive noise can hide a
plant under the alternative. Count all attempts and test both directions.
Verdict bands per arm, exhaustive: hold on identity or replay error, withhold
unsafe cells, qualify only on both nulls, dose order, balance, and recovery.
Keep earlier decisions and both multiplicity families fixed.
"""
from pathlib import Path

import numpy as np
import pandas as pd

from runners.stage14.common import REPO, filehash, freeze, read
from . import week17 as base, week17_addendum as ad, week17_addendum_bind as ab
from .week15 import digest, require

DIARIES = ('0057', '0056')
OLD = {'0057': (538, 300, 'c26fdfe94f23da2b18c031ad0c9e7895ec783a36b00b6aa8eb83525f51e75eda'),
       '0056': (524, 161, '3f5fd4266fd2351d15b455ad4f2bea320105d23a440449efccbd4fde65ecf338')}
UNIT = 'W17-NONFUNG-3b-esm'
CHECK = 'W17-CHECK17-NONFUNG-3b-esm'
AGENCY = ['beh_leadership', 'int_success', 'beh_selfesteem']
PUSH = ['beh_criticism', 'beh_unfriendly']
WITHDRAW = ['beh_reserved', 'beh_uninvolved']
EVENT = ['status_criticised', 'status_upstaged', 'status_ignored', 'status_sidelined']


def inputs(unit):
    paths = [Path(__file__), Path(ab.__file__), Path(ad.__file__),
             base.DESIGN / 'NONFUNG_3B_ESM.md', REPO / 'tests/test_week17_esm.py',
             REPO / 'tools/week17_esm.py']
    for s in DIARIES:
        paths.extend([ab.folder(s) / 'SOURCE.json', ab.folder(s) / 'REPORTING_R48.md', *ab.files(s)])
        for k in (('3', '4') if s == '0057' else ('3',)):
            d = ad.completed('NONFUNG-' + k)
            paths.extend([d / 'COMPLETE.json', d / 'CHECKS.json', d / f'cell-{s}.json'])
    return paths


def load(s):
    require(s in DIARIES, 'Only the registered diaries')
    ab.validate(s)
    cols = ['id', 'interaction', 'communication', 'int_pleasure', 'int_activity',
            'status_respected', *EVENT, *AGENCY, *PUSH, *WITHDRAW]
    if s == '0057':
        cols += ['comfort', 'beh_help']
    path, = ab.files(s)
    with path.open(encoding='utf-8-sig') as f:
        ab.check([v.strip('"') for v in f.readline().strip().split('\t')], cols)
    return pd.read_table(path, usecols=cols, na_values=['NA', 'NaN', '-999', '-9999'])


def historical(s, n):
    """Recreate the prior release partition using only this diary's membership."""
    space = set(range(n))
    atoms = [space]
    for k in (('3', '4') if s == '0057' else ('3',)):
        d = ad.completed('NONFUNG-' + k)
        p = d / f'cell-{s}.json'
        require(read(d / 'COMPLETE.json')['checks_sha256'] == filehash(d / 'CHECKS.json')
                and read(d / 'CHECKS.json')['files'][p.name] == filehash(p), 'Historical pin')
        rows = read(p)['result']
        if k == '3':
            original, = rows
            require((original['pairs'], original['groups'], original['signature']) == OLD[s],
                    'Historical pair identity')
        for row in rows:
            if 'membership' not in row:
                continue
            require(row['source'] == s and row['universe'] == n, 'Roster drift')
            candidate = atoms
            for field in ('membership', 'other'):
                if field in row:
                    group = set(row[field])
                    require(group <= space and len(group) >= 11, 'Invalid membership')
                    candidate = [a for c in candidate for a in (c & group, c - group) if a]
            if min(map(len, candidate)) >= 11:
                atoms = candidate
    return atoms, set(original['membership'])


def safe(proposed, atoms):
    selected = set()
    for a in atoms:
        if all(len(b) >= 11 for b in (a & proposed, a - proposed) if b):
            selected.update(a & proposed)
    return selected


def seed(s, positive):
    return 17260000 + 100 * int(s) + 10 * int(positive)


def panels(states, g, positive, world, key):
    """Conditional Gaussian EIV test vectors. No human response values."""
    rng = np.random.default_rng(key + world)
    r = .65
    cov = np.array([[1., -.035], [-.035, 1.]])
    inv = np.linalg.inv(cov)
    center = np.sqrt(r) * states @ inv
    chol = np.linalg.cholesky(np.eye(2) - r * inv)
    effect = np.array([1., 0.] if positive else [1., 0., 1.])
    for _ in range(200):
        v, a = np.moveaxis(center + rng.normal(size=center.shape) @ chol.T, -1, 0)
        common = .25 * v + .20 * a + .12 * v * a + .12 * v**2
        common += .30 * rng.standard_normal(int(g.max()) + 1)[g, None]
        y = common[..., None] + rng.normal(size=(*v.shape, len(effect)))
        if world == 3:
            dom = rng.normal(size=v.shape) + [.20, -.20]
            y += .52 * dom[..., None] * effect
        y /= y.std(axis=(0, 1))
        yield y[:, 0] - y[:, 1], rng.integers(0, 2**32)


def gate(counts):
    a, b, small, mid, large = counts
    return a <= 10 and b <= 10 and a + b <= 18 and small <= mid <= large and mid >= 170


def layout(x, s, positive, pair):
    index, sig = pair(x, s, positive)
    who = pd.factorize(x.id, sort=True)[0]
    atoms, old = historical(s, int(x.id.nunique()))
    require(np.array_equal(who[index[:, 0]], who[index[:, 1]]) and
            np.unique(index).size == 2 * len(index), 'Pair integrity')
    selected = set(who[index[:, 0]])
    allowed = safe(selected, atoms)
    if not positive:
        require(selected == allowed == old and (len(index), len(selected), sig) == OLD[s],
                'Different negative pairs')
    index = index[np.isin(who[index[:, 0]], list(allowed))]
    index = index[np.argsort(index[:, 0])]
    require(len(allowed) >= 11, 'Insufficient safe people')
    _, g = np.unique(who[index[:, 0]], return_inverse=True)
    states = x[['int_pleasure', 'int_activity']].to_numpy(float)[index]
    pooled = np.sqrt(states.var(0).mean(0))
    smd = (states[:, 0] - states[:, 1]).mean(0) / pooled
    require(np.isfinite(smd).all(), 'Zero state dispersion')
    standardized = (states - states.mean((0, 1))) / states.std((0, 1))
    label = 'negative' if not positive else 'comfort' if s == '0057' else 'proxy'
    meta = dict(source=s, contrast=label, pairs=len(g), people=len(allowed),
                trimmed=selected != allowed, balance=smd.tolist(), identity=digest(index.tolist()))
    return meta, index, g, standardized


def calibrate(states, g, positive, key, interval):
    signs = np.array([1, -1] if positive else [1, -1, 1])
    calls = []
    for world in (2, 3):
        minimum = []
        for diff, drawkey in panels(states, g, positive, world, key):
            bound = interval(diff * signs, g, drawkey)[:, 1]
            require(np.isfinite(bound).all(), 'Invalid synthetic panel')
            minimum.append(bound.min())
        require(len(minimum) == 200, 'Synthetic coverage')
        for dose in ([0.] if world == 2 else [0., .08, .15, .25]):
            calls.append(np.array(minimum) + dose > 0.)
    return np.array(calls)


def execute(unit, d, token, replay, pair, endpoints, interval):
    p, t = d / 'cell-controls.json', d / 'cell-estimates.json'
    if not replay:
        tables = {s: load(s) for s in DIARIES}
        designs = {}
        controls, negative = [], []
        for positive in (False, True):
            for s in DIARIES:
                record, index, g, axes = layout(tables[s], s, positive, pair)
                designs[s, positive] = index, g
                flags = calibrate(axes, g, positive, seed(s, positive), interval)
                counts = flags.sum(1).tolist()
                supported = record['people'] >= 20 and max(map(abs, record['balance'])) < .05
                controls.append(dict(**record, counts=counts, qualified=supported and gate(counts)))
                if not positive:
                    negative.append(flags)
        joint = np.logical_and(*negative).sum(1).tolist()
        passed = gate(joint) and all(row['qualified'] for row in controls)
        freeze(p, dict(token=token, controls=controls, joint=joint, passed=passed))
        estimates = []
        for (s, pos), (index, g) in designs.items():
            outcomes = endpoints(tables[s], s, pos)[index]
            ci = interval(outcomes[:, 0] - outcomes[:, 1], g, seed(s, pos))
            require(np.isfinite(ci).all(), 'Invalid estimate')
            estimates.append(ci.tolist())
        freeze(t, dict(token=token, controls_sha256=filehash(p), estimates=estimates))
    bank, result = read(p), read(t)
    require(bank['token'] == result['token'] == token and
            filehash(p) == result['controls_sha256'], 'Calibration checkpoint')
    rows = [dict(**a, estimates=b) for a, b in zip(bank['controls'], result['estimates'], strict=True)]
    return dict(unit=unit, sample=4, rows=rows, joint=bank['joint'], passed=bank['passed'],
                limit='Same-interaction associations. The 0056 mirror is unavailable.')
