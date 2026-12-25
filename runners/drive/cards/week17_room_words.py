"""W17 DERIVE-2. A prefix-only language measurement for meeting clocks.
DESIGN CHECK (2026-12-25)
Lessons read: LESSONS sections 2 to 5 and CONTROLS sections 1 and 6.
Gates, null/alternative/direction: under the null, timing errors can bias
the apparent gain upward by including future words. Under the alternative
dropping quiet windows could increase gains. Keep all assigned windows,
including silence. Stop on a changed order or an unavailable source.
Verdict bands per arm, exhaustive: both prior qualifications are required.
Reject timing, replay and hash drift. Otherwise measure locally, without a vote.
"""
from pathlib import Path
from zipfile import ZipFile
from xml.etree import ElementTree as ET
import numpy as np
from runners.stage14.common import REPO,read,now,filehash,freeze,atomic
from .week15 import require,digest
from . import week17_room_modal as c,week17_modal_words as lex

w,audio,auth=c.w,c.room.g,c.auth
a,chain,HZ=audio.a,audio.chain,audio.HZ
PARENTS=c.PARENTS
UNITS=[f'W17-DERIVE-2-jointwords-{i}' for i in range(5)]
MEMORY,FORECAST=5,1400
TEST=REPO/'tests/test_week17_room_words.py'
LINK=REPO/'tools/week17_room_modal_next.py'
DOC=w.DESIGN/'ROOM_WORDS.md'


def sources():
    return c.inputs(c.UNITS[0])+[Path(x.__file__) for x in
            (c,a,a.ch,a.ch.sources,chain,chain.ptr,audio.grid,lex,lex.raw,lex.raw.view)]+[
            TEST,LINK,DOC,a.ch.MANIFEST,a.ch.PRIOR,a.ch.CORE,a.ch.transcript_archive(),
            lex.raw.view.MODEL]+lex.raw.view.model_files()


def terminals(units):
    return [w.RAW/u/f for u in units for f in ('COMPLETE.json','RESULT.json','CHECKS.json')]


def inputs(u):
    require(u in UNITS,'Scope')
    return sources()+terminals(c.UNITS+c.room.UNITS+audio.rooms.UNITS)


def eligible(rows,key):
    require(set(rows)==set(c.UNITS),'Missing bank')
    histories={}
    null={}
    for u,(h,label,dose) in c.GRID.items():
        r=rows[u]
        world=label.split('-')[1]
        require(r['layout']==key and r['world']==label and r['h']==h and r['masks']==list(c.MASKS)
                and len(r['calls'])==2 and all(type(t)==int and 0<=t<=200 for t in r['calls'])
                and histories.setdefault(world,r['history'])==r['history'],'Unpaired control')
        if not dose:
            null[h,world]=r['calls']
    return [[mask,h] for j,mask in enumerate(c.MASKS) for h in (1,5)
            if max(null[h,'smooth'][j],null[h,'axes'][j])<=10]


def screens():
    _,key=c.ready()
    data={}
    for u in c.UNITS:
        d=auth.engineering(u)
        result=read(d/'RESULT.json')
        require(c.assemble(u,d,read(d/'COMPLETE.json')['review'],True)==result,'Control replay')
        data[u],=result['rows']
    return eligible(data,key)


def ready():
    keep=screens()
    require(keep,'No eligible setting')
    for u in c.room.UNITS:
        auth.engineering(u)
    a.ch.original()
    return keep


def phrases(z,track,events):
    name=Path(track).name
    stem=name.removesuffix('.words.xml')
    xml=ET.fromstring(z.read('ICSI/DialogueActs/'+stem+'.dialogue-acts.xml'))
    nodes,idx=chain.ptr.load_track(z.read(track))
    graph=sorted(idx.items())
    acts=[ann for ann in xml if ann.tag.split('}')[-1]=='dialogueact' and chain.clock(ann)]
    require(len(acts)==len(events),'Act count')
    for ann,(left,right,actor,hull) in zip(acts,events):
        require(chain.clock(ann)==(left,right),'Clock order')
        if not hull:
            continue
        require(ann.get('participant')==actor,'Channel identity')
        ids=chain.links(ann,name,idx,graph)
        words=[nodes[j] for j in ids if nodes[j].tag.split('}')[-1]=='w']
        spans=[chain.clock(node) for node in words]
        require(words and all(spans),'Unknown word clock')
        # Round outwards and retain both the full act and all of its words.
        yield (min(left,min(t[0] for t in spans)),max(right,max(t[1] for t in spans)),
               ' '.join((node.text or '').strip() for node in words).strip())


def prefixes(entries,idx):
    by={int(j):[] for j in idx}
    for start,stop,text in entries:
        j=start//(21*HZ)
        if j in by and start<stop<=(21*j+16)*HZ and text:
            by[j].append((start,stop,text))
    return [' '.join(t[2] for t in sorted(row,key=lambda x:x[:2])) for row in by.values()]


def measure(ix,d,keep):
    layout,parts=a.layout()
    src=auth.engineering(audio.UNITS[ix])
    record=read(src/'cell-acoustic-grid.json')['data']
    prior=read(auth.engineering(audio.rooms.UNITS[ix])/'cell-discussion.json')['data']
    require(record['partition']==digest(parts)==prior['partition'] and
            digest(parts[ix])==prior['shard'] and len(parts[ix])==len(record['rooms']),'Order drift')
    encode=lex.raw.view.encoder()
    axes=lex.basis(encode)
    stats=[]
    done=0
    with ZipFile(a.ch.CORE) as z,ZipFile(a.ch.transcript_archive()) as masks:
        actors=a.ch.sources.speakers(z,False)
        redactions=audio.grid.redactions(masks.read('doc/all.blp'))
        for j,key in enumerate(parts[ix]):
            tracks=layout[key]
            row=record['rooms'][j]
            require(row['channels']==len(tracks),'Lost channel')
            if 'hold' in row:
                require(len(tracks)<4,'Coverage')
                continue
            p=src/f'room-{j:02d}.npz'
            require(filehash(p)==row['sha'],'Clock changed')
            with np.load(p,allow_pickle=False) as bins:
                barred,warning=bins['barred'],bins['warning']
                idx,strict=c.clock(barred,warning)
            if not len(idx):
                continue
            length=min(clock[0] for _,_,_,clock in tracks)
            require(length//HZ==row['seconds']==len(barred),'Duration')
            barriers=list(redactions.get(key,[]))
            order=set()
            y=np.zeros((len(idx),len(tracks),14))
            for k,(track,_,_,clock) in enumerate(tracks):
                ident=actors[tuple(Path(track).name.split('.')[:2])]
                require(ident and ident not in order and clock[1]==HZ,'Speaker order')
                order.add(ident)
                events,_,uncertain,_=chain.source(z,track,ident,length)
                barriers.extend(uncertain)
                text=prefixes(phrases(z,track,events),idx)
                require(len(text)==len(idx),'Prefix coverage')
                for b,t in enumerate(text):
                    y[b,k]=lex.project(t,encode,axes)
                done+=1
                atomic(d/'WORK.json',dict(at=now(),tracks=done,rooms=len(stats)))
            starts=np.arange(len(barred))*HZ
            require(np.array_equal(barred,audio.intersect(starts,starts+HZ,barriers)) and
                np.array_equal(warning,audio.intersect(starts,starts+HZ,chain.faults(key,length))),
                'Barrier mismatch')
            f=d/f'prefix-{j:02d}.npy'
            with f.open('xb') as fp:
                np.save(fp,y,allow_pickle=False)
            stats.append(dict(j=j,shape=list(y.shape),source=row['sha'],sha=filehash(f)))
    return dict(ix=ix,keep=keep,rooms=stats,basis=c.m.digest_bytes(axes))


def fixture(u):
    idx=[0,2,3]
    x=prefixes([(0,16*HZ,'a'),(16*HZ-1,16*HZ+1,'b'),(21*HZ,22*HZ,'c'),
                (41*HZ,43*HZ,'d'),(43*HZ,44*HZ,'e')],idx)
    require(x==['a','e',''],'History boundary or silence')
    return dict(part=UNITS.index(u),prefix=16,grid=21)


def assemble(u,d,token,replay=False):
    ix=UNITS.index(u)
    p=d/'cell-room-words.json'
    if not replay:
        data=measure(ix,d,ready())
        freeze(p,dict(review=token,unit=u,data=data,sha=digest(data)))
    r=read(p)
    data=r['data']
    require(r['review']==token and r['unit']==u and r['sha']==digest(data)
            and data['ix']==ix and data['keep'],'Replay')
    src=auth.engineering(audio.UNITS[ix])
    rows=read(src/'cell-acoustic-grid.json')['data']['rooms']
    want=[]
    total=0
    for j,row in enumerate(rows):
        if 'hold' in row:
            continue
        f=src/f'room-{j:02d}.npz'
        require(filehash(f)==row['sha'],'Clock identity')
        with np.load(f,allow_pickle=False) as z:
            idx,_=c.clock(z['barred'],z['warning'])
        if not len(idx):
            continue
        p=d/f'prefix-{j:02d}.npy'
        v=np.load(p,allow_pickle=False)
        require(v.shape==(len(idx),row['channels'],14) and np.isfinite(v).all(),'Projection')
        want.append(dict(j=j,shape=list(v.shape),source=row['sha'],sha=filehash(p)))
        total+=len(idx)*row['channels']
    require(want==data['rooms'] and total>0,'Lost prefixes')
    return dict(unit=u,sample=total,rows=[dict(assigned=total,checkpoint=r['sha'])],
                limit='Local timed view only. No words, identifiers or scores released.')
