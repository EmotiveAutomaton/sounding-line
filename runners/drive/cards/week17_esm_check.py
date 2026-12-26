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
from bisect import bisect_left
from collections import defaultdict
from statistics import median

import numpy as np

from . import week17_esm_cal as c
from .week15 import digest, require


def inputs(unit):
    return c.inputs(unit)


def pair(x, s, positive):
    fields = ['id', 'communication', 'int_pleasure', 'int_activity',
              'beh_leadership', 'int_success', 'beh_selfesteem']
    if positive:
        fields += ['status_respected', 'comfort'] if s == '0057' else ['status_respected', 'beh_unfriendly']
    else:
        fields += ['status_ignored', 'status_sidelined', 'status_criticised', 'status_upstaged',
                   'beh_criticism', 'beh_unfriendly', 'beh_reserved', 'beh_uninvolved']
    if s == '0057':
        fields.append('beh_help')
    eligible = (x.interaction == 1) & ~x[fields].isna().any(axis=1)
    if not positive:
        signal = (x.status_upstaged + x.status_criticised) - (x.status_sidelined + x.status_ignored)
        eligible &= signal.ne(0)
    f = x.loc[eligible]
    cuts = [np.percentile(f[col], range(10, 100, 10)) for col in ('int_pleasure', 'int_activity')]
    refs = defaultdict(list)
    if positive:
        for row in f.itertuples():
            refs[row.id].append((row.status_respected, getattr(row, 'comfort', 0)))
        stats = {who: (len(v), sum(r for r, _ in v), sum(h for _, h in v),
                       median(r for r, _ in v)) for who, v in refs.items()}
    cells = defaultdict(lambda: ([], []))
    ids = []
    for row in f.itertuples():
        v, a = row.int_pleasure, row.int_activity
        if positive:
            if v < cuts[0][4] or a < cuts[1][4]:
                continue
            n, sr, sh, med = stats[row.id]
            if s == '0057':
                d, h = n * row.status_respected - sr, n * row.comfort - sh
                if d == h or max(d, h) <= 0:
                    continue
                first = d > h
            else:
                if row.status_respected < med:
                    continue
                first = row.status_respected > med
        else:
            first = signal.at[row.Index] > 0
        key = row.id, row.communication, bisect_left(cuts[0], v), bisect_left(cuts[1], a)
        cells[key][0 if first else 1].append(len(ids))
        ids.append(row.Index)
    pairs = sorted(t for left, right in cells.values() for t in zip(left, right))
    return np.asarray(ids, dtype=int)[np.asarray(pairs, dtype=int).reshape(-1, 2)], digest(pairs)


def endpoints(x, s, positive):
    def z(k):
        v = x[k].to_numpy(dtype=float)
        centered = v - np.nanmean(v)
        return centered / np.sqrt(np.nanmean(centered**2))
    pride = (z('int_success') + z('beh_selfesteem') + z('beh_leadership')) / 3
    if positive:
        second = z('beh_help') if s == '0057' else -z('beh_unfriendly')
        return np.vstack((pride, second)).T
    return np.vstack(((z('beh_unfriendly') + z('beh_criticism')) / 2,
                      (z('beh_uninvolved') + z('beh_reserved')) / 2, pride)).T


def interval(diff, group, key):
    n = int(group.max()) + 1
    counts = np.zeros(n)
    sums = np.zeros((n, diff.shape[1]))
    np.add.at(counts, group, 1)
    np.add.at(sums, group, diff)
    index = np.random.default_rng(key).integers(0, n, size=(2000, n))
    denominator = counts[index].sum(1)
    out = []
    for values in sums.T:
        sorted_boot = np.sort(values[index].sum(1) / denominator)
        low = .025 * sorted_boot[49] + .975 * sorted_boot[50]
        high = .975 * sorted_boot[1949] + .025 * sorted_boot[1950]
        out.append([sum(values) / sum(counts), low, high])
    return np.array(out)


def fixture(unit):
    diff = np.array([[-3., 1.], [6., 1.], [6., 1.]])
    out = interval(diff, np.array([0, 1, 1]), 19)
    require(out.tolist() == [[3., -3., 6.], [1., 1., 1.]], 'Known checker bounds')
    return dict(rebuilt=True, signed=True)


def assemble(unit, d, token, replay=False):
    return c.execute(unit, d, token, replay, pair, endpoints, interval)
