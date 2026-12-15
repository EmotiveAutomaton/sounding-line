"""T92: can sentence length and pleasantness recover revision purpose?

DESIGN CHECK (2026-12-15). Lessons read: sections 2, 3 and 5. Bind the original
options and comparison roster, keep authors out of their own training folds,
and retain missing readings. Under the null of uninformative scores the meter
on a uniform four-choice menu has accuracy 1/4. Under the alternative the
correct label ranks higher on held-out authors. Within-author permutations
preserve each author's purpose frequencies and refit the same estimator.
Verdict bands per arm, exhaustive: an upper paired interval below zero
supports a reader advantage, a lower bound above zero supports a meter
advantage, otherwise direction is unresolved. No equivalence margin was set.
Original files retain menu size but omit the identities of unchosen decoys.
Integrate over the original uniform three-decoy design for the meter. Retain
the historical reader and blind responses as actually recorded.
"""
from collections import Counter
import json
from math import comb
from pathlib import Path

import numpy as np
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import GroupKFold
from sklearn.preprocessing import StandardScaler

from runners.stage14.common import filehash, freeze, read
from . import week11_topup_t92 as parent

UNIT = 'T92-meter'
EXPORT = parent.gear.ROOT / 'T92-export'
EXCHANGE = parent.gear.REPO.parents[1] / 'ToMpathy' / '.local/bench/T92-G62'
MANIFEST = EXCHANGE / 'G62-manifest.json'
SCORES = EXCHANGE / 'G62-codes.jsonl'
FIELDS = ('pleasantness', 'unpleasantness', 'self_responsblt', 'goal_support',
          'social_norms', 'other_responsblt', 'standards', 'suddenness')


def design(unit):
    if unit != UNIT:
        raise ValueError('Unknown meter unit')
    terminal = read(EXPORT / 'COMPLETE.json')
    m = read(MANIFEST)
    if (m['job'], m['consumer'], m['sourcePin'], m['file'], m['fields']) != (
            'G62', UNIT, terminal['results']['reader.jsonl'], SCORES.name, ['id', 'side', *FIELDS]):
        raise ValueError('Reader return does not match the blind export')
    expected = {EXPORT / k: v for k, v in terminal['results'].items()}
    expected.update({p: h for p, h in parent.PINS.items() if p.parent == parent.PREVIOUS})
    expected.update({MANIFEST: '3ac9f73b1cd87673ecf14c64170c51d21e844638f16264344d19763fddec382f',
                     SCORES: m['sha256']})
    return dict(inputs=[*expected, Path(parent.__file__)], expected=expected, operations=['execute'],
                source='ArgRewrite blind export and its verified local G62 return', cap=600, peak=.35,
                requires=['T92-export'])


def lines(path):
    with path.open(encoding='utf8') as stream:
        return [json.loads(line) for line in stream]


def inputs():
    key = sorted(lines(EXPORT/'local-key.jsonl'), key=lambda row: row['source_index'])
    blind = {r['id']: r for r in lines(EXPORT/'reader.jsonl')}
    scores = {}
    for row in lines(SCORES):
        token = (row['id'], row['side'])
        if token in scores or set(row) != {'id', 'side', *FIELDS}:
            raise ValueError('Duplicate side or unexpected output field')
        values = [row[k] for k in FIELDS]
        if not (all(v is None for v in values) or all(type(v) is int and 1 <= v <= 5 for v in values)):
            raise ValueError('Partial or out-of-scale appraisal')
        scores[token] = values[0]
    ids = [r['id'] for r in key]
    if (len(ids) != 616 or len(blind) != 616 or set(ids) != set(blind)
            or set(scores) != {(i, s) for i in ids for s in ('old', 'new')}):
        raise ValueError('Roster mismatch')
    X, blanks, missing = [], 0, 0
    for i in ids:
        features = []
        for side in ('old', 'new'):
            words = len(blind[i][side].split())
            pleasant = scores[i, side]
            if not words and pleasant is not None:
                raise ValueError('Appraisal for an empty sentence')
            blanks += int(words == 0)
            missing += int(words > 0 and pleasant is None)
            features.extend([words, np.nan if pleasant is None else pleasant])
        X.append(features)
    if len(scores) - missing - blanks != read(MANIFEST)['valid']:
        raise ValueError('G62 valid side count changed')
    truth = [r['purpose'] for r in key]
    authors = np.array([r['author'] for r in key])
    if len(np.unique(authors)) != 86 or sorted(Counter(truth).values()) != [77]*8:
        raise ValueError('Historical author or purpose distribution changed')
    arms = {}
    for arm in parent.ARMS:
        rows = sorted(lines(parent.PREVIOUS/f'fine_k4ub_{arm}_partial.jsonl'), key=lambda r: r['i'])
        if len(rows) != len(key) or any(
                (r['i'], r['truth'], r['author'], r['cands']) != (j, truth[j], authors[j], 4)
                for j, r in enumerate(rows)):
            raise ValueError('Historical four-choice roster mismatch')
        arms[arm] = np.array([r['truth'] == r['pick'] for r in rows], dtype=float)
    return np.array(X), np.unique(truth, return_inverse=True)[1], authors, arms, blanks, missing


def menu_scores(probability, y):
    # Average accuracy over all C(7,3) menus; break tied leaders uniformly.
    p = np.round(probability, 12)
    target = p[np.arange(len(y)), y, None]
    lower = (p < target).sum(axis=1)
    tied = (p == target).sum(axis=1) - 1
    return np.array([sum(comb(int(t), i)*comb(int(l), 3-i)/(1+i) for i in range(4))
                     / comb(p.shape[1]-1, 3) for l, t in zip(lower, tied)])


def folds_for(X, authors):
    folds = []
    for train, test in GroupKFold(n_splits=5).split(X, groups=authors):
        if set(authors[train]) & set(authors[test]):
            raise ValueError('Author leakage')
        imp = SimpleImputer(strategy='median').fit(X[train])
        scale = StandardScaler().fit(imp.transform(X[train]))
        folds.append((train, test, scale.transform(imp.transform(X[train])),
                      scale.transform(imp.transform(X[test]))))
    return folds


def predict(y, folds):
    scores = np.full(len(y), np.nan)
    for train, test, Xtrain, Xtest in folds:
        model = LogisticRegression(C=1., max_iter=1000).fit(Xtrain, y[train])
        if not np.array_equal(model.classes_, np.arange(8)):
            raise ValueError('A training fold lacks a purpose')
        scores[test] = menu_scores(model.predict_proba(Xtest), y[test])
    if not np.isfinite(scores).all():
        raise ValueError('Incomplete held-out predictions')
    return scores


def fixture():
    p = np.array([[1]*8, list(range(8)), list(range(8))])
    np.testing.assert_allclose(menu_scores(p, np.array([1, 7, 0])), [.25, 1, 0])
    people = np.repeat(np.arange(10), 8)
    truth = np.tile(np.arange(8), 10)
    X = np.eye(8)[truth]
    folds = folds_for(X, people)
    np.testing.assert_allclose(predict(truth, folds), 1)
    return dict(tied=.25, planted=1., folds=len(folds), authors_disjoint=True)


def run(unit, directory, mode):
    if unit != UNIT or mode != 'execute':
        raise ValueError('Unregistered meter operation')
    X, y, authors, arms, blanks, missing = inputs()
    folds = folds_for(X, authors)
    meter = predict(y, folds)
    groups = [np.flatnonzero(authors == a) for a in np.unique(authors)]
    rng = np.random.default_rng(20261215)
    picks = rng.integers(len(groups), size=(2000, len(groups)))
    sizes = np.array([len(g) for g in groups])[picks].sum(axis=1)
    intervals = {}
    for name, x in dict(meter=meter, **arms, meter_minus_reader=meter-arms['recovery'],
                        meter_minus_blind=meter-arms['blind']).items():
        totals = np.array([x[g].sum() for g in groups])
        lo, hi = np.quantile(totals[picks].sum(axis=1)/sizes, [.025, .975])
        intervals[name] = dict(est=float(x.mean()), lo=float(lo), hi=float(hi))
    shuffles = []
    for _ in range(200):
        shuffled = y.copy()
        for g in groups:
            shuffled[g] = rng.permutation(y[g])
        shuffles.append(float(predict(shuffled, folds).mean()))
    diff = intervals['meter_minus_reader']
    reading = ('reader ahead' if diff['hi'] < 0 else 'meter ahead' if diff['lo'] > 0
               else 'could not distinguish')
    freeze(directory/'execute_SUMMARY.json', dict(unit=unit, events=len(y), authors=len(groups),
           intervals=intervals, fold_counts=[len(test) for _, test, _, _ in folds],
           blank_sides=blanks, unanswered_nonempty=missing, valid_sides=int(np.isfinite(X[:,1::2]).sum()),
           shuffles=len(shuffles), shuffle_at_least_meter=int(np.count_nonzero(shuffles >= meter.mean())),
           shuffle_mean=float(np.mean(shuffles)), reading=reading))


def check(unit, directory):
    path = directory/'execute_SUMMARY.json'
    s = read(path)
    if (s['unit'] != unit or s['events'] != sum(s['fold_counts']) or len(s['fold_counts']) != 5
            or (s['events'], s['authors'], s['shuffles']) != (616, 86, 200)
            or s['valid_sides'] + s['blank_sides'] + s['unanswered_nonempty'] != 1232):
        raise ValueError('Incomplete return')
    for arm in parent.ARMS:
        ref = read(parent.PREVIOUS/f'fine_k4ub_{arm}.json')
        if not np.isclose(s['intervals'][arm]['est'], ref['accuracy']):
            raise ValueError('Reference score differs')
    return {path.name: filehash(path)}
