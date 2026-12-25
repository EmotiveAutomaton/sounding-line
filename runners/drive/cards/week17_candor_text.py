"""Verify original ordered AWS item content and Audiophile linkage on W.

DESIGN CHECK (2026-12-25)
Lessons read: LESSONS sections 2 to 5 and CONTROLS sections 1 and 6.
Gates, null/alternative/direction: under the null, leaking the partner's text
biases prediction gains in the positive direction. Under the alternative, sorting by ASR time
can damage lexical order. Reject side, array, kind or chronology mismatches.
Verdict bands per arm, exhaustive: fail closed on source drift. Withhold
unmeasured sides, preserving the original support rules. No endpoint reads.
"""
from pathlib import Path
from io import BytesIO
from zipfile import ZipFile
from collections import defaultdict
import json,os,re
from runners.stage14.common import REPO,read,filehash,freeze,atomic,now
from .week15 import digest,require
from . import week17_derive_table as voice,week17_voice_readout as raw

v=voice.v
w=v.w
PARENTS=voice.PARENTS
UNITS=['W17-DERIVE-candor-ordered-source']
MEMORY,FORECAST=5,360
DOC=w.DESIGN/'CANDOR_TEXT.md'
FOLDER=Path('private/_handoffs/DC-20261225-W17-CANDOR-TEXT')
NOTE='dfdc48051012738d4d883355a261a7036a029e39c97a704e8fd0297cfa9b3263'
SOURCE='b9a15da14826cbb45cf462819e978b1f653718965604154cd25bf2ab0cfd79a6'
ARC='10a66e11820eb5cb301695baf5e72643da3216296ba1eff2b19cbcd91ff62416'


def inputs(u):
    require(u in UNITS,'Unknown source')
    d=v.auth.engineering(voice.UNITS[0])
    return voice.sources()+[Path(voice.__file__),Path(raw.__file__),Path(raw.view.__file__),
        REPO/'tools/week17_comparison_slots.py',REPO/'tests/test_week17_candor_text.py',
        DOC,d/'cell-voice-support.json',d/'COMPLETE.json',d/'CHECKS.json',*raw.view.model_files()]


def ready():
    voice.ready()
    d=v.auth.engineering(voice.UNITS[0])
    data=read(d/'cell-voice-support.json')['data']
    require(all(data[z] for z in ('support','people','folds','connected','aligned')),
            'Voice support failed')


def channel_content(channel,number,rows):
    require(channel['channel_label']=='ch_'+str(number),'Channel disagrees with position')
    items=channel['items']
    require(len(items)==len(rows),'Different channel length')
    bodies=[]
    for j,(item,row) in enumerate(zip(items,rows,strict=True)):
        idx,kind,t,link=row
        require(idx==j and kind in (0,1) and item['type']==('pronunciation','punctuation')[kind],
                'Item type or order')
        value=item['alternatives'][0]['content']
        require(isinstance(value,str) and value.strip(),'Empty content')
        bodies.append(value)
    return ' '.join(bodies)


def align(table,words):
    span=defaultdict(list)
    for s,t,a,b in zip(*(table[k] for k in ('side_id','turn_id','start_ms','stop_ms')),strict=True):
        require(a<=b,'Turn clock')
        span[s].append((a,b,t))
    groups=defaultdict(list)
    for s,i,k,a,b,t,l in zip(*(words[z] for z in ('side_id','item_index','kind','start_ms',
                                  'stop_ms','turn_id','link')),strict=True):
        groups[s].append((i,k,a,b,t,l))
    lookup={}
    for side,values in groups.items():
        values.sort(key=lambda row:row[0])
        timings=[(k,a,b) for _,k,a,b,_,_ in values]
        require(list(v.wc.links(span[side],timings))==[(l,t) for _,_,_,_,t,l in values],
                'Turn link disagrees')
        lookup[side]=[(i,k,t,l) for i,k,_,_,t,l in values]
    return lookup,span


def pathmap(z):
    suffix='/transcription/transcribe_output.json'
    paths={}
    for p in z.infolist():
        if not p.filename.endswith(suffix):continue
        k=p.filename[:-len(suffix)].split('/')[-1]
        require(k and k not in paths and 0<p.file_size<64*1024**2,'Duplicate, large or empty member')
        paths[k]=p
    require(len(paths)==1656,'Incomplete matched edition')
    return paths


def read_sides(ledger,d,stage):
    v.c.home()
    root=Path(os.environ['SOUNDING_LINE_DATA_ROOT'])
    v.checked(root,ledger,FOLDER/'RETURN.md',NOTE)
    source=json.loads(v.checked(root,ledger,FOLDER/'SOURCE.json',SOURCE))
    arc=source['archive']
    require(arc==dict(bytes=133892073,path='private/candor-cad2-aws2020/cad2-aws2020.zip',
                    sha256=ARC),'Unmatched archive')
    content=v.checked(root,ledger,arc['path'],ARC)
    require(len(content)==arc['bytes'],'Size mismatch')
    with ZipFile(BytesIO(content)) as z,v.source(ledger) as files:
        paths=pathmap(z)
        used=set()
        for i in range(69):
            atomic(d/'WORK.json',dict(at=now(),group=i,total=69,stage=stage))
            sides,t,words=v.read_group(files,i)
            lookup,span=align(t,words)
            bycall=defaultdict(list)
            for s,k,a,c,p in zip(*(sides[q] for q in ('side_id','conversation_id','user_id',
                                    'channel','channel_position')),strict=True):
                bycall[k].append((s,a,c,p))
            require(len(bycall)==24 and not used.intersection(bycall),'Repeated call')
            for k,persons in bycall.items():
                require(len(persons)==2 and {x[2] for x in persons}=={0,1}
                        and {x[3] for x in persons}=={0,1},'Side crosswalk')
                channels=json.loads(z.read(paths[k]))['results']['channel_labels']['channels']
                require(len(channels)==2,'Call width')
                stops=[b for s,_,_,_ in persons for _,b,_ in span[s]]
                duration=max(stops)/1000 if stops else 0.
                for s,a,c,p in persons:
                    row=lookup.pop(s,[])
                    text=channel_content(channels[p],c,row)
                    yield (k,a),text,duration,bool(duration>0 and re.search('[a-z]+',text.casefold()))
                used.add(k)
            require(not lookup,'Unmatched ASR side')
        require(set(paths)==used,'Unmatched member')


def fixture(u):
    require(u in UNITS,'Reader')
    values=['Second',',','first']
    chan=dict(channel_label='ch_1',items=[dict(type=t,alternatives=[dict(content=x)])
          for x,t in zip(values,('pronunciation','punctuation','pronunciation'))])
    line=channel_content(chan,1,[(0,0,1,0),(1,1,1,4),(2,0,None,2)])
    require(line=='Second , first','Source order changed')
    return dict(chronology=True,channels=2,release=False)


def audit(d,f):
    root=Path(os.environ['SOUNDING_LINE_DATA_ROOT'])
    ledger=v.wc.sealed.ReadBudget(root,maximum=v.wc.sealed.MAX_READ_BYTES//2)
    seen=set()
    supported=0
    for pair,text,duration,good in read_sides(ledger,d,f):
        require(pair not in seen,'Duplicate side')
        seen.add(pair)
        supported+=int(good)
    require(len(seen)==3312,'Call inventory')
    return dict(charged=ledger.charged,accepted=supported>=250,release=False)


def assemble(u,d,token,replay=False):
    v.c.home()
    p=d/'cell-text.json'
    if not replay:
        try:
            a=audit(d,'Ordered items')
            require(a==audit(d,'Independent read'),'Mismatch')
        except Exception as e:
            raise RuntimeError('Source check failed at reader line '+str(
               __import__('traceback').extract_tb(e.__traceback__)[-1].lineno)+' '+type(e).__name__) from None
        freeze(p,dict(unit=u,review=token,data=a,sha=digest(a)))
    rec=read(p)
    result=rec['data']
    require(rec['unit']==u and rec['review']==token and rec['sha']==digest(result)
            and not result['release'] and 0<2*result['charged']<=v.wc.sealed.MAX_READ_BYTES,'Replay')
    return dict(unit=u,sample=1,rows=[dict(release=False,passes=2,charged=2*result['charged'])],
                limit='Home-only ordered source support. No transcripts, identifiers or endpoint results.')
