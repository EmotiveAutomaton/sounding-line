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

from . import week17_esm_cal as c, week17_addendum_match as match
from .week15 import digest, require


def inputs(unit):
    return [*c.inputs(unit), Path(match.__file__)]


def pair(x, s, positive):
    required = ['id', 'communication', 'int_pleasure', 'int_activity', *c.AGENCY]
    if s == '0057':
        required += ['beh_help']
    if positive:
        required += ['status_respected', 'comfort' if s == '0057' else 'beh_unfriendly']
    else:
        required += c.EVENT + c.PUSH + c.WITHDRAW
    f = x.loc[x.interaction.eq(1)].dropna(subset=required).copy()
    if not positive:
        p, q, r, t = c.EVENT
        f['side'] = f[p] + f[q] - f[r] - f[t]
        f = f[f.side.ne(0)].copy()
    keys = f[['id', 'communication']].copy()
    cutoff = {}
    for k in ['int_pleasure', 'int_activity']:
        cuts = np.quantile(f[k], np.arange(1, 10) / 10)
        keys[k] = np.searchsorted(cuts, f[k])
        cutoff[k] = cuts[4]
    if positive:
        grp = f.groupby('id')
        if s == '0057':
            n = grp.id.transform('size')
            respect = n * f.status_respected - grp.status_respected.transform('sum')
            comfort = n * f.comfort - grp.comfort.transform('sum')
            f['side'] = (respect - comfort).where((respect > 0) | (comfort > 0), 0)
        else:
            delta = f.status_respected - grp.status_respected.transform('median')
            f['side'] = np.select([delta.gt(0), delta.eq(0)], [1, -1], 0)
        f = f[(f.side != 0) & (f.int_pleasure >= cutoff['int_pleasure']) &
              (f.int_activity >= cutoff['int_activity'])]
    code = pd.factorize(pd.MultiIndex.from_frame(keys.loc[f.index]), sort=True)[0]
    i, j = match.differ(code, (f.side.to_numpy() > 0).astype(int))
    return f.index.to_numpy()[np.column_stack((i, j))], digest(sorted(zip(i.tolist(), j.tolist())))


def endpoints(x, s, positive):
    def mean(keys):
        items = x[keys].astype(float)
        return ((items - items.mean()) / items.std(ddof=0)).mean(axis=1, skipna=False)
    agency = mean(c.AGENCY)
    if positive:
        care = mean(['beh_help']) if s == '0057' else -mean(['beh_unfriendly'])
        return np.column_stack((agency, care))
    return np.column_stack((mean(c.PUSH), mean(c.WITHDRAW), agency))


def interval(diff, group, key):
    """Matrix of person multiplicities, with pair-weighted numerator and denominator."""
    n = int(group.max()) + 1
    count = np.bincount(group)
    total = np.column_stack([np.bincount(group, weights=col) for col in diff.T])
    draws = np.random.default_rng(key).integers(n, size=(2000, n))
    mult = np.bincount((draws + n * np.arange(2000)[:, None]).ravel(),
                       minlength=2000*n).reshape(2000, n).astype(float)
    boot = (mult @ total) / (mult @ count)[:, None]
    return np.column_stack((diff.mean(0), np.quantile(boot, [.025, .975], axis=0).T))


def fixture(unit):
    x = np.array([[0., 1.], [0., 1.], [6., 1.]])
    ci = interval(x, np.array([0, 0, 1]), 88)
    require(ci.tolist() == [[2., 0., 6.], [1., 1., 1.]], 'Cluster ratio')
    require(c.gate([10, 8, 80, 170, 180]) and not c.gate([10, 9, 80, 170, 180]), 'Gate')
    return dict(ratio=True, boundaries=True)


def assemble(unit, d, token, replay=False):
    return c.execute(unit, d, token, replay, pair, endpoints, interval)
