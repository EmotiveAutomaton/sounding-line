"""SOCIAL-1 preparation. Timing, held vocabulary and paired cluster reductions.
DESIGN CHECK (2026-12-23)
Lessons read: LESSONS sections 2 to 5 and CONTROLS sections 1 and 6.
Gates, null/alternative/direction: under the null, training leakage can create a false
positive. Under the alternative, a broken join or an omitted cluster can hide a gain
in either direction. Verify support, fold separation, control decisions and replay.
Verdict bands per arm, exhaustive: hold an invalid control, mark inadequate support,
otherwise require independent agreement and the six-place Holm check before a reading.
"""
from collections import Counter
from dataclasses import dataclass
from decimal import Decimal
import math
import numpy as np
from .week15 import require
from . import week17_coef as coef,week17_paired as paired


@dataclass(frozen=True)
class Turn:
    session: str
    speaker: str
    fold: int
    context: int
    words: tuple  # (word key, onset, offset). Never serialized.


@dataclass(frozen=True)
class Event:
    speaker: str
    session: str
    fold: int
    context: int
    token: str
    index: int
    marker: str
    seconds: float
    surprise: float


def language(training,held):
    """Held people and partners never enter unigram or bigram counts."""
    require(training and held and {v.speaker for v in training}.isdisjoint(v.speaker for v in held)
            and {v.session for v in training}.isdisjoint(v.session for v in held),'Crossed speech holdout')
    u=Counter()
    bigram=Counter()
    previous=Counter()
    for turn in training:
        words=[w for w,a,b in turn.words if w not in ('um','uh')]
        u.update(words)
        pairs=list(zip(['<s>']+words,words))
        bigram.update(pairs)
        previous.update(x for x,y in pairs)
    require(u,'Unavailable reference vocabulary')
    total=u.total()+len(u)+1
    def cost(a,b):
        # One reserved unknown class. Keep its probability independent of held vocabulary.
        uni=(u[b]+1)/total
        return -math.log((bigram[a,b]+5*uni)/(previous[a]+5))
    return cost


def events(turn,cost,excluded):
    """One timed opportunity per next content word. Refuse overlapped or stacked markers."""
    seq=turn.words
    require(all(np.isfinite(a) and np.isfinite(b) and a<b for _,a,b in seq),'Invalid word clock')
    result=[]
    for i in range(1,len(seq)):
        token,start,_=seq[i]
        if token in excluded or token in ('um','uh'):
            continue
        prev,a,b=seq[i-1]
        if b>start:
            continue
        if prev in ('um','uh'):
            if i<2 or seq[i-2][0] in ('um','uh') or seq[i-2][2]>a:
                continue
            marker=prev
            before=seq[i-2][0]
            duration=Decimal(str(b))-Decimal(str(a))
        else:
            before=prev
            # Subtract the decimal annotations before converting the interval
            # to seconds. A 150 ms gap at 61.15 s otherwise rounds down.
            duration=Decimal(str(start))-Decimal(str(b))
            marker='silence' if duration>=Decimal('0.15') else 'rushed'
        result.append(Event(turn.speaker,turn.session,turn.fold,turn.context,token,i,marker,
                            float(duration),cost(before,token)))
    return result


def match(rows,threshold):
    """Match within speaker and context before reading response variables. Do not reuse silence."""
    require(np.isfinite(threshold),'Training threshold')
    cells={}
    durations={}
    for j,v in enumerate(rows):
        if v.marker not in ('um','uh','silence'):
            continue
        require(math.isfinite(v.seconds) and v.seconds>0,'Invalid duration')
        durations[j]=Decimal(str(v.seconds))
        key=(v.speaker,v.fold,v.context,v.surprise>threshold)
        cells.setdefault(key,{}).setdefault(v.marker,[]).append(j)
    pairs=[]
    for group in cells.values():
        pool=set(group.get('silence',[]))
        for i in sorted(group.get('uh',[])+group.get('um',[])):
            # Same ordering as absolute log distance, with a symmetric
            # inclusive 5:4 boundary and an input-order tie break.
            options=[]
            for j in pool:
                lo,hi=sorted((durations[i],durations[j]))
                if 4*hi<=5*lo:
                    options.append((hi/lo,j))
            if options:
                _,j=min(options)
                pairs.append((i,j))
                pool.remove(j)
    return sorted(pairs)


def signals(marker,y,controls,people,cluster,cluster_order):
    """Two slopes over the common silence reference. Fixed effects inside each speaker."""
    marker=np.asarray(marker)
    require(set(marker)=={'uh','um','silence'} and np.isfinite(y).all(),'Marker support')
    require(len(np.unique(cluster))>=11 and len(set(people))>=11,'Contributors')
    order=np.asarray(cluster_order)
    require(np.array_equal(order,np.unique(order)) and set(cluster)<=set(order),'Cluster order')
    slots=np.searchsorted(order,np.unique(cluster))
    scores=[]
    for key,rival in [('um','uh'),('uh','um')]:
        x=(marker==key).astype(float)
        z=(marker==rival).astype(float)
        num,den=coef.partial(x,y,[*controls.T,z],cluster,(people,))
        require((den>1e-12).sum()>=11,'Insufficient informative clusters')
        table=np.zeros((2,len(order)))
        table[:,slots]=np.array([num,den])
        scores.append(table)
    return scores


def summarize(contributions,seed):
    """Order um/uh uptake, um/uh standing, clamping, accommodation. All share draws."""
    require(len(contributions)==6,'Missing arm')
    pairs=paired.paired(np.random.default_rng(seed),*contributions)
    gain=paired.combine(pairs,[.5,.5,-.5,-.5,0,0])
    return gain,pairs[-2],pairs[-1]


def pitch(context,spread,partner,center,control,who,cluster):
    """Return two distinct slopes, with opposite context direction for restriction."""
    require(len(set(who))>=11 and len(np.unique(cluster))>=11,'Unsafe pitch support')
    change=coef.partial(-context,spread,[*control.T,partner],cluster,(who,))
    entrain=coef.partial(partner,center,[*control.T,context],cluster,(who,))
    require(min((d>1.e-12).sum() for _,d in (change,entrain))>=11,'Pitch rank')
    return change,entrain
