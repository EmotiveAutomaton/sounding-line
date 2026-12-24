"""SOCIAL-1 AMI/ICSI adapter. No transcript or speaker key is serialized.
DESIGN CHECK (2026-12-24)
Lessons read: LESSONS sections 2 to 5 and CONTROLS sections 1 and 6.
Gates, null/alternative/direction: a missing timestamp or partner speech
can manufacture silence under the null. Collapsing interrupts or losing a
genuine marker can erase the alternative. Verify the order and reject unknowns.
Verdict bands per arm, exhaustive: malformed clocks or reader disagreement
stop qualification. Incomplete opportunities are excluded. Agreement alone
does not release an estimate.
"""
from decimal import Decimal
from fractions import Fraction
from numbers import Integral
from bisect import bisect_right
from . import week17_readers as reader, week17_pause as primary, week17_pause_replay as audit
from .week15 import require


def _runs(xml, start, stop, ticks, second):
    # Do not round token times to an adjacent sample or move them into a turn.
    number = Fraction if second else Decimal
    part = []
    for item, kind in reader.tokens(xml,second):
        if kind=='timed':
            _,a,b=item
            if start<=number(str(a))*ticks and number(str(b))*ticks<=stop:
                if part and a<part[-1][2]:
                    yield tuple(part)
                    part=[]
                part.append(item)
                continue
        if part:
            yield tuple(part)
            part=[]
    if part:
        yield tuple(part)


def _gaps(ranges, span):
    last=span.start
    intervals=[]
    for a,b in ranges:
        require(all(isinstance(x,Integral) for x in (a,b)) and last<=a<b<=span.stop,
                'Ambiguous acoustic support')
        intervals.append((int(a),int(b)))
        last=b
    return intervals


def _confirmed(intervals, left, right, ticks, second):
    if second:
        a,b=Fraction(str(left))*ticks,Fraction(str(right))*ticks
        return any(lo<=a and b<=hi for lo,hi in intervals)
    a,b=Decimal(str(left))*ticks,Decimal(str(right))*ticks
    pos=bisect_right(intervals,(a,Decimal('Infinity')))-1
    return pos>=0 and b<=intervals[pos][1]


def extract(xml, span, context, ticks, quiet, other, fn, omitted, *, second=False):
    """One pre-bound speaker turn. Intervals are half open on a common native clock.

    quiet is a positive acoustic annotation, other contains all competing
    speakers' activity in the recording. Neither is inferred from a word gap.
    """
    require(context in (None,0,1) and span.session and span.person and
            all(isinstance(x,Integral) for x in (ticks,span.start,span.stop,span.sequence))
            and ticks>0 and 0<=span.start<span.stop, 'Invalid turn')
    if context is None or other is None:
        return []
    silent=_gaps(quiet,span)
    busy=list(other)
    require(all(isinstance(a,Integral) and isinstance(b,Integral) and 0<=a<b
                for a,b in busy),'Invalid activity')
    candidates=[]
    for part,words in enumerate(_runs(xml,span.start,span.stop,ticks,second)):
        turn=primary.Turn(span.session,span.person,span.fold,context,words)
        if second:
            rows=audit.scan(turn,fn,omitted)
        else:
            rows=((e.index,e.marker,e.seconds,e.surprise) for e in primary.events(turn,fn,omitted))
        for index,marker,duration,surprise in rows:
            start=words[index-1][1]
            if marker in ('uh','um'):
                start=words[index-2][1]
            stop=words[index][2]
            cast=Fraction if second else Decimal
            left,right=cast(str(start))*ticks,cast(str(stop))*ticks
            if any(a<right and left<b for a,b in busy):
                continue
            if marker=='silence' and not _confirmed(silent,words[index-1][2],words[index][1],ticks,second):
                continue
            # Preserve original within-turn position even after exclusion.
            candidates.append((part,index,marker,duration,surprise))
    return candidates
