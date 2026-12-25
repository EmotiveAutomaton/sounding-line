"""Seamless within-turn measurement support. Never infer partner identity from file order.
DESIGN CHECK (2026-12-24)
Lessons read: LESSONS sections 2 to 5 and CONTROLS sections 1 and 6.
Gates, null/alternative/direction: under the null a voiced partner can
increase apparent pitch variability. Under the alternative, an incorrect
channel or truncated timebase can lower recovery. Preserve intervening
turns and require two interval methods and both period calculations.
Verdict bands per arm, exhaustive: reject a broken join or disagreement.
Hold incomplete timing and sparse turns. Allow verified coverage only.
"""
from collections import defaultdict
from decimal import Decimal, ROUND_CEILING, ROUND_FLOOR
from fractions import Fraction
from math import ceil, floor, isclose
import numpy as np
from .week15 import require
from . import week16_speech_views as view
from . import week17_pitch as pitch, week17_pitch_audit as check, week17_pitch_grid as grid

HZ, FRAME, HOP = 48000, 1920, 480


def ticks(value):
    """Both outward and inward endpoints in the source's original sample units."""
    a = Decimal(str(value)) * HZ
    b = Fraction(str(value)) * HZ
    limit = (floor(b), ceil(b))
    require(limit == (int(a.to_integral_value(rounding=ROUND_FLOOR)),
                      int(a.to_integral_value(rounding=ROUND_CEILING))), 'Clock disagreement')
    return limit


def voice(samples, spans, person, room):
    """Use all active bins to set the threshold. Joins exclude partner overlap."""
    require(samples.ndim == 1 and np.isfinite(samples).all(), 'Nonfinite audio')
    if len(samples) < 320:
        return []
    start = set()
    for t in spans:
        if t.person == person:
            # One complete filter radius on both edges of this active interval.
            start.update(range((t.start+60+HOP-1)//HOP*HOP, t.stop-FRAME-60+1, HOP))
    if not start:
        return []
    starts = np.array(sorted(start), dtype=np.int64)
    require(starts[-1]//6+320 <= len(samples), 'Frame outside audio')
    windows = np.lib.stride_tricks.sliding_window_view(samples, 320)
    power = np.empty(len(starts), dtype=float)
    for k in range(0, len(starts), 1024):
        power[k:k+1024] = np.var(windows[starts[k:k+1024]//6], axis=1)
    clear = starts[power > max(1e-12, float(power.max())*1e-5)]
    frames = []
    for k in range(0, len(clear), 1024):
        times = clear[k:k+1024]
        periods = grid.lags(windows[times//6].astype(np.float64))
        frames.extend(pitch.Frame(room, person, int(x), int(x)+FRAME, 8000./lag)
                      for x, lag in zip(times, periods, strict=True) if lag)
    return frames


def union(rows, length):
    """Validate the original VAD convention and verify with a sweep of endpoints."""
    data = view.intervals(rows, length/HZ)
    events = defaultdict(int)
    for r in rows:
        a = max(0, r['start'])
        b = min(length/HZ, r['end'])
        if a < b:
            events[a] += 1
            events[b] -= 1
    count = 0
    merged = []
    for tick, delta in sorted(events.items()):
        if not count:
            begin = tick
        count += delta
        require(count >= 0, 'Unbalanced intervals')
        if count == 0:
            merged.append([begin, tick])
    require(count == 0 and data.tolist() == merged, 'Activity grid disagrees')
    return merged


def turns(signals, room, fold):
    """Each side supplies its full VAD and its original recording length."""
    require(len(signals) == 2, 'Incomplete dyad')
    raw = []
    common = min(n for rows, n in signals.values())
    for who, (rows, length) in signals.items():
        intervals = union(rows, length)
        if not intervals:
            return [], []
        for a, b in intervals:
            # Preserve order and ties before converting to individual sample indices.
            left, start = ticks(a)
            stop, right = ticks(b)
            if not (0 <= left <= start < stop <= right <= length+1):
                return [], []
            if left < common:
                raw.append((a, b, who, left, start, min(stop,common), right))
    raw.sort()
    if any(y <= x for _,_,_,_,x,y,_ in raw) or {r[2] for r in raw} != set(signals):
        return [], []
    spans = [pitch.Span(room, i, r[2], fold, r[4], r[5]) for i,r in enumerate(raw)]
    return spans, raw


def paired_turns(signals, samples, room, fold, context):
    """Return only engineering counts. Even a speech turn with no pitch blocks bridging."""
    require(set(signals) == set(samples) and context in (0,1), 'Side or context missing')
    spans, raw = turns(signals, room, fold)
    if not spans:
        return {}
    frames = []
    for who, signal in samples.items():
        require(len(signal) == (signals[who][1]+5)//6, 'Resampling clock')
        other = sorted((r[3],r[6]) for r in raw if r[2] != who)
        for f in voice(signal, spans, who, room):
            # Account for the polyphase filter at any competing activity boundary.
            # Durations are native ticks. Keep partial ticks outward for competitors.
            if all(b <= f.start-60 or f.stop+60 <= a for a,b in other):
                frames.append(f)
    labels = {(room, t.sequence):context for t in spans}
    measured = pitch.join(spans,frames,labels)
    verified = check.reconstruct(spans,frames,labels)
    result = {who:[0,0,0] for who in signals}
    for i, (one,two) in enumerate(zip(measured,verified,strict=True)):
        require(one[:6] == two[:6] and len(one) == len(two) == 9, 'Frame ownership')
        for value, other in zip(one[6:],two[6:],strict=True):
            require((value is None and other is None) or (None not in (value,other) and
                    isclose(value,other,abs_tol=1e-9,rel_tol=1e-10)), 'Pitch disagreement')
        side = result[one[2]]
        side[0] += 1
        if one[7] is None:
            continue
        side[1] += 1
        # An unclocked tie or overlap at either boundary cannot identify the partner.
        if (i and one[8] is not None and raw[i-1][1] <= raw[i][0] and
                (i == 1 or raw[i-2][1] <= raw[i-1][0]) and
                (i+1 == len(raw) or raw[i+1][0] >= raw[i][1])):
            side[2] += 1
    return result


def repeated(exposures):
    """Count distinct focal speakers without assuming a prompt's A/B role order."""
    by_person = defaultdict(set)
    by_style = defaultdict(set)
    for who, context, styles in exposures:
        require(context in (0,1) and len(styles) == 2 and all(styles), 'Incomplete setting')
        by_person[who].add(context)
        by_style[who,tuple(sorted(styles))].add(context)
    both = {p for p,values in by_person.items() if len(values)==2}
    matched = {p for (p,_),values in by_style.items() if len(values)==2}
    independent = []
    for c in (0,1):
        independent.append({(p,tuple(sorted(tags))) for p,x,tags in exposures if c==x})
    require(matched == {p for p,t in independent[0]&independent[1]} and
            both == {p for p,t in independent[0]} & {p for p,t in independent[1]}, 'Role support')
    return len(both), len(matched)
