"""ICSI source timing support, before any outcome join.
DESIGN CHECK (2026-12-24)
Lessons read: LESSONS sections 2 to 5 and CONTROLS sections 1 and 6.
Gates, null/alternative/direction: under the null, counting another speaker
as silence can increase false evidence. Under the alternative a rounding
error can lower coverage. Verify all microphones and both boundaries.
Verdict bands per arm, exhaustive: hold gaps with unavailable support,
reject disagreement and pass only agreement for further source review.
"""
from decimal import Decimal, ROUND_CEILING, ROUND_FLOOR
from fractions import Fraction
import numpy as np
from .week15 import require
from . import week17_align_primary as first, week17_align_verify as second


def quiet(pcm,rate):
    left,hit=first.frames(pcm,rate)
    right,clip=second.frames(pcm,rate)
    require(np.array_equal(left,right) and np.array_equal(hit,clip),'Power disagreement')
    peak=int(left[~hit].max(initial=0))
    q=(left<=peak//10000) & ~hit & (left>0)
    max_a=int(np.max(np.where(clip,0,right)))
    require(np.array_equal(q,(right*10000<=max_a)&(~clip)&(right>0)), 'Quiet disagreement')
    return q


def combine(aggregate,current):
    if aggregate is None:
        return current.copy()
    n=min(len(aggregate),len(current))
    return aggregate[:n] & current[:n]


def bounds(a,b):
    # Grid starts at 15 ms. Demand quiet in every bin touching [a,b).
    lo,hi=Decimal(str(a)),Decimal(str(b))
    start=int((100*lo-Decimal('1.5')).to_integral_value(rounding=ROUND_FLOOR))
    end=int((100*hi-Decimal('1.5')).to_integral_value(rounding=ROUND_CEILING))
    return start,end


def replay_bounds(a,b):
    before=Fraction(str(a))*1000-15
    after=Fraction(str(b))*1000-15
    return before//10,-((-after)//10)


def qualify(joint,streams,candidates):
    from collections import Counter
    require(len(streams)>1 and len(joint)==min(map(len,streams)),'Partial coverage')
    missing=np.r_[0,np.cumsum(~joint,dtype=np.int64)]
    stats=Counter(gaps=0,covered=0,low=0)
    for a,b in candidates:
        lo,hi=bounds(a,b)
        require((lo,hi)==replay_bounds(a,b),'Grid phase disagreement')
        long=Decimal(str(b))-Decimal(str(a))>=Decimal('.15')
        require(long==(Fraction(str(b))-Fraction(str(a))>=Fraction(3,20)),'Duration disagreement')
        if not long:
            continue
        stats['gaps']+=1
        if not (0<=lo<hi<=len(joint)):
            continue
        stats['covered']+=1
        supported=missing[hi]==missing[lo]
        require(supported==all(x[lo:hi].all() for x in streams),'Joint mask disagreement')
        stats['low']+=int(supported)
    return stats


def candidates(bundle,track,participant):
    from pathlib import PurePosixPath
    from collections import Counter
    from xml.etree import ElementTree as ET
    from . import week17_pointers as links
    from . import week17_readers as words
    tag=PurePosixPath(track).name
    target='ICSI/DialogueActs/'+tag.removesuffix('.words.xml')+'.dialogue-acts.xml'
    if target not in bundle.namelist():
        return
    nodes,index=links.load_track(bundle.read(track))
    keys=sorted(index.items())
    used=Counter()
    spans=[]
    for act in ET.fromstring(bundle.read(target)):
        if act.tag.split('}')[-1]!='dialogueact':
            continue
        parts=[c.get('href','') for c in act if c.tag.split('}')[-1]=='child']
        match=links.group(parts,tag,index)
        require(match==links.check_links(parts,tag,keys),'Changed link')
        if match:
            used.update(match)
            if participant and act.get('participant')==participant:
                spans.append(match)
    for ids in spans:
        if any(used[k]!=1 for k in ids) or not links.clock(nodes[k] for k in ids):
            continue
        # Preserve source boundaries and adjacency. Never bridge invalid words.
        prev=None
        for k in ids:
            elem=nodes[k]
            if elem.tag.split('}')[-1]!='w':
                prev=None
                continue
            pair=list(words.tokens(ET.tostring(elem),False))
            if len(pair)!=1 or pair[0][1]!='timed' or pair[0][0][0] in ('uh','um'):
                prev=None
                continue
            word=pair[0][0]
            if prev is not None and prev[2]<=word[1]:
                yield prev[2],word[1]
            prev=word
