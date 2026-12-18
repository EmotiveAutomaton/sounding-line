"""Reconstruct two adjusted CoAuthor pause slopes from frozen numeric rosters.

DESIGN CHECK. LESSONS 2 through 5. Reproduction requires the same three
decimals in either direction, with both writer and word counts unchanged.
The target slope must be estimable. A missing session or clock is an error.
A large between-session shift must not masquerade as a within-session slope.
"""
from collections import defaultdict
import gzip
import json
from pathlib import Path

import numpy as np
from scipy.optimize import minimize_scalar

from runners.stage14.common import filehash, read
from . import week12 as w, week12_inventory as inv
from .week11_r44_common import summary

FILES = {'SL-D33': 'D33_INTERMEDIATES.json.gz', 'SL-EV1': 'DETAIL.json.gz'}
CONTROLS = ('population_surprisal', 'length', 'log_frequency',
            'sentence_start', 'after_punctuation')


def unique(pins, name):
    path, = [p for p in pins if p.name == name]
    return path


def design(bound):
    from .week12_hard import LIST
    key, leg, fit, ref, pins, public, review = bound
    if leg not in ('replay','halves') or read(public)['aggregate']['decision'] != 'kept':
        raise ValueError('Unregistered adjusted fit')
    unique(pins, FILES[key])
    if key == 'SL-D33':
        unique(pins, 'P6_INDEX.json')
    return w.plan(fit['source'], pins, [LIST], 1200, 2.8,
                  [Path(__file__), Path(inv.__file__), public, review])


def unpack(path):
    with gzip.open(path, 'rt', encoding='utf8') as stream:
        return json.load(stream)


def clocks(index, needed):
    times = {}
    for entry in read(index):
        k = entry['session']
        if k not in needed:
            continue
        path = (index.parent / entry['file']).resolve()
        path.relative_to(index.parent.resolve())
        if k in times or filehash(path) != entry['sha256']:
            raise ValueError('Duplicate or changed session')
        data = unpack(path)
        elapsed = (data['end_at'] - data['timestamp']) / 1000
        if elapsed < 0:
            raise ValueError('Invalid session clock')
        times[k] = (elapsed, sum(bool(v['is_word']) for v in data['words']))
    if set(times) != needed:
        raise ValueError('Missing session')
    return times


def positions(rows, metadata):
    cols = np.log1p([(r['index'], *metadata[r['session']]) for r in rows])
    scale = cols.std(axis=0)
    if (scale == 0).any() or not np.isfinite(cols).all():
        raise ValueError('Clock has no support')
    return (cols - cols.mean(axis=0)) / scale


def centered(matrix, sessions):
    result = matrix.copy()
    for indices in sessions.values():
        result[indices] -= result[indices].mean(axis=0)
    return result


def prepare(rows, index):
    sessions, writers = defaultdict(list), defaultdict(list)
    for i, r in enumerate(rows):
        sessions[r['session']].append(i)
        writers[r['writer']].append(i)
    for indices in sessions.values():
        if len({rows[i]['writer'] for i in indices}) != 1:
            raise ValueError('Ambiguous session')
    common = np.array([[r[c] for c in CONTROLS] for r in rows], float)
    personal = np.array([r['personal_surprise'] for r in rows], float)
    pause = np.array([r['log_pause'] for r in rows], float)
    if index is not None:
        extra = positions(rows, clocks(index, set(sessions)))
        data = np.column_stack((personal, np.ones(len(rows)), common, extra, pause))
    else:
        depart = [r['departure'] for r in rows]
        order = np.log1p([r['index'] for r in rows])
        data = centered(np.column_stack((depart, common, personal, order, pause)), sessions)
    if not np.isfinite(data).all():
        raise ValueError('Incomplete word projection')
    return [data[ix] for ix in writers.values()]


def components(groups):
    # Split the joint predictor/response cross-products into orthogonal
    # within-writer contrasts and one independent mean per writer.
    n = np.array([len(x) for x in groups])
    means = np.array([x.mean(axis=0) for x in groups])
    differences = [x - m for x, m in zip(groups, means)]
    return n, np.array([x.T @ x for x in differences]), means


def slope(parts, counts, mixed):
    n, within, means = parts
    base = np.einsum('i,ijk->jk', counts, within)
    weight = counts * n
    size = weight.sum()

    def profile(ratio):
        div = 1 + n * ratio
        joint = base + means.T @ ((weight / div)[:, None] * means)
        active = np.flatnonzero(np.diag(joint)[:-1] > 1.e-10)
        if not len(active) or active[0] != 0:
            raise ValueError('No primary support')
        gram = joint[np.ix_(active, active)]
        rhs = joint[active, -1]
        scale = np.sqrt(gram.diagonal())
        gram = gram / np.outer(scale, scale)
        if np.linalg.matrix_rank(gram, tol=1.e-9) != len(active):
            raise ValueError('Unidentified pause coefficient')
        beta = np.linalg.solve(gram, rhs / scale) / scale
        rss = max(joint[-1, -1] - rhs @ beta, np.finfo(float).tiny)
        return size * np.log(rss / size) + counts @ np.log(div), beta[0]

    best = profile(0.)
    if mixed:
        optimum = minimize_scalar(lambda t: profile(np.exp(t))[0],
                                  bounds=(-15., 15.), method='bounded',
                                  options={'xatol': 1.e-7})
        if not optimum.success:
            raise ValueError('Variance profile did not converge')
        candidate = profile(np.exp(optimum.x))
        if candidate[0] < best[0]:
            best = candidate
    return best[1]


def fixture():
    v = np.array([-2., -1., 0., 1., 2.])
    noise = np.array([1., -2., 2., -2., 1.])
    groups = [np.column_stack((v, np.ones(5), .7*v + noise + off))
              for off in (-10., 0., 3., 5.)]
    assert np.isclose(slope(components(groups), np.ones(4), True), .7)
    groups = [centered(a, {0: list(range(5))}) for a in groups]
    assert np.isclose(slope(components(groups), np.array([1, 0, 1, 2]), False), .7)
    flipped = [a * [-1, 1, 1] for a in groups]
    assert np.isclose(slope(components(flipped), np.ones(4), False), -.7)
    try:
        slope(components([np.zeros_like(a) for a in groups]), np.ones(4), False)
    except ValueError:
        pass
    else:
        raise AssertionError('Missing primary accepted')
    clock = positions([dict(index=i, session=i) for i in (0, 1)], {0:(1, 3), 1:(4, 5)})
    assert np.allclose(clock, [[-1]*3, [1]*3])
    return dict(mixed=True, session=True, signed=True, support=True, clock=True)


def run(bound, u, d, classify):
    key, _, fit, ref, pins, _, _ = bound
    mixed = key == 'SL-D33'
    rows = unpack(unique(pins, FILES[key]))['rows']
    groups = prepare(rows, unique(pins, 'P6_INDEX.json') if mixed else None)
    n = len(groups)
    if (len(rows), n) != (ref['words'], ref['people']):
        raise ValueError('Writer or word roster changed')
    if bound[1]=='halves':
        from .week12_hard import half
        results=[dict(label='Filed estimate',val=ref['estimate'],iv=ref['interval'],n=n,unit='writers',obs=len(rows))]
        for j in (0,1):
            subset=[r for r in rows if half(r['writer'])==j]
            sample=prepare(subset,unique(pins,'P6_INDEX.json') if mixed else None)
            point=slope(components(sample),np.ones(len(sample)),mixed)
            results.append(dict(label='Writer half '+str(j),val=point,n=len(sample),unit='writers',obs=len(subset)))
        if sum(r['n'] for r in results[1:])!=n:
            raise ValueError('Nonexclusive writer halves')
        kept=all(np.sign(r['val'])==np.sign(ref['estimate']) for r in results[1:])
        summary(d,u,source=fit['source']+'.',sample='Original scored words, with all sessions of each writer together.',
                method=('Refit the log pause slope for personal surprise with a random writer intercept and controls for log position, word count and session duration.' if mixed else
                        'Refit the log pause slope for departure from the predicted word, centering within session and controlling for personal surprise and log word position.')+
                       ' Adjust for population surprisal, word length, frequency, sentence start and preceding punctuation.',
                decision='sign kept' if kept else 'sign changed',
                basis='Use the first SHA-256 byte of the writer key. Only direction is compared.',
                limit='Pause duration includes activities outside the measured writing decision.',quantities=results)
        return
    parts = components(groups)
    point = slope(parts, np.ones(n), mixed)
    rng = np.random.default_rng(451824)
    draws = [slope(parts, c, mixed) for c in rng.multinomial(n, np.full(n, 1/n), size=2000)]
    sizes = dict(n=n, unit='writers', obs=len(rows))
    method = ('Estimate the log pause slope for personal surprise with a random writer intercept. Include standardized log word position, session duration and word count.'
              if mixed else 'Estimate the log pause slope for departure from the predicted word. Center every column by session, including log word position and personal surprise.')
    summary(d, u, source=fit['source']+'.', sample='All evaluation words in the original scored roster.',
            method=method+' Both the target and log pause are adjusted for population surprisal, word length, log frequency, sentence start and preceding punctuation.',
            basis='Compare point estimates to three decimal places. The independent 95% interval resamples whole writers 2,000 times and refits the model.',
            decision='reproduces' if classify(point, ref['estimate'], False) else 'differs',
            limit='The same writing sessions supply both estimates. A pause can reflect several activities.'+
                  (' Total duration and word count use the completed session.' if mixed else ''),
            quantities=[dict(label='Filed estimate', val=ref['estimate'], iv=ref['interval'], **sizes),
                        dict(label='Independent replay', val=point, iv=np.quantile(draws,[.025,.975]), **sizes)])
