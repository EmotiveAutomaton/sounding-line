"""Turn ownership for ICSI pitch. Keep every intervening source act.
DESIGN CHECK (2026-12-24)
Lessons read: LESSONS sections 2 to 5 and CONTROLS sections 1 and 6.
Gates, null/alternative/direction: under the null deleting an intervening
speaker can increase apparent matching. Under the alternative a wrong
boundary can lower support. Test overlap chains, ties and missing turns.
Verdict bands per arm, exhaustive: reject disagreements, preserve uncertainty
and return coverage only. No contextual label, response or effect.
"""
from bisect import bisect_left, bisect_right
from collections import Counter
from decimal import Decimal, InvalidOperation, ROUND_CEILING, ROUND_FLOOR
from fractions import Fraction
from math import ceil, floor, isclose
from pathlib import PurePosixPath
from xml.etree import ElementTree as ET
from .week15 import require
from . import week17_pitch_grid as grid, week17_pointers as ptr
from . import week17_pitch as pitch, week17_pitch_audit as audit

HZ=grid.HZ


def clock(node,inside=False):
    left=node.get('starttime')
    right=node.get('endtime')
    try:
        a,b=Decimal(left),Decimal(right)
    except (TypeError,InvalidOperation):
        return None
    if not a.is_finite() or not b.is_finite() or a<0 or b<=a:
        return None
    low,high=(ROUND_CEILING,ROUND_FLOOR) if inside else (ROUND_FLOOR,ROUND_CEILING)
    start=int((a*HZ).to_integral_value(rounding=low))
    end=int((b*HZ).to_integral_value(rounding=high))
    x,y=Fraction(left)*HZ,Fraction(right)*HZ
    other=(ceil(x),floor(y)) if inside else (floor(x),ceil(y))
    require((start,end)==other,'Different source clocks')
    return (start,end) if end>start else None


def faults(room,end):
    # Keep these turns in order. The flags only mark windows needing review.
    if room=='Bmr001':
        return [(0,end)]
    if room=='Bmr002' and end>440*HZ:
        return [(440*HZ,end)]
    if room=='Bmr023':
        return [(0,min(end,30*HZ)),(max(0,end-30*HZ),end)]
    return []


def touching(ranges,left,right):
    return any(a<right and b>left for a,b in ranges)


def adjacent(turns,valid,barriers):
    # Include invalid but located turns in the running maximum and the next onset.
    high=0
    prev_ok=False
    result=[]
    for j,t in enumerate(turns):
        require(t.sequence==j and t.start<t.stop and (j==0 or turns[j-1].start<=t.start),'Clock order')
        nxt=turns[j+1].start if j+1<len(turns) else t.stop
        ok=valid[j] and high<=t.start and t.stop<=nxt
        if j and ok and prev_ok:
            prev=turns[j-1]
            if prev.person!=t.person and not touching(barriers,prev.start,t.stop):
                result.append((j-1,j))
        high=max(high,t.stop)
        prev_ok=ok
    return result


def rebuild(turns,valid,barriers):
    # Count all intersections with the span from the previous onset through
    # the present end. Exactly the two members must be present.
    starts=sorted(t.start for t in turns)
    ends=sorted(t.stop for t in turns)
    left=sorted(a for a,b in barriers)
    right=sorted(b for a,b in barriers)
    pairs=[]
    for a,b in zip(turns,turns[1:]):
        if not(valid[a.sequence] and valid[b.sequence]) or a.person==b.person or a.stop>b.start:
            continue
        if bisect_left(starts,b.stop)-bisect_right(ends,a.start)!=2:
            continue
        if bisect_left(left,b.stop)==bisect_right(right,a.start):
            pairs.append((a.sequence,b.sequence))
    return pairs


def paired(turns,frames,usable,barriers):
    # Retain the entire order even for turns without sufficient voiced frames.
    keys={(t.session,t.sequence):None for t in turns}
    left=pitch.join(turns,frames,keys)
    right=audit.reconstruct(turns,frames,keys)
    require(len(left)==len(right)==len(turns)==len(usable),'Lost source act')
    for x,y in zip(left,right):
        require(x[:6]==y[:6] and len(x)==len(y)==9,'Source identity drift')
        for a,b in zip(x[6:],y[6:]):
            require((a is None and b is None) or (a is not None and b is not None
                    and isclose(a,b,rel_tol=1e-10,abs_tol=1e-9)),'Pitch disagreement')
    eligible=[v and x[6] is not None for v,x in zip(usable,left)]
    direct=adjacent(turns,eligible,barriers)
    reverse=rebuild(turns,[v and x[6] is not None for v,x in zip(usable,right)],barriers)
    require(direct==reverse,'Incorrect predecessor')
    for i,j in direct:
        require(left[j][8]==left[i][6] and right[j][8]==right[i][6],'Skipped or missing predecessor')
    return direct,sum(eligible)


def links(node,tag,idx,other):
    refs=[c.get('href','') for c in node if c.tag.split('}')[-1]=='child']
    ids=ptr.group(refs,tag,idx)
    require(ids==ptr.check_links(refs,tag,other),'Source link discrepancy')
    return ids


def source(z,track,person,length):
    tag=PurePosixPath(track).name
    stem=tag.removesuffix('.words.xml')
    names=set(z.namelist())
    path='ICSI/DialogueActs/'+stem+'.dialogue-acts.xml'
    parts='ICSI/Segments/'+stem+'.segs.xml'
    require(parts in names and path in names,'Absent layer')
    nodes,idx=ptr.load_track(z.read(track))
    other=sorted(idx.items())
    barriers=[]
    words={i:clock(node) for i,node in enumerate(nodes) if node.tag.split('}')[-1]=='w'}
    observed=[v for v in words.values() if v]
    coverage=Counter()
    blocked=set()
    for seg in ET.fromstring(z.read(parts)):
        if seg.tag.split('}')[-1]!='segment':
            continue
        span=clock(seg)
        ids=links(seg,tag,idx,other)
        exclude=(not span or not ids or seg.get('participant')!=person or
                 seg.get('timing-provenance') not in ('segment','dialogueact') or
                 seg.get('digittask','false').lower() not in ('false','0','no') or
                 seg.get('closemic','true').lower() not in ('true','1','yes'))
        if ids:
            coverage.update(ids)
        if exclude:
            blocked.update(ids or ())
            if span:
                barriers.append(span)
            elif not ids:
                barriers.append((0,length))
    acts=[]
    count=Counter()
    missing=0
    for ann in ET.fromstring(z.read(path)):
        if ann.tag.split('}')[-1]!='dialogueact':
            continue
        span=clock(ann)
        ids=links(ann,tag,idx,other)
        if ids:
            count.update(ids)
        if not span:
            # No defensible global position. Never invent a predecessor through it.
            missing+=1
            barriers.append((0,length))
            continue
        acts.append((span,ids,ann))
    # A segment with no attached dialogue act is still observable speech.
    for i,w in words.items():
        if w and (count[i]!=1 or i in blocked or coverage[i]!=1):
            barriers.append(w)
    events=[]
    for (a,b),ids,ann in acts:
        good=bool(ids and b<=length and ann.get('participant')==person and
                  all(count[k]==1 for k in ids) and ptr.clock(nodes[k] for k in ids))
        hull=None
        if good:
            ix=[k for k in ids if k in words]
            good=bool(ix) and all(coverage[k]==1 and k not in blocked for k in ix)
            if good:
                bounds=[clock(nodes[k],True) for k in ix]
                inside=clock(ann,True)
                if inside and all(bounds):
                    lo=max(inside[0],min(t[0] for t in bounds))
                    hi=min(inside[1],max(t[1] for t in bounds))
                    if lo+grid.FRAME<=hi:
                        hull=(lo,hi)
        events.append((a,b,person,hull))
    return events,observed,barriers,missing
