"""Require measured activity from mapped microphones on a native meeting clock.
DESIGN CHECK (2026-12-24)
Lessons read: LESSONS sections 2 to 5 and CONTROLS sections 1 and 6.
Gates, null/alternative/direction: under the null a gap in the microphone
record does not imply silence. Calling a missing frame quiet would
increase the control count and create false positive opportunities. Under the
alternative a measured quiet interval must survive a speaker starting at
its right boundary. An inclusive end would produce a false negative.
Require a unique same-edition clock, complete competitors and paired
candidate agreement in both cases.
Verdict bands per arm, exhaustive: reject bad mappings, exclude uncovered
turns, pass only matched opportunities to the still pending source audit.
"""
from dataclasses import dataclass
from numbers import Integral

from . import week17_meeting_clock as clock
from .week15 import require
from .week17_acoustic_replay import sweep


@dataclass(frozen=True)
class Channel:
    session: str
    edition: str
    person: str
    microphone: str
    ticks: int
    # A turn-local ordered slice of non-overlapping acoustic annotations.
    activity: tuple


def _integer(value):
    return isinstance(value, Integral) and not isinstance(value, bool)


def validate(span, edition, ticks, roster, channels):
    """The roster comes from the source manifest, never from available frames."""
    require(edition and span.session and span.person in roster and len(roster) >= 2
            and all(roster) and all(roster.values()) and len(set(roster.values())) == len(roster)
            and all(_integer(x) for x in (ticks, span.start, span.stop))
            and ticks > 0 and 0 <= span.start < span.stop, 'Invalid source clock or roster')
    mapped = {}
    for ch in channels:
        require(ch.session == span.session and ch.edition == edition and _integer(ch.ticks)
                and ch.ticks == ticks and ch.person in roster and ch.person not in mapped
                and ch.microphone == roster[ch.person], 'Unmapped channel')
        previous = 0
        require(isinstance(ch.activity, tuple), 'Require a replayable slice')
        for a, b, label in ch.activity:
            require(_integer(a) and _integer(b) and previous <= a < b
                    and label in ('quiet', 'speech', 'unknown'), 'Ambiguous acoustic interval')
            previous = b
        mapped[ch.person] = ch.activity
    return mapped


def _union(ranges):
    out = []
    for a, b in sorted(ranges):
        if out and a <= out[-1][1]:
            out[-1] = out[-1][0], max(out[-1][1], b)
        else:
            out.append((a, b))
    return out


def windows(span, roster, mapped):
    if mapped.keys() != roster.keys():
        return None
    quiet, busy = [], []
    for person, slices in mapped.items():
        cursor = span.start
        for a, b, state in slices:
            start, stop = max(span.start, a), min(span.stop, b)
            if start >= stop:
                continue
            if person == span.person:
                if state == 'quiet':
                    quiet.append((start, stop))
            else:
                if cursor != start or state == 'unknown':
                    return None
                if state == 'speech':
                    busy.append((start, stop))
            cursor = stop
        if person != span.person and cursor != span.stop:
            return None
    return _union(quiet), _union(busy)


def paired(xml, span, context, edition, ticks, roster, channels, cost, cost_check, omitted):
    """One bound turn. None excludes the turn. An empty list certifies no usable opportunity."""
    require(context in (None, 0, 1), 'Unexpected context')
    mapped = validate(span, edition, ticks, roster, channels)
    left, right = windows(span, roster, mapped), sweep(span, roster, mapped)
    require(left == right, 'Acoustic coverage disagreement')
    if left is None or context is None:
        return None
    primary = clock.extract(xml, span, context, ticks, *left, cost, omitted)
    replay = clock.extract(xml, span, context, ticks, *right, cost_check, omitted, second=True)
    require(len(primary) == len(replay) and all(
        x[:3] == y[:3] and abs(x[3] - y[3]) <= 1e-12 and abs(x[4] - y[4]) <= 1e-10
        for x, y in zip(primary, replay)
    ), 'Candidate disagreement')
    return primary
