"""ICSI paired waveform control using prefix sums and rational endpoints.
DESIGN CHECK (2026-12-24)
Lessons read: LESSONS sections 2 to 5 and CONTROLS sections 1 and 6.
Gates, null/alternative/direction: flat audio under the null must not
increase the pass rate through rounding error. Under the alternative a
moved window would lower alignment. Require a common interior at all lags.
Verdict bands per arm, exhaustive: reject bad formats, send uncertain
timing for review, retain concordant support only as preparation.
"""
from fractions import Fraction
from math import ceil
import numpy as np
from .week15 import require


def frames(samples, rate):
    require(samples.ndim == 1 and samples.dtype.str == '<i2' and rate in range(8000, 96001, 100),
            'Sample format')
    hop = rate//100
    size = 4*hop
    count = (samples.size-size)//hop+1
    require(count > 0, 'Insufficient samples')
    energies = np.zeros(count, dtype=np.int64)
    cuts = np.zeros(count, dtype=bool)
    for i in range(0, count, 4096):
        j = min(count, i+4096)
        stream = samples[i*hop:(j-1)*hop+size]
        p = np.r_[0, np.cumsum(np.square(stream, dtype=np.int64), dtype=np.int64)]
        bad = np.r_[0, np.cumsum((stream <= -32768) | (stream >= 32767), dtype=np.int64)]
        energies[i:j] = p[size::hop]-p[:-size:hop]
        cuts[i:j] = bad[size::hop] != bad[:-size:hop]
    return energies, cuts


def marks(length, spans):
    trace = np.zeros(length, dtype=bool)
    intervals = sorted((ceil(Fraction(str(a))*100-2), ceil(Fraction(str(b))*100-2)) for a, b in spans)
    for lo, hi in intervals:
        if hi > 0 and lo < length:
            trace[max(0, lo):min(length, hi)] = True
    return trace


def reduction(values, bad, annotated):
    shifts = (0, -15, 15, -50, 50, -100, 100)
    level = np.log1p(values.astype(float))
    n = len(annotated)
    reports = []
    for j in range(4):
        low, high = max(100, j*n//4), min(n-100, (j+1)*n//4)
        if low >= high:
            reports.append((0, [0.] * 7))
            continue
        take = annotated[low:high].copy()
        for shift in shifts:
            take &= ~bad[low+shift:high+shift]
        sums = [float(np.sum(level[low+s:high+s], where=take)) for s in shifts]
        reports.append((int(take.sum()), sums))
    top = np.max(np.where(bad, 0, values))
    # 96000 Hz * .04 * 32768^2 * 10000 is below the int64 limit.
    not_quiet = bad | (values*10000 > top) | (top == 0)
    gaps = np.diff(np.r_[-1, np.flatnonzero(not_quiet), n])-1
    return reports, int((gaps >= 15).sum())
