"""Build local within-turn pitch summaries from aligned, single-clock streams.
DESIGN CHECK (2026-12-24)
Lessons read: LESSONS sections 2 to 5 and CONTROLS sections 1 and 6.
Gates, null/alternative/direction: crossing a side boundary can invent a false
positive reduction under the null. Under the alternative, adding a partner's
pitch can falsely depress recovery. Keep only complete same-side frames and
the immediately preceding partner turn, and reject split identities.
Verdict bands per arm, exhaustive: reject ambiguous keys, withhold unsupported
turns and require two concordant implementations before any inference.
"""
from collections import defaultdict
from dataclasses import dataclass
from math import isfinite,log2
from numbers import Integral
from statistics import fmean,stdev
from .week15 import require


@dataclass(frozen=True)
class Span:
    session: str
    sequence: int
    person: str
    fold: int
    start: int
    stop: int


@dataclass(frozen=True)
class Frame:
    session: str
    person: str
    start: int
    stop: int
    hz: float


def join(spans,frames,contexts):
    """Use integer ticks on one source clock. Keep missing turns in the order."""
    spans=list(spans)
    sessions=defaultdict(list)
    folds={}
    for t in spans:
        row=sessions[t.session]
        require(t.person and t.session and all(isinstance(x,Integral) for x in (t.start,t.stop,t.sequence)) and
                0<=t.start<t.stop and
                (not row or t.sequence==row[-1].sequence+1 and t.start>=row[-1].start),
                'Invalid turn chain')
        for ident in [('person',t.person),('session',t.session)]:
            require(folds.setdefault(ident,t.fold)==t.fold,'Fold leakage')
        row.append(t)
    keys={(t.session,t.sequence) for t in spans}
    require(keys==set(contexts) and all(v in (0,1,None) for v in contexts.values()),'Context coverage')
    data=defaultdict(list)
    channel={}
    for f in frames:
        key=f.session,f.person
        require(isinstance(f.start,Integral) and isinstance(f.stop,Integral) and
                f.start>channel.get(key,-1),'Backward or duplicate frame')
        channel[key]=f.start
        data[f.session].append(f)
    require(set(data)<=set(sessions),'Unmapped recording')
    output=[]
    for session,turns in sessions.items():
        samples=defaultdict(list)
        members={t.person for t in turns}
        active=[]
        index=0
        for f in sorted(data[session],key=lambda x:x.start):
            require(f.person in members and 0<=f.start<f.stop,'Frame key')
            while index<len(turns) and turns[index].start<f.stop:
                active.append(turns[index])
                index+=1
            active=[t for t in active if t.stop>f.start]
            overlap=[t for t in active if t.start<f.stop]
            if len(overlap)!=1 or f.hz is None or not isfinite(f.hz) or f.hz<=0:
                continue
            t=overlap[0]
            if t.person==f.person and t.start<=f.start and f.stop<=t.stop:
                samples[t.sequence].append(12*log2(f.hz))
        previous=None
        for t in turns:
            values=samples[t.sequence]
            center=fmean(values) if len(values)>=10 else None
            spread=stdev(values) if center is not None else None
            partner=None
            if previous and previous[0].person!=t.person and previous[0].stop<=t.start:
                partner=previous[1]
            output.append((session,t.sequence,t.person,t.fold,contexts[session,t.sequence],
                           len(values),center,spread,partner))
            previous=(t,center)
    return output
