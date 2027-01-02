"""Second calculation of an acoustic readout given fixed directions.
DESIGN CHECK (2026-12-30)
Lessons read: LESSONS §§2–5 and CONTROLS §6.
Gates, null/alternative/direction:
Under the null the two calculations agree. Under the alternative, leakage
or duplication inflates support, missing speakers or a sign change can
erase real signal. Require a corruption witness for both directions.
Verdict bands per arm, exhaustive:
Pass only for exact membership and finite differences strictly below 1e-8.
All other outcomes hold the affected check. No release or admission follows.
"""
from itertools import combinations
from math import log
import numpy as np
from scipy.optimize import linear_sum_assignment
from scipy.spatial import ConvexHull
from scipy.special import hyp0f1, logsumexp, stdtr


def require(condition, message):
    if not condition:
        raise ValueError(message)


def normalize(x):
    length = np.sqrt(np.einsum('ij,ij->i', x, x))
    require(len(length) and np.isfinite(length).all() and min(length) > 1.e-12, 'Undefined input')
    return x / length[:, None]


def residual(train, nuisance, held, test_nuisance):
    """OLS by least squares, then damped whitening by thin SVD."""
    xbar, zbar = train.mean(0), nuisance.mean(0)
    beta = np.linalg.lstsq(nuisance-zbar, train-xbar, rcond=1.e-5)[0]
    x = train - xbar - (nuisance-zbar) @ beta
    y = held - xbar - (test_nuisance-zbar) @ beta
    _, sigma, right = np.linalg.svd(x, full_matrices=False)
    variance = sigma**2 / len(x)
    active = variance > max(1.e-10, 1.e-9 * variance[0])
    require(active.sum() >= 3, 'Insufficient rank')
    basis = right[active].T
    width = np.sqrt(variance[active] + .05 * max(variance.sum()/x.shape[1], 1.e-9))
    return tuple(((z @ basis) / width) @ basis.T for z in (x, y))


def predictive(x, y, rays, rank):
    """Rebuild mixture weights and compare with a full covariance solve."""
    a, b = normalize(x), normalize(y)
    pair = np.sort(np.argsort(-a @ rays.T, axis=1)[:, :2], axis=1)
    pairs, counts = np.unique(pair, axis=0, return_counts=True)
    sums = rays[pairs[counts >= 3]].sum(axis=1)
    sums = sums[np.sum(sums**2, axis=1) > 1.e-14]
    centers = np.vstack((rays, normalize(sums))) if len(sums) else rays
    train = a @ centers.T
    where = train.argmax(axis=1)
    votes = np.bincount(where, minlength=len(centers))
    strength = np.bincount(where, weights=train[np.arange(len(train)), where],
                           minlength=len(centers)) / (votes + 2.)
    dim = x.shape[1]
    concentration = np.clip(strength * (dim - strength**2) / (1 - strength**2), .25, 100)
    norm = hyp0f1(dim/2, (concentration/2)**2)
    weights = (votes + .5) / (votes + .5).sum()
    mixed = logsumexp((b @ centers.T) * concentration, axis=1, b=weights/norm)
    _, sig, basis = np.linalg.svd(x, full_matrices=False)
    eig = sig**2 / len(x)
    eig[rank:] = eig[rank:].mean()
    cov = basis.T @ (basis * np.maximum(eig, 1.e-6)[:, None])
    q = np.einsum('ij,ji->i', b, np.linalg.solve(cov, b.T))
    return mixed + .5 * (np.linalg.slogdet(cov)[1] + dim * np.log(q))


def assignment(first, second):
    rows, cols = linear_sum_assignment(first @ second.T, maximize=True)
    require(len(rows) == len(first) == len(second), 'Assignment coverage')
    return cols


def density(x, locations):
    return np.exp((normalize(x) @ locations.T - 1.) / .0144).mean(0)


def sparse(x, rays):
    pairs = np.asarray([(a, b) for a, b in combinations(range(len(rays)), 2)
                        if rays[a] @ rays[b] > -.95])
    require(len(pairs), 'No supported edge')
    centers = normalize(rays[pairs].sum(axis=1))
    which = np.argsort(density(x, centers))[:6]
    return pairs[which], centers[which]


def triangle(points):
    h = ConvexHull(points)
    vertices = points[h.vertices]
    triples = np.array(list(combinations(range(len(vertices)), 3)))
    a, b, c = vertices[triples].transpose(1, 0, 2)
    area = np.abs(np.linalg.det(np.stack((a-b, a-c), axis=1))) * .5
    return area.max() / h.volume


def expectation(train, held, centers, rng, n):
    """Same orthogonal convention for the draws, independent linear-density reduction."""
    x = train - train.mean(axis=0)
    eig, vec = np.linalg.eigh(x.T @ x / len(x))
    triangle_score = triangle(held @ vec[:, -2:])
    reference = np.zeros(len(centers))
    sd = np.maximum(eig, 1.e-9)**.5
    for j in range(n):
        sample = (rng.standard_normal(held.shape) * sd) @ vec.T
        if j % 2:
            sample *= 2 / np.sqrt(rng.chisquare(6, (len(held), 1)))
        reference += density(sample, centers)
    require((reference > 0).all() and np.isfinite(reference).all(), 'Reference')
    return triangle_score, np.log(reference / n)


def grouped(observations, labels, roster):
    require(len(observations) == len(labels) and set(labels) == set(roster)
            and len(set(roster)) == len(roster) and np.isfinite(observations).all(),
            'Contributor coverage')
    return np.asarray([observations[labels == person].mean(axis=0) for person in roster])


def interval(values, rng):
    n = len(values)
    require(n >= 11 and np.isfinite(values).all() and np.ptp(values) > 0, 'Invalid interval')
    # Equivalent bit stream, frequencies instead of repeated observations.
    ids = rng.integers(n, size=(2000, n))
    weights = np.stack([np.bincount(row, minlength=n) for row in ids])
    stats = np.sort((weights @ values) / n)
    bounds = np.interp(np.array([.025, .975])*1999, np.arange(2000), stats)
    estimate = sum(map(float, values)) / n
    se = np.sqrt(sum((x-estimate)**2 for x in values) / (n * (n-1)))
    return np.array([estimate, *bounds, stdtr(n-1, -estimate/se)])


def gap(observed, reference, locations):
    return (np.mean(reference) - np.mean(np.log(density(observed, locations)))) / log(2.)
