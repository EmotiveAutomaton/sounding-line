"""Clocked room-response component of SOCIAL-3. No identifiers or text checkpoints.
DESIGN CHECK (2026-12-24)
Lessons read: LESSONS sections 2 to 5 and CONTROLS sections 1 and 6.
Gates, null/alternative/direction: compressed time and extra turns from speech
overlap can inflate transmission. Dropping poor clocks after seeing responses
can erase it. Mark eligibility with the registered clock and source masks.
Verdict bands per arm, exhaustive: hold changed identity, failed null or absent
temporal overlap. Save only local sufficient statistics until all rooms join.
"""
from collections import Counter
from bisect import bisect_right
from pathlib import Path
from xml.etree import ElementTree as ET
from zipfile import ZipFile
import numpy as np

from runners.stage14.common import now,atomic,freeze,read,filehash,REPO
from .week15 import require,digest
from . import week17 as w,week17_gate as gate,week17_forums as lang
from . import week17_turn_source as source,week17_joint_records as auth

a=source.activity
chain=source.chain
PARENTS=[w.HOLM,'SOCIAL-bind','SOCIAL-3-cal']
UNITS=['W17-SOCIAL-3-discussion-'+str(i+1) for i in range(5)]
MEMORY,FORECAST=4,2800
HZ=chain.HZ


def ready():
    require(gate.audit('SOCIAL-3')['passed'],'Control')
    gate.authenticated(w.HOLM)
    a.ch.original()
    a.cc.decoder_proof()


def inputs(u):
    i=UNITS.index(u)
    d=auth.engineering(source.UNITS[i])
    item=read(d/'RESERVATION.json')['review']
    return [Path(m.__file__) for m in (a,a.ch,a.cc,a.cc.native,a.ch.sources,chain,chain.ptr,chain.grid,
            source,gate,auth,lang)]+[a.ch.MANIFEST,a.ch.CORE,a.ch.PRIOR,a.ch.transcript_archive(),
            a.cc.DECODER,w.STATE/'reviews'/item['review'],d/'COMPLETE.json',d/'cell-turnchain.json',
            REPO/'tools/week17_companion_slots.py',w.DESIGN/'DISCUSSION.md',
            REPO/'tests/test_week17_discussion.py']


def phrases(z,track):
    name=Path(track).name
    stem=name.removesuffix('.words.xml')
    nodes,idx=chain.ptr.load_track(z.read(track))
    graph=sorted(idx.items())
    for t in ET.fromstring(z.read('ICSI/DialogueActs/'+stem+'.dialogue-acts.xml')):
        if t.tag.split('}')[-1]!='dialogueact' or not chain.clock(t):
            continue
        ids=chain.links(t,name,idx,graph)
        text=' '.join((nodes[j].text or '') for j in ids or () if nodes[j].tag.split('}')[-1]=='w')
        yield chain.clock(t),text


def active(samples):
    """Measure 20 ms frame starts on the annotated microphone. No padding."""
    span=HZ//50
    n=len(samples)//span
    if n<3:
        return None
    x=samples[:n*span].astype(float).reshape(n,span)
    power=x.var(1)
    if power.max()<=0:
        return None
    high=power>=power.max()*.01
    return float((int(high[0])+int(np.sum(high[1:] & ~high[:-1])))*50/n)


def intervals(masks):
    merged=[]
    for start,stop in sorted(masks):
        if merged and start<=merged[-1][1]:
            merged[-1]=(merged[-1][0],max(merged[-1][1],stop))
        else:
            merged.append((start,stop))
    left=[x for x,_ in merged]
    def touch(a,b):
        k=bisect_right(left,b-1)-1
        return k>=0 and merged[k][1]>a
    return touch


def windows(ts,barriers,prior):
    counts=Counter()
    prior_speakers=set()
    rows=[]
    speed=0.
    maxend=0
    for j,(lo,hi,who,good,tokens,angle,rate,onsets) in enumerate(ts):
        if j>0:
            speed=.8*speed+.2*float(lo-ts[j-1][0]<HZ)
        if good and counts and j+4<len(ts) and lo>=maxend:
            later=ts[j+1:j+5]
            other=[t for t in later if t[2]!=who]
            unique={t[2] for t in other}
            if (other and all(t[3] for t in later) and all(u[0]<v[0] for u,v in zip(ts[j:j+4],later))
                and hi<=later[0][0] and not barriers(lo,max(t[1] for t in later))):
                score,novelty=lang.language(prior,counts,tokens)
                link,hype,_=angle
                # Every responding speaker contributes one first act, in clock order.
                first=[next(t for t in other if t[2]==k) for k in sorted(unique)]
                rows.append([score,novelty,link,hype,np.log1p(len(tokens)),speed,
                             np.log1p((lo-maxend)/HZ),np.log1p(j),np.log1p((hi-lo)/HZ),
                             rate,onsets,-np.log1p((other[0][0]-hi)/HZ),
                             len({t[2] for t in other if t[5][2]}),
                             len(unique-prior_speakers),len(unique),
                             np.mean([t[6] for t in first]),np.mean([t[7] for t in first])])
        maxend=max(hi,maxend)
        if good:
            counts.update(tokens)
            prior_speakers.add(who)
    return rows


def room(z,key,tracks,people,masks,prior,tick):
    length=min(clock[0] for _,_,_,clock in tracks)
    breaks=list(masks)+chain.faults(key,length)
    excluded=intervals(breaks)
    acts=[]
    who=set()
    for track,path,item,clock in tracks:
        actor=people[tuple(Path(track).name.split('.')[:2])]
        require(actor not in who and clock[1]==HZ,'Room clock')
        who.add(actor)
        events,_,miss,_=chain.source(z,track,actor,length)
        breaks.extend(miss)
        samples,rate=a.cc.native.decode_sphere(path,item,a.cc.DECODER)
        require((len(samples),rate)==clock,'Acoustic source drift')
        for (lo,hi,person,hull),((left,right),text) in zip(events,phrases(z,track),strict=True):
            require((lo,hi,actor)==(left,right,person),'Clock join')
            usable=bool(hull and not excluded(lo,hi))
            onset=active(samples[hull[0]:hull[1]]) if usable else None
            tokens=lang.words(text) if usable else ()
            ok=bool(tokens and onset is not None)
            acts.append((lo,hi,actor,ok,tokens,lang.profile(text) if ok else None,
                         len(tokens)*HZ/(hi-lo),onset))
        del samples
        tick()
    acts.sort(key=lambda row:row[:3])
    rows=windows(acts,intervals(breaks),prior) if len(who)>=4 else []
    out=dict(eligible=len(rows),tracks=len(tracks),turns=len(acts))
    if len(rows)>=2:
        x=np.array(rows,float)
        x-=x.mean(0)
        out['gram']=(x.T@x).tolist()
    return out


def measure(u,d):
    ready()
    rooms,parts=a.layout()
    i=UNITS.index(u)
    ref=read(auth.engineering(source.UNITS[i])/'cell-turnchain.json')['data']
    require(ref['group']==digest(parts[i]) and ref['partition']==digest(parts),'Partition')
    # Exact uniform non-adaptive reference. No vocabulary learned from future turns.
    prior=np.full(lang.BUCKETS,1./lang.BUCKETS)
    with ZipFile(a.ch.transcript_archive()) as archive:
        masks=chain.grid.redactions(archive.read('doc/all.blp'))
    rows=[]
    complete=0
    def tick():
        nonlocal complete
        complete+=1
        atomic(d/'WORK.json',dict(at=now(),tracks=complete,rooms=len(rows),expected=ref['counts']['decoded']))
    with ZipFile(a.ch.CORE) as z:
        speakers=a.ch.sources.speakers(z,False)
        for key in parts[i]:
            rows.append(room(z,key,rooms[key],speakers,masks.get(key,[]),prior,tick))
    require(len(rows)==ref['counts']['rooms'] and complete==ref['counts']['decoded'],'Source completeness')
    return dict(rows=rows,tracks=complete,partition=digest(parts),shard=digest(parts[i]))


def fixture(u):
    require(u in UNITS,'Unit')
    hit=intervals([(3,9),(8,11),(21,29)])
    require(not hit(0,3) and hit(10,12) and not hit(11,21),'Overlap')
    require(active(np.zeros(HZ)) is None,'No signal')
    return dict(width=4,overlap=True,clock=HZ)


def assemble(u,d,token,replay=False):
    f=d/'cell-discussion.json'
    if not replay:
        data=measure(u,d)
        freeze(f,dict(unit=u,token=token,data=data,sha=digest(data)))
    row=read(f)
    payload=row['data']
    require(row['unit']==u and row['token']==token and digest(payload)==row['sha'],'Replay')
    require(sum(v['tracks'] for v in payload['rows'])==payload['tracks'],'Partition size')
    for v in payload['rows']:
        if 'gram' in v:
            g=np.array(v['gram'])
            require(g.shape==(17,17) and np.isfinite(g).all() and np.allclose(g,g.T),'Matrix')
    return dict(unit=u,sample=payload['tracks'],rows=[dict(verified=True)],
                limit='Partial matched-microphone coverage. Actor word rate and within-turn energy onsets are proxies.')
