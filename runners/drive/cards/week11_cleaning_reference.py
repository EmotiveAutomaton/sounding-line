"""Compare mood predictions with a player's own earlier cleaning rate (Week 11 §4).

DESIGN CHECK (2026-12-10). Lessons read: LESSONS sections 2–5 and CONTROLS section 1.
Gates, null/alternative/direction: under the null an extra rate term adds no
held-out skill or its apparent gain recurs after a within-session shuffle.
Under the alternative it improves prediction in other sessions above both bases.
The failure direction is a false preferred-rate reading from a weight's sign
alone or a shuffle that moves observations into the padded ends of sessions.
Verdict bands per arm, exhaustive: insufficient repeat-session support or
constant ratings yield void. Otherwise report gains, intervals, shuffled
passes and weights descriptively. The source-matched calibration measured
the older-weight margin only. It cannot certify a prediction-skill margin.
"""
from pathlib import Path

import numpy as np

from runners.stage14.common import atomic, filehash, read
from . import week11_bundle as bundle, week11_cleaning as cleaning

UNIT = 'PSL1-pws-pairs'
BASES = {'lsb': ['level', 'slope', 'bend'], 'fsb': ['lags', 'tail', 'slope', 'bend']}


def design(unit):
    if unit != UNIT:
        raise ValueError(unit)
    spec = cleaning.design('GEN3-pws-kernel')
    spec['inputs'].append(Path(__file__))
    spec.update(requires=['GEN3-pws-bind', 'GEN3-pws-kernel', 'CAL4-GEN3-pws'],
                cap=8000, peak=3.5)
    return spec


def features(op, histories):
    # Section 4 specifies progress per minute. Average real preceding intervals
    # within the same session, including intervals without a mood question.
    h = histories
    blocks = op.features(h.signals, h.after, .5, K=4, first=2, streams=['progress'])
    rates = h.signals[:, :, 0]
    past = np.cumsum(rates, axis=1) - rates
    prior_n = np.arange(rates.shape[1])
    running = np.divide(past, prior_n, out=np.full_like(past, np.nan), where=prior_n > 0)
    at_rating = h.after[:, 2:] - 1
    reference = np.take_along_axis(running, at_rating, axis=1)
    current = np.take_along_axis(rates, at_rating, axis=1)
    blocks['run'] = reference[:, :, None]
    blocks['peak'] = np.abs(current - reference)[:, :, None]
    return blocks


def shuffled(column, valid, seed):
    """Permute only rated, jointly eligible rows inside each actual session."""
    rng = np.random.default_rng(seed)
    result = column.copy()
    for row, mask in enumerate(valid):
        result[row, mask] = rng.permutation(column[row, mask])
    return result


def eligible_people(h, y, blocks):
    keep = np.isfinite(y)
    for name in (*BASES['fsb'], 'level', 'run', 'peak'):
        keep &= np.isfinite(blocks[name]).all(axis=2)
    counts = [np.bincount(h.person[h.half == half], weights=keep[h.half == half].sum(axis=1),
                          minlength=int(h.person.max()) + 1) for half in (0, 1)]
    people = np.flatnonzero((counts[0] >= 2) & (counts[1] >= 2))
    return keep & np.isin(h.person, people)[:, None], len(people)


def fixture():
    op = bundle.operator('kernel')
    rates = np.array([[5., 2., 8., 9., 1., 4.], [1., 3., 5., 6., 2., 7.]])
    clock = np.array([[1, 2, 4, 5, 6], [1, 2, 3, 4, 4]])
    y = np.array([[1., 3., 5., 2., 1.], [4., 3., 2., 1., np.nan]])
    h = cleaning.Histories(rates[:, :, None], y, clock, np.array([6, 4]), np.array([0, 0]), np.array([0, 1]))
    blocks = features(op, h)
    np.testing.assert_allclose(blocks['run'][0, :, 0], [5., 6., 5.])
    np.testing.assert_allclose(blocks['peak'][0, :, 0], [4., 5., 1.])
    valid, people = eligible_people(h, y[:, 2:], blocks)
    assert people == 1 and valid.tolist() == [[True, True, True], [True, True, False]]
    column = blocks['run']
    perm = shuffled(column, valid, 42)
    for row, mask in enumerate(valid):
        np.testing.assert_equal(np.sort(column[row, mask, 0]), np.sort(perm[row, mask, 0]))
        np.testing.assert_equal(column[row, ~mask], perm[row, ~mask])
    rates[0, 3] = 99.
    assert features(op, h)['run'][0, 0, 0] == 5.
    return dict(earlier_intervals_only=True, both_halves_required=True, padding_excluded=True)


def run(unit, directory, mode):
    if (unit, mode) != (UNIT, 'execute'):
        raise ValueError((unit, mode))
    op = bundle.operator('kernel')
    h = cleaning.source()
    blocks = features(op, h)
    y = h.y[:, 2:]
    valid, people = eligible_people(h, y, blocks)
    y = np.where(valid, y, np.nan)
    out = dict(unit=unit, people_before=len(np.unique(h.person)), sessions_before=len(h.person),
               people=people, sessions=int(valid.any(axis=1).sum()), ratings=int(valid.sum()), panels={},
               calibration='CAL4-GEN3-pws measured a kernel-weight margin. These skill contrasts are descriptive.')
    for term in ('run', 'peak'):
        models = dict(BASES)
        pairs = [(base + '_' + term, base) for base in BASES]
        models.update({larger: BASES[base] + [term] for larger, base in pairs})
        def compare(blocks_to_fit):
            return op.gains(y, blocks_to_fit, models, h.person, h.half, pairs=pairs,
                            B=2000, seed=42, min_gain=.002)
        fit = compare(blocks)
        if fit['n_people'] != people or fit['n_obs_used'] != int(valid.sum()):
            raise ValueError('Held-out support differs from reviewed eligibility')
        panel = dict(fit=fit, shuffles=None, weights={})
        if not fit['void']:
            ck = directory / (term + '-shuffle.json')
            counts = read(ck) if ck.is_file() else dict(done=0, met={key: 0 for key in fit['diff']})
            for draw in range(counts['done'], 200):
                perm = shuffled(blocks[term], valid, [42, 11, draw])
                alt = compare({**blocks, term: perm})
                if alt['void'] or alt['n_obs_used'] != fit['n_obs_used'] or alt['n_people'] != people:
                    raise ValueError('Within-session shuffle changed held-out support')
                for key, reading in alt['diff'].items():
                    counts['met'][key] += int(reading['verdict'] == 'met')
                counts['done'] = draw + 1
                if counts['done'] % 10 == 0:
                    atomic(ck, counts)
            panel['shuffles'] = counts
            for larger, _ in pairs:
                selected = {k: blocks[k] for k in models[larger]}
                panel['weights'][larger] = op.weights(y, selected, h.person, h.half, B=2000, seed=42)
        out['panels'][term] = panel
    atomic(directory/'execute_SUMMARY.json', out)


def check(unit, directory):
    path = directory/'execute_SUMMARY.json'
    result = read(path)
    if result['unit'] != unit or set(result['panels']) != {'run', 'peak'}:
        raise ValueError('Missing cleaning-game comparison')
    files = [path]
    for term, panel in result['panels'].items():
        if not panel['fit']['void']:
            ck = directory/(term+'-shuffle.json')
            if panel['shuffles'] != read(ck) or panel['shuffles']['done'] != 200:
                raise ValueError('Incomplete within-session shuffles')
            files.append(ck)
    return {p.name: filehash(p) for p in files}
