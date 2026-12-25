"""Primary and independent ICSI alignment controls for SOCIAL-1.
DESIGN CHECK (2026-12-24)
Lessons read: LESSONS sections 2 to 5 and CONTROLS sections 1 and 6.
Gates, null/alternative/direction: flat or displaced energy under the null
must not pass as synchronized. Unequal support can increase false positives.
With the alternative aligned, an off-by-one clock error can lower the margin
and hide genuine support. Test both directions and match every sample.
Verdict bands per arm, exhaustive: reject invalid input or disagreement,
retain weak or absent support for review, accept matching controls only
for source preparation. No effect or automatic change of clock.
"""
from decimal import Decimal, ROUND_CEILING
import numpy as np
from .week15 import require

OFFSETS = (0, -15, 15, -50, 50, -100, 100)


def frames(pcm, rate):
    require(pcm.ndim == 1 and pcm.dtype == np.dtype('<i2') and rate % 100 == 0
            and 8000 <= rate <= 96000, 'Native stream')
    width = rate // 100
    blocks = pcm[:len(pcm)//width*width].reshape(-1, width)
    require(len(blocks) >= 4, 'Short signal')
    power = np.empty(len(blocks), dtype=np.int64)
    clipped = np.empty(len(blocks), dtype=bool)
    for left in range(0, len(blocks), 4000):
        a = blocks[left:left+4000].astype(np.int64)
        power[left:left+len(a)] = np.einsum('ij,ij->i', a, a)
        clipped[left:left+len(a)] = ((a == -32768) | (a == 32767)).any(axis=1)
    return (sum(power[k:k+len(power)-3] for k in range(4)),
            np.logical_or.reduce([clipped[k:k+len(power)-3] for k in range(4)]))


def marks(n, times):
    diff = np.zeros(n+1, np.int64)
    for a, b in times:
        lo, hi = [max(0, min(n, int((Decimal(str(t))*100).to_integral_value(rounding=ROUND_CEILING))-2))
                  for t in (a, b)]
        if lo < hi:
            diff[lo] += 1
            diff[hi] -= 1
    return np.cumsum(diff[:-1]) > 0


def reduction(energy, clipped, spoken):
    points = np.flatnonzero(spoken)
    n = len(energy)
    points = points[(points >= 100) & (points < n-100)]
    points = points[~np.logical_or.reduce([clipped[points+j] for j in OFFSETS])]
    signal = np.log1p(energy.astype(float))
    results = []
    for i in range(4):
        p = points[(points >= n*i//4) & (points < n*(i+1)//4)]
        results.append((len(p), [float(signal[p+j].sum()) for j in OFFSETS]))
    # Use only full 10 ms center bins within measured 40 ms frames.
    peak = int(energy[~clipped].max(initial=0))
    quiet = (energy <= peak//10000) & ~clipped & (peak > 0)
    starts, stops = np.flatnonzero(np.diff(np.r_[False, quiet, False])).reshape(-1, 2).T
    return results, int(np.count_nonzero(stops-starts >= 15))


def assess(left, right):
    (rows, runs), (audit, total) = left, right
    require(runs == total and len(rows) == len(audit) == 4, 'Quiet or segment mismatch')
    flags = []
    for (n, x), (m, y) in zip(rows, audit):
        require(n == m and len(x) == len(y) == len(OFFSETS)
                and np.isfinite(x).all() and np.isfinite(y).all()
                and np.allclose(x, y, rtol=1.e-11, atol=1.e-8), 'Clock reduction disagreement')
        # Do not turn a numerical tie on flat input into an alignment pass.
        flags.append(n > 0 and min(x[0]-max(x[1:]), y[0]-max(y[1:])) > 1.e-9*n)
    return dict(aligned=all(flags), available=all(n > 0 for n, _ in rows), quiet=runs > 0)
