"""Family-block change estimator for W17-PERSON-4. No source or release API.

DESIGN CHECK (2026-12-24)
Lessons read: LESSONS sections 2 to 5 and CONTROLS sections 1 and 6.
Gates, null/alternative/direction: conditioning on a noisy starting level
can create a spurious interaction. Splitting siblings or a person's wave
pairs understates uncertainty. Keep the baseline error adjustment in both
the normal equations and all bootstrap replicas.
Verdict bands per arm, exhaustive: refuse a missing or conflicting family,
an unordered exposure, incomplete design or singular corrected equation.
Hold a flat interval. All remaining coefficients are private and descriptive.
"""
import numpy as np

from .week15 import require


def clusters(person, family, interval):
    """Fit a common family index across people and successive intervals."""
    ids = np.asarray(person, dtype=float)
    fam = np.asarray(family, dtype=float)
    pair = np.asarray(interval, dtype=float)
    require(ids.shape == fam.shape == pair.shape and ids.ndim == 1 and len(ids), 'Keys')
    require(all(np.isfinite(a).all() and (a > 0).all() and (a == np.floor(a)).all()
                for a in (ids, fam)) and np.isin(pair, (1, 2)).all(), 'Invalid key')
    people = {}
    rows = set()
    for p, f, k in zip(ids, fam, pair, strict=True):
        require(people.setdefault(p, f) == f, 'Conflicting family')
        require((p, k) not in rows, 'Duplicate person interval')
        rows.add((p, k))
    return np.unique(fam, return_inverse=True)[1].reshape(-1)


def exposure_dates(start, end, event, exposed):
    """All dates are integer month indices. An unobserved event is not a control."""
    a, b, s, indicator = [np.asarray(v, dtype=float) for v in (start, end, event, exposed)]
    require(a.shape == b.shape == s.shape == indicator.shape and a.ndim == 1, 'Date keys')
    require(np.isin(indicator, (0, 1)).all(), 'Undetermined controls')
    shock = indicator == 1
    require(all(np.isfinite(x).all() and (x > 0).all() and (x == np.floor(x)).all()
                for x in (a, b, s[shock])) and (a < b).all(), 'Date order')
    require(((s[shock] > a[shock]) & (s[shock] < b[shock])).all()
            and np.isnan(s[~shock]).all(), 'Uncertain shock timing')


def moments(design, outcome_change, family, baseline, error_variance):
    """Correct additive baseline error shared by baseline and change.

    X includes a constant and one observed starting value at column baseline.
    All other columns are fixed predictors. Do not include products with
    that noisy baseline. Variances are in the squared units of that value.
    """
    x = np.asarray(design, dtype=float)
    y = np.asarray(outcome_change, dtype=float)
    g = np.asarray(family)
    require(x.ndim == 2 and y.shape == g.shape == (len(x),) and len(x) > x.shape[1]
            and np.isfinite(x).all() and np.isfinite(y).all(), 'Model matrix')
    require(np.issubdtype(g.dtype, np.integer) and np.array_equal(
        np.unique(g), np.arange(len(np.unique(g)))), 'Cluster numbering')
    require(0 < baseline < x.shape[1] and (x[:, 0] == 1).all(), 'Starting level')
    err = np.broadcast_to(np.asarray(error_variance, dtype=float), y.shape)
    require(np.isfinite(err).all() and (err >= 0).all(), 'Measurement variance')
    # Last column is the RHS. Summing per-family corrected equations is
    # identical to refitting the model on each duplicated set of families.
    terms = x[:, :, None]*np.column_stack((x, y))[:, None, :]
    terms[:, baseline, baseline] -= err
    terms[:, baseline, -1] += err
    out = np.zeros((int(g.max())+1, x.shape[1], x.shape[1]+1))
    np.add.at(out, g, terms)
    return out


def solve(equations):
    gram = equations[..., :-1]
    rhs = equations[..., -1:]
    require(np.isfinite(equations).all() and
            np.allclose(gram, gram.swapaxes(-2, -1), rtol=1e-12, atol=1e-12),
            'Invalid equation')
    try:
        np.linalg.cholesky(gram)
        result = np.linalg.solve(gram, rhs)[..., 0]
    except np.linalg.LinAlgError as exc:
        raise ValueError('Singular or indefinite corrected equation') from exc
    require(np.isfinite(result).all(), 'Invalid fit')
    return result


def refit(terms, counts):
    """Each row of counts is a draw of whole families with replacement."""
    counts = np.asarray(counts)
    n, p, q = terms.shape
    require(counts.ndim == 2 and len(counts) and counts.shape[1] == n
            and np.issubdtype(counts.dtype, np.integer) and np.min(counts) >= 0
            and np.all(counts.sum(axis=1) == n), 'Malformed family resample')
    return solve((counts @ terms.reshape(n, -1)).reshape(-1, p, q))


def draw(terms, seed):
    """Use the identical draw on every coefficient in a joint comparison."""
    n = len(terms)
    require(n > 1, 'No independent families')
    rng = np.random.default_rng(seed)
    est = solve(terms.sum(axis=0))
    batch = []
    for _ in range(50):
        selections = rng.integers(0, n, (40, n))
        counts = np.stack([np.bincount(x, minlength=n) for x in selections])
        batch.append(refit(terms, counts))
    return est, np.concatenate(batch)
