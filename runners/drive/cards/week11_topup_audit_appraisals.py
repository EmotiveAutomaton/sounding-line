"""Round 43 IN1 audit. Deal whole writers' intensity profiles within prompt rosters.

Design check (LESSONS 2, 3 and 5). Person-level offsets disappear in the
within-writer fit. A deal retains prompt counts and all scores of a donor.
With no matched simulated instrument a positive excess remains inconclusive.
"""
from collections import defaultdict
from pathlib import Path

import numpy as np
import pandas as pd

from runners.stage14.common import read
from . import week5_in as original
from . import week11_topup_audit_fit as router, week11_topup_taud as audit
from . import week11_topup_worlds as worlds

DIRECTORY = audit.ROOT.parent / 'drive-week5-20261107/IN1'
PUBLIC = audit.STAGE / 'WEEK5/IN1_PRIMARY.json'
FOCAL = len(original.PRIMARY)


def arrays(frame):
    xs, ys, writers = [], [], []
    for index, label in enumerate(original.PRIMARY):
        part = frame.loc[frame.emotion.eq(label)].sort_values('text_id', kind='stable')
        signs = original.PROFILES[label]
        signed = original.standardize(part[list(signs)]) * np.array(list(signs.values()))
        trigger = original.standardize(signed.mean(axis=1))
        controls = original.standardize(np.column_stack((
            part.unpleasantness, part.confidence, part[original.STYLE].mean(axis=1))))
        prompts = np.zeros((len(part), FOCAL))
        prompts[:, index] = 1
        xs.append(np.column_stack((prompts, trigger, controls)))
        ys.append(original.standardize(part.intensity))
        writers.extend(part.prolific_id)
    return np.vstack(xs), np.concatenate(ys), np.asarray(writers)


def roster_matrices(ids, prompts):
    by_writer = defaultdict(list)
    for i, writer in enumerate(ids):
        by_writer[writer].append(i)
    strata = defaultdict(list)
    for writer in sorted(by_writer):
        rows = by_writer[writer]
        strata[tuple(prompts[rows])].append(rows)
    return [np.array(group, dtype=int) for group in strata.values()]


def deal(scores, matrices, rng):
    result = scores.copy()
    for group in matrices:
        result[group] = scores[group[rng.permutation(len(group))]]
    return result


def within(x, y, ids, draws=2000):
    _, inverse, counts = np.unique(ids, return_inverse=True, return_counts=True)
    keep = counts[inverse] >= 2
    if not keep.any():
        return {'status': 'no repeated writers', 'rows': 0, 'clusters': 0}
    # The centered prompt indicators sum to zero. Drop one reference prompt.
    data = np.column_stack((np.delete(x, FOCAL - 1, axis=1), y))
    sums = np.zeros((len(counts), data.shape[1]))
    np.add.at(sums, inverse, data)
    centered = (data - sums[inverse] / counts[inverse, None])[keep]
    contrast = np.zeros(centered.shape[1] - 1)
    contrast[FOCAL - 1] = 1
    return original.clustered_fit(centered[:, :-1], centered[:, -1], ids[keep],
                                  contrast, draws=draws)


def fixture():
    ids = np.tile(np.arange(16), 4)
    labels = np.repeat(np.arange(4), 16)
    groups = roster_matrices(ids, labels)
    scores = 100 * ids + labels
    shuffled = deal(scores, groups, np.random.default_rng(43))
    assert not np.array_equal(shuffled, scores)
    assert np.array_equal(np.sort(shuffled[groups[0]], axis=0), np.sort(scores[groups[0]], axis=0))
    assert np.all(np.diff(shuffled[groups[0]], axis=1) == 1)
    rng = np.random.default_rng(73)
    x = np.column_stack((np.eye(4)[labels], rng.normal(size=(len(ids), 4))))
    for slope in (0., .4, -.4):
        result = within(x, ids + slope*x[:, FOCAL], ids, draws=30)
        assert result['status'] == 'ok' and abs(result['estimate'][0] - slope) < 1e-10


def design():
    fixture()
    prior, plan = read(PUBLIC), read(DIRECTORY/'PLAN.json')
    source = Path(plan['inputs']['generation'])
    original_code = Path(original.__file__)
    expected = {DIRECTORY/'COMPLETE.json': prior['source_complete_sha256'],
                DIRECTORY/'PLAN.json': prior['source_plan_sha256'], source: plan['pins'][str(source)],
                original_code: plan['pins'][str(original_code)]}
    return dict(source='Crowd-enVENT original numeric appraisal and intensity projection',
                peak=.8, cap=600, operations=['execute'], requires=['TAUD-class'],
                inputs=[Path(__file__), Path(router.__file__), Path(worlds.__file__), PUBLIC, *expected],
                expected=expected)


def run(unit, directory):
    path = read(DIRECTORY/'PLAN.json')['inputs']['generation']
    columns = {'emotion','text_id','prolific_id','intensity','confidence','unpleasantness',*original.STYLE}
    for label in original.PRIMARY:
        columns.update(original.PROFILES[label])
    frame = pd.read_parquet(path, columns=sorted(columns))
    if frame.text_id.duplicated().any() or frame.prolific_id.isna().any():
        raise ValueError('Unbound response or writer')
    x, y, ids = arrays(frame)
    prior = read(PUBLIC)['result']
    ref = prior['estimate'][0]
    if (len(y) != prior['rows'] or len(set(ids)) != prior['clusters']
            or np.linalg.matrix_rank(x) != x.shape[1]):
        raise ValueError('Original support or rank differs')
    weights = np.linalg.pinv(x)[FOCAL]
    observed = float(weights @ y)
    if not np.isclose(observed, ref, atol=1e-10, rtol=0):
        raise ValueError('Original slope differs')
    groups = roster_matrices(ids, np.argmax(x[:, :FOCAL], axis=1))
    movable = sum(len(g) for g in groups if len(g) > 1)
    if movable == 0:
        raise ValueError('No writer score profile can move')
    rng = np.random.default_rng(43)
    null = [float(weights @ deal(y, groups, rng)) for _ in range(200)]
    lo, hi = np.quantile(null, [.025,.975])
    repeated = within(x, y, ids)
    worlds.summary(directory, unit, people=prior['clusters'], reports=len(y),
                   original=dict(effect=ref, ci95=prior['interval'][0]), null95=[lo,hi],
                   excess=observed-hi, deals=200, movable=movable, strata=len(groups),
                   within=repeated, reading='gone' if observed <= hi else 'could not say',
                   world='No made world for this whole-writer reassignment of the four original prompts.',
                   limit='Both ratings came from the same writer on the same form. Only repeat writers inform the within-writer comparison. Prompt rosters without another donor stay fixed.')
