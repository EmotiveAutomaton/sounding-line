"""Independent common-diary reconstruction. See CHECK_COMMON.md for DESIGN CHECK."""
import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd

from .week14 import DESIGN, STATE, REPO, completed, read, report, require, result
from runners.stage14.common import freeze

PARENT = 'PARAGON-common'
X = ['status_' + x for x in 'respected criticised sidelined ignored upstaged'.split()]
Y = ['int_' + x for x in 'proud success superior angry envious resentful ashamed insecure enthusiastic relaxed anxious sad'.split()]
HASHES = {
    '0056_ryvkina_ts.tsv': 'a6c81ae529cb1aaa8022a67c916f271ac4e510ec426b3f113657e7bebecf3d26',
    '0057_ryvkina_ts.tsv': 'fcd123f3725e977b008102fdcc30d16ac10e1ed4c7c294936e7ede6f3d059d3f',
    'Codebook_EMOTIONS_Study1_Wave1.pdf': '95fc49f298d4102b43e66db79c98ad4cb2cf6dc2ab586027334424da14da46eb',
    'Codebook_EMOTIONS_Study2_Wave1.pdf': '09f26c94225083f7c2c2f846e64b4128ba90bcfff49ff7e26a61fb09900c063a',
}


def inputs(u):
    review = STATE/'reviews'/read(completed(PARENT)/'RESERVATION.json')['review']['review']
    selected = {Path(k): HASHES[Path(k).name] for k in read(review)['pins'] if Path(k).name in HASHES}
    require(len(selected) == 4 and {p.name for p in selected} == set(HASHES), 'Source roster')
    return {**selected, review: None, DESIGN/'CHECK_COMMON.md': None, DESIGN/'COMMON_FIELDS.md': None,
            REPO/'tools/week14_verification.py': None, REPO/'tools/week14_transport.py': None,
            REPO/'tools/week14_scaled.py': None}


def generator(*keys):
    data = json.dumps([0, *keys]).encode()
    return np.random.default_rng(int(hashlib.sha256(data).hexdigest()[:16], 16))


def select(f):
    valid = f.id.notna() & f.day.mod(1).eq(0) & f.interaction.eq(1)
    z = f.loc[valid, ['id', *X, *Y]]
    require((z[X+Y].isna() | z[X+Y].isin([1, 2, 3, 4, 5, 6])).all().all(), 'Bad category')
    keep = z.dropna()
    counts = keep.id.value_counts()
    keep = keep.loc[keep.id.isin(counts.index[counts >= 6])]
    person, ids = pd.factorize(keep.id, sort=True)
    require(len(ids) >= 20, 'Insufficient people')
    return keep[X+Y].to_numpy(dtype=int) - 1, person, ids.tolist(), len(z)-len(keep)


def table(data, person):
    weights = 1.0 / np.bincount(person)[person]
    models = []
    for outcome in data[:, 5:].T:
        base = np.bincount(outcome, weights, minlength=6) + 1/6
        base /= base.sum()
        cells = np.stack([np.bincount(col*6+outcome, weights, minlength=36).reshape(6, 6)
                          for col in data[:, :5].T]) + 10*base
        models.append((base, cells/cells.sum(axis=2, keepdims=True)))
    return models


def losses(data, local, fixed=None):
    values = np.zeros((len(data), 5 if fixed else 2))
    for item, y in enumerate(data[:, 5:].T):
        def forecast(model):
            base, cells = model[item]
            return base, cells[np.arange(5), data[:, :5]].mean(axis=1)
        lm, lp = forecast(local)
        idx = np.arange(len(data)), y
        probs = [lm[y], lp[idx]]
        if fixed:
            fm, fp = forecast(fixed)
            adjusted = fp * (lm/fm)
            probs.extend([fm[y], fp[idx], adjusted[idx]/adjusted.sum(axis=1)])
        values -= np.log(np.column_stack(probs))/12
    require(np.isfinite(values).all(), 'Bad log losses')
    return values


def crossfit(data, person, ids, key, fixed=None):
    splits = generator('common-'+key).permutation(len(ids)) % 5
    group = splits[person]
    scored = np.full((len(data), 5 if fixed else 2), np.nan)
    for test in range(5):
        train = group != test
        scored[~train] = losses(data[~train], table(data[train], person[train]), fixed)
    require(np.isfinite(scored).all(), 'Missing fold')
    groups = json.dumps(list(zip(ids, splits.tolist()))).encode()
    audit = dict(membership=hashlib.sha256(groups).hexdigest(), support=np.bincount(splits).tolist())
    return pd.DataFrame(scored).groupby(person).mean().to_numpy().T, scored.mean(axis=0), audit


def interval(v, label):
    rng = generator('panel', [PARENT, label])
    draws = rng.integers(len(v), size=(2000, len(v)))
    return np.percentile(v[draws].mean(axis=1), [2.5, 97.5]).tolist()


def matches(a, b):
    return np.sign(a) == np.sign(b) and round(float(a), 3) == round(float(b), 3)


def compare(counts, estimates, bands, primary):
    rows = {k: v for k, v, _ in primary['rows']}
    require(set(counts) | set(estimates) == set(rows) and set(bands) == set(primary['intervals']), 'Labels')
    return [sum(rows[k] == x for k, x in counts.items()),
            sum(bool(matches(rows[k], x)) for k, x in estimates.items()),
            sum(bool(matches(x[i], primary['intervals'][k][i])) for k, x in bands.items() for i in range(2))]


def fixture(u):
    f = pd.DataFrame(dict(id=np.repeat(np.arange(20), 6), day=1, interaction=1))
    for c in X+Y:
        f[c] = np.tile(np.arange(1, 7), 20)
    data, person, ids, missing = select(f)
    require(not missing and len(ids) == 20, 'Panel')
    dup = np.r_[np.arange(120), np.arange(6)]
    fixed = table(data, person)
    same = table(data[dup], person[dup])
    require(np.allclose(fixed[0][0], 1/6) and np.allclose(same[0][1], fixed[0][1]), 'Weights')
    blank = table(data[:1], person[:1])[0]
    require(np.allclose(blank[1][:, 1], blank[0]), 'Unseen level')
    local, _, evidence = crossfit(data, person, ids, 'fixture', fixed)
    require((local[0] > local[1]).all() and np.allclose(local[3], local[4]) and
            evidence['support'] == [4]*5, 'Known correspondence')
    for val in (np.nan, 7):
        altered = f.copy()
        altered.loc[0, X[0]] = val
        try:
            select(altered)
        except ValueError as err:
            require(str(err) == ('Bad category' if val == 7 else 'Insufficient people'), 'Wrong refusal')
        else:
            raise ValueError('Invalid input accepted')
    require(compare({'n': 1}, {'a': -.0001}, {}, {'rows': [['n', 2, ''], ['a', .0001, '']],
            'intervals': {}}) == [0, 0, 0], 'Mismatch missed')
    return dict(people=20, folds=5, uniform=True, unknown=True, equal_mass=True, mismatch=True)


def run(u, d):
    sources = inputs(u)
    counts, scores, bands, audits = {}, {}, {}, {}
    fixed = None
    for k in ('0057', '0056'):
        path, = [p for p in sources if p.name == k+'_ryvkina_ts.tsv']
        frame = pd.read_csv(path, sep='\t', usecols=['day', 'id', 'interaction', *X, *Y], dtype={'id': str}, low_memory=False)
        data, person, ids, other = select(frame)
        counts.update({k+' retained people': len(ids), k+' retained reports': len(data), k+' other interactions': other})
        local, episode, audits[k] = crossfit(data, person, ids, k, fixed)
        scores[k+' local context gain'] = local[0]-local[1]
        if k == '0057':
            fixed = table(data, person)
    scores.update({'Frozen context gain': local[2]-local[3], 'Recalibration gain': local[3]-local[4],
                   'Local advantage over frozen': local[3]-local[1]})
    bands = {k: interval(v, k) for k, v in scores.items()}
    estimates = {k: float(v.mean()) for k, v in scores.items()}
    for k, v in zip(['Local marginal','Local context','Frozen marginal','Frozen context','Recalibrated context'], local):
        estimates['0056 '+k+' loss'] = float(v.mean())
    estimates['Frozen context gain by episode'] = float(episode[2]-episode[3])
    freeze(d/'REBUILT.json', dict(counts=counts, estimates=estimates, intervals=bands, groups=audits))
    checks = compare(counts, estimates, bands, result(PARENT))
    return report('Does independent tabulation reproduce the common diary forecast?',
                  'OpenESM Wave 1 studies 0057 and 0056. The same exposed interactions and response scales.',
                  'Rebuild person folds, categorical histograms and held losses from source. Check six counts exactly and signs and three-decimal agreement for eleven estimates and ten interval endpoints.',
                  [['Counts matching', checks[0], 'of 6'], ['Estimates matching', checks[1], 'of 11'],
                   ['Interval endpoints matching', checks[2], 'of 10']] +
                  [[k, v, k.split()[-1]] for k, v in counts.items()],
                  'Technical agreement on existing reports cannot establish independent replication. Hold any mismatch for reconciliation.')
