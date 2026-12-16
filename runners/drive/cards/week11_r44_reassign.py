"""Next UNUL controls in original report order. No inputs opened at import.

DESIGN CHECK (2026-12-15)
Lessons read: LESSONS sections 2 to 5, L73 and L132.
Gates, null/alternative/direction: a shuffled alignment should lose a planted
contrast but preserve each person's support. Under the alternative the signed
historical interval can clear the absolute 95th percentile. Failure direction:
moving separate columns of one response can shrink the null and bias retention
upward. Move whole vectors together. Compare all refits on the original roster.
Verdict bands per arm, exhaustive: strictly outside either boundary kept, inside
both boundaries gone, overlap could not say. Refuse a changed point or roster.
No earlier bundle supplies a source-count simulator for these quantities. The
fixed synthetic fixtures test the operator, not population uncertainty.
"""
from pathlib import Path
import numpy as np
import pandas as pd

from runners.stage14.common import read, filehash
from . import week11_topup_audit_ordinal as ordinal, week11_topup_audit_in13a as profiles
from . import week11_topup_audit_es1 as diary
from .week11_r44_common import design_for, result, summary

ORDER = ('TR1-carry', 'IN11', 'IN12', 'IN13A', 'ES1a-0057', 'ES1c-0057',
         'ES1e-0057', 'ES1-table-0057', 'ES1a-0056', 'ES1c-0056')
PREVIOUS = dict(zip(ORDER[1:], ORDER[:-1], strict=True))


def design(unit):
    key = unit.removeprefix('UNUL-SL-')
    ancestor = 'TAUD-SL-' + key
    operator = diary if key.startswith('ES1') else profiles if key == 'IN13A' else ordinal
    ref = operator.design(ancestor)
    pins = {p: filehash(p) for p in [*ref['inputs'], Path(__file__)]}
    pins.update(ref['expected'])
    return design_for(ref['source'], [ancestor, 'UNUL-SL-'+PREVIOUS[key]],
                      pins, cap=ref['cap'], peak=ref['peak'])


def slope(x, y):
    beta, _, rank, _ = np.linalg.lstsq(x, y, rcond=1e-11)
    if rank != x.shape[1]:
        raise ValueError('Writer slope is not identified')
    return float(beta[1])


def ordinal_sample(key, p, rng):
    x, y, ids = p['x'], p['y'], p['people']
    if key == 'IN11':
        j = p['index_column']
        groups = ordinal.donor.roster_matrices(ids, np.argmax(x[:, :j], axis=1))
        estimate = ordinal.contrast(x, y, j)
        draws = [ordinal.contrast(x, ordinal.donor.deal(y, groups, rng), j) for _ in range(200)]
    else:
        _, first, inverse = np.unique(ids, return_index=True, return_inverse=True)
        values = x[first, 1]
        if not np.array_equal(values[inverse], x[:, 1]):
            raise ValueError('Instability score varies within a writer')
        estimate = slope(x, y)
        work = x.copy()
        draws = []
        for _ in range(200):
            work[:, 1] = rng.permutation(values)[inverse]
            draws.append(slope(work, y))
    return estimate, np.asarray(draws)


def paired_profile_sample(x, y, z, ids, signs, rng):
    groups = profiles.donor.roster_matrices(ids, np.zeros(len(ids)))
    indices = np.arange(len(ids))
    estimates = profiles.coefficients(x, y, z) * signs
    draws = []
    for _ in range(200):
        perm = profiles.donor.deal(indices, groups, rng)
        draws.append(profiles.coefficients(x, y[perm], z[perm]) * signs)
    return estimates.ravel(), np.array(draws).reshape(200, -1)


def measured(name, prior, observed, draws, n, rows, verdict):
    values = np.asarray(draws)
    lo, hi = prior['interval']
    if (values.shape != (200,) or not np.isfinite(values).all() or not np.isfinite([lo, hi]).all()
            or lo > hi or not np.isclose(observed, prior['estimate'], rtol=0, atol=1e-9)
            or prior['people'] != n or prior.get('observations', prior.get('occasions')) != rows):
        raise ValueError('Historical estimate, interval or roster mismatch for ' + name)
    margin = float(np.quantile(np.abs(values), .95))
    return dict(name=name, people=n, observations=rows, estimate=prior['estimate'],
                interval=[lo, hi], margin=margin, median=float(np.median(values)),
                reading=verdict(lo, hi, margin))


def appraisals(key, prior, verdict):
    rng = np.random.default_rng(0)
    if key != 'IN13A':
        _, folder, _ = ordinal.paths('TAUD-SL-' + key)
        frame = pd.DataFrame(read(folder/'output/TABLE.json')['rows'])
        if key == 'IN11':
            p = ordinal.cross.prepare(frame)
            name = 'Suddenness and remedy crossover'
        else:
            table, _ = ordinal.trait.fixed_table(frame)
            p = ordinal.trait.design(table, ordinal.trait.NEGATIVE)
            name = 'Intensity per instability point'
        observed, draws = ordinal_sample(key, p, rng)
        return [measured(name, prior, observed, draws, len(np.unique(p['people'])), len(p['y']), verdict)]
    f = profiles.confirmation()
    people = f.prolific_id.nunique()
    rows = read(profiles.FIT/'output/RESULT.json')['table']
    sequence = [(label, item) for label in profiles.LABELS for item in profiles.ITEMS]
    if ([(r['label'], r['item']) for r in rows] != sequence or not all(r['supported'] for r in rows)
            or [(r['label'], r['item']) for r in prior['panels']] != sequence or len(sequence) != 273):
        raise ValueError('Original appraisal panel differs')
    x = np.column_stack([f.emotion.eq(k) for k in profiles.LABELS]).astype(float)
    scale = rows[:len(profiles.ITEMS)]
    y = np.column_stack([(f[k]-r['scale_mean'])/r['scale_SD'] for k, r in zip(profiles.ITEMS, scale, strict=True)])
    z = np.column_stack([(f[r['style']].mean(axis=1)-r['style_mean'])/r['style_SD'] for r in scale])
    signs = np.array([r['direction'] for r in rows]).reshape(x.shape[1], y.shape[1])
    point, draws = paired_profile_sample(x, y, z, f.prolific_id.to_numpy(), signs, rng)
    return [measured(' / '.join(sequence[j]), dict(r, people=prior['people'], observations=prior['observations']),
                     point[j], draws[:, j], people, len(f), verdict) for j, r in enumerate(prior['panels'])]


def diary_cells(key, prior, verdict):
    unit = 'TAUD-SL-' + key
    old = {(r['panel'], r['contrast']): r for r in prior['panels']}
    cells = []
    for folder in diary.parents(unit):
        plan = read(folder/'PLAN.json')
        intake, panel = diary.es.load(plan['inputs'], plan['config'])
        spec = diary.es.handler.bind_config(panel, intake)
        frames = diary.es.source.selected_frames(plan['inputs']['source_path'], panel['source_pin'],
                                                  panel['member'], 'ES1', panel['missing_tokens'])
        people, _ = diary.es.source.interaction_people(frames, panel['member'], panel['missing_tokens'])
        groups = diary.eligible(people, spec['x'], spec['y'])
        n = sum(len(x) for x, _ in groups)
        names = read(folder/'output/execute/ENGINE_RESULT.json')['names']
        def select(beta):
            if unit == diary.TABLE:
                return beta[0]
            fit = diary.es.core.es1_contrasts(beta, spec['y'])
            return np.array([fit[name] for name in names])
        observed = select(diary.permuted_fit(groups))
        rng = np.random.default_rng(0)
        draws = np.array([select(diary.permuted_fit(groups, rng)) for _ in range(200)])
        for j, name in enumerate(names):
            if unit != diary.TABLE and name != key.split('-')[0][-1]:
                continue
            pair = panel['panel'], name
            cells.append(measured(' / '.join(pair), old.pop(pair), observed[j],
                                  draws[:, j], len(groups), n, verdict))
    if old or len(cells) != len(prior['panels']) or not cells:
        raise ValueError('Unmatched registered diary contrast')
    return cells


def run(unit, directory, verdict):
    key = unit.removeprefix('UNUL-SL-')
    prior = result('TAUD-SL-' + key)
    method = diary_cells if key.startswith('ES1') else appraisals
    cells = method(key, prior, verdict)
    readings = {c['reading'] for c in cells}
    decision = next(iter(readings)) if len(readings) == 1 else 'could not say'
    limit = ('The reassignment checks chance at this sample size. The original design can still confound the association. '
             'Duration uses ordered categories.' if key == 'IN11' else
             'The two-item score varies between writers only. It does not measure duration.' if key == 'IN12' else
             'The original intervals are simultaneous. The chance margins are pointwise. No overall contrast was registered.'
             if key == 'IN13A' else 'A shared mood can influence both sides of a rating. The chance margins apply separately to each contrast.')
    summary(directory, unit, decision=decision, cells=cells, copies=200, limit=limit)


def fixture(verdict):
    """Run the same reassignment code on invented people and known signed effects."""
    rng = np.random.default_rng(123)
    ids = np.repeat(np.arange(100), 3)
    n = len(ids)
    x = np.column_stack([np.ones(n), rng.normal(size=(n, 3))])
    y = x @ np.array([[0, 0], [.2, -.2], [-.1, .1], [0, 0]])
    est, draws = ordinal_sample('IN11', dict(x=x, y=y, people=ids, index_column=1), rng)
    assert np.isclose(est, .6) and np.quantile(abs(draws), .95) < .2
    x[:, 1] = np.sin(ids)
    est, draws = ordinal_sample('IN12', dict(x=x, y=-x[:, 1], people=ids), rng)
    assert np.isclose(est, -1.) and np.quantile(abs(draws), .95) < .4
    z = rng.normal(size=(n, 2))
    labels = rng.integers(0, 2, (n, 1)).astype(float)
    point, draws = paired_profile_sample(labels, z + labels, z, ids, np.array([[1, -1]]), rng)
    assert np.allclose(point, [1, -1]) and np.max(np.quantile(abs(draws), .95, axis=0)) < .5
    diary.fixture()
    groups = []
    for _ in range(40):
        col = rng.normal(size=(12, 1))
        col -= col.mean(axis=0)
        groups.append((col, np.column_stack([col, -col])))
    null = np.asarray([diary.permuted_fit(groups, rng) for _ in range(200)])
    assert np.allclose(null[:, 0], -null[:, 1]) and np.quantile(abs(null), .95) < .2
    old = dict(people=40, occasions=480, estimate=-1., interval=[-1., -.9])
    assert measured('test', old, -1., null[:, 1, 0], 40, 480, verdict)['reading'] == 'kept'
    for args in [(40, 481, -1.), (41, 480, -1.), (40, 480, 1.)]:
        try:
            measured('test', old, args[2], null[:, 1, 0], *args[:2], verdict)
        except ValueError:
            continue
        raise AssertionError('Changed support or point accepted')
    return True
