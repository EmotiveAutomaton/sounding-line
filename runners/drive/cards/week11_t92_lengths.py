"""Exploratory paired T92 check on the added value of appraisal.

DESIGN CHECK (2026-12-15). Lessons read: sections 2 and 3, paired support,
menu balance and known answers. Under the null, two extra constant appraisal
columns give identical probabilities and zero gain. Under the alternative
the extra columns improve held-out purpose ranks after conditioning on both
lengths. Both models use the same five author folds, regularization and test
events. Positive lower bound supports incremental prediction; negative upper
bound indicates worse prediction; all other intervals leave it unresolved.
"""
from pathlib import Path

import numpy as np
from runners.stage14.common import read, filehash, freeze
from . import week11_t92_meter as parent

UNIT = 'T92-meter-length-only'
ORIGINAL = parent.parent.gear.ROOT / 'T92-meter'


def design(unit):
    if unit != UNIT:
        raise ValueError('Unregistered follow-up')
    info = parent.design(parent.UNIT)
    info['inputs'].extend([Path(parent.__file__), ORIGINAL/'execute_SUMMARY.json'])
    info.update(cap=60, requires=['T92-export', 'T92-meter'])
    return info


def fixture():
    authors = np.repeat(np.arange(10), 8)
    y = np.tile(np.arange(8), 10)
    lengths = np.column_stack((y, y ** 2))
    extended = np.column_stack((lengths, np.ones(len(y))))
    base = parent.predict(y, parent.folds_for(lengths, authors))
    full = parent.predict(y, parent.folds_for(extended, authors))
    np.testing.assert_array_equal(base, full)
    return dict(constant_column_increment=0, folds=5)


def run(unit, directory, mode):
    if unit != UNIT or mode != 'execute':
        raise ValueError('Unexpected operation')
    X, y, authors, _, _, _ = parent.inputs()
    fit = parent.predict(y, parent.folds_for(X, authors))
    lengths = parent.predict(y, parent.folds_for(X[:, (0, 2)], authors))
    if not np.isclose(fit.mean(), read(ORIGINAL/'execute_SUMMARY.json')['intervals']['meter']['est']):
        raise ValueError('Four-feature parent accuracy differs')
    groups = [np.flatnonzero(authors == a) for a in np.unique(authors)]
    picks = np.random.default_rng(20261215).integers(len(groups), size=(2000, len(groups)))
    sizes = np.array([len(g) for g in groups])[picks].sum(axis=1)
    intervals = {}
    for name, score in [('full', fit), ('lengths', lengths), ('added', fit-lengths)]:
        totals = np.array([score[g].sum() for g in groups])
        lo, hi = np.quantile(totals[picks].sum(axis=1)/sizes, [.025, .975])
        intervals[name] = dict(est=float(score.mean()), lo=float(lo), hi=float(hi))
    added = intervals['added']
    reading = ('appraisal added prediction' if added['lo'] > 0 else
               'accuracy fell with appraisal' if added['hi'] < 0 else 'could not distinguish')
    freeze(directory/'execute_SUMMARY.json', dict(unit=unit, events=len(y), authors=len(groups),
           intervals=intervals, reading=reading, draws=len(picks)))


def check(unit, directory):
    path = directory/'execute_SUMMARY.json'
    s = read(path)
    if s['unit'] != unit or (s['events'], s['authors'], s['draws']) != (616, 86, 2000):
        raise ValueError('Paired roster or precision differs')
    t = s['intervals']
    if not np.isclose(t['full']['est']-t['lengths']['est'], t['added']['est']):
        raise ValueError('Paired difference differs from marginals')
    return {path.name: filehash(path)}
