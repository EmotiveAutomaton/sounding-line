"""CANDOR turn support for SOCIAL-3 and the independent DERIVE-candor comparison.
DESIGN CHECK (2026-12-25)
Lessons read: LESSONS sections 2 to 5 and CONTROLS sections 1 and 6.
Gates, null/alternative/direction: under the null, bridging gaps can inflate a
history effect. Under the alternative, loss of eligible follow-ups can lower
coverage. Measure support on unbroken native windows and matched calls.
Verdict bands per arm, exhaustive: fail on source drift, hold unavailable cues,
otherwise review clock support privately. No outcomes, score or release.
"""
from collections import Counter,defaultdict
from contextlib import ExitStack,contextmanager
from pathlib import Path
from hashlib import sha256
import json,os
import numpy as np
from runners.stage14.common import REPO,read,filehash,freeze,now,atomic
from .week15 import require,digest
from . import week17_call_clock as clock,week17_gate as gate,week17_joint_records as auth
from . import week17_word_clock as wc

c=clock.c
w=c.w
graph=c.graph
PARENTS=[w.HOLM,'DERIVE-bind','SOCIAL-bind','SOCIAL-3-cal','DERIVE-1-cal']
UNITS=['W17-SOCIAL-3-video-support']
DOC=w.DESIGN/'VIDEO_SUPPORT.md'
MEMORY,FORECAST=4,300


def receipt():
    src=read(graph.CUSTODY)['delivery']
    anchor=w.STATE/'inspections'/src['file']
    require(anchor.parent==w.STATE/'inspections' and filehash(anchor)==src['hash'],'Parent custody')
    return anchor


def inputs(u):
    require(u in UNITS,'Unknown video audit')
    return [Path(m.__file__) for m in (c,wc,graph,graph.host,wc.sealed,clock,auth,gate)]+[
           graph.CUSTODY,DOC,receipt(),REPO/'tools/week17_observed_slots.py',
           REPO/'tests/test_week17_video_support.py']+[
           d/f for d in (w.RAW/graph.UNIT,graph.host.terminal(graph.CLOCK),w.RAW/clock.UNITS[0]) for f in
           ('RESULT.json','CHECKS.json','RESERVATION.json','COMPLETE.json','COST.json')]


def ready():
    c.home()
    require(gate.audit('SOCIAL-3')['passed'],'Check compression controls')
    graph.host.terminal(graph.CLOCK)
    auth.engineering(graph.UNIT)
    auth.engineering(clock.UNITS[0])
    receipt()


def checked(root,ledger,path,signature):
    p=root/path
    require(p.resolve().is_relative_to((root/'private').resolve()),'Outside custody')
    data=ledger.reserve(p).read_bytes()
    require(sha256(data).hexdigest()==signature,'Edition mismatch')
    return data


@contextmanager
def source(ledger):
    import pyarrow as pa
    import pyarrow.parquet as pq
    c.home()
    root=Path(os.environ['SOUNDING_LINE_DATA_ROOT'])
    require(root.is_absolute(),'Need root')
    folder=Path('private/_handoffs/DC-20261223-W17-CANDOR-WORDS')
    delivery=json.loads(checked(root,ledger,folder/'READY.json',read(receipt())['private_receipt']))
    schema=json.loads(checked(root,ledger,folder/'SCHEMA.json',delivery['schema']['sha256']))
    require(delivery['access']=='class S private only' and schema['version']==1 and schema['marker_codes']['5']=='?','Source scope')
    with ExitStack() as stack:
        files={}
        for item in ('sides','turns','words'):
            link=delivery['files'][item]
            require(link['path']=='private/candor-w17-words/'+item+'.parquet','Wrong mapping')
            b=checked(root,ledger,link['path'],link['sha256'])
            require(len(b)==link['bytes'],'Payload length')
            f=stack.enter_context(pq.ParquetFile(pa.BufferReader(b)))
            info=schema['tables'][item]
            require(f.num_row_groups==69 and f.metadata.num_rows==info['rows'] and
                [(k.name,str(k.type)) for k in f.schema_arrow]==[(k['name'],k['type']) for k in info['fields']],
                'Bad schema')
            files[item]=f
        yield files


def read_group(files,i):
    return [files[k].read_row_group(i,use_threads=False).to_pydict() for k in ('sides','turns','words')]


def speakers(sides):
    return list(zip(*(sides[k] for k in graph.SCHEMA),strict=True))


def turns(sides,table,items):
    """Never sort observations by the subsequent response or close a transcript gap."""
    require(set(items['link'])<=set(range(6)) and all(0<=k<=6 for k in items['marker']),'Invalid cue')
    side={k:room for k,room,*_ in speakers(sides)}
    lex=defaultdict(list)
    for sid,t,k,link,word,marker in zip(*(items[key] for key in
            ('side_id','turn_id','kind','link','lex_id','marker')),strict=True):
        if k==0 and link==0 and word is not None:
            require(t is not None and sid in side,'Missing reference')
            lex[sid,t].append((word,marker))
    lines=defaultdict(list)
    for sid,t,r,a,b in zip(*(table[key] for key in
            ('side_id','turn_id','row_index','start_ms','stop_ms')),strict=True):
        lines[side[sid]].append((r,sid,a,b,lex.pop((sid,t),[])))
    require(not lex and set(lines)==set(side.values()),'Unlinked turn')
    for room,data in lines.items():
        data.sort(key=lambda z:z[0])
        require(all(t[0]==j and t[2]<=t[3] for j,t in enumerate(data)),'Source order')
        yield room,data


def eligible(t,i):
    if i<1 or i+4>=len(t):
        return False
    group=t[i-1:i+5]
    return (all(z[4] and z[2]<z[3] for z in group)
            and all(a[2]<b[2] for a,b in zip(group,group[1:]))
            and any(z[1]!=t[i][1] for z in t[i+1:i+5]))


def fixture(u):
    require(u in UNITS,'Scope')
    wc.fixture()
    graph.fixture(graph.UNIT)
    a=[(j,j%2,j*100,j*100+50,[(5,0)]) for j in range(6)]
    require(eligible(a,1) and not eligible(a,0) and not eligible(a,2),'Truncation')
    a[3][-1].clear()
    require(not eligible(a,1),'Gap was bridged')
    return dict(exact=True,gap=False,release=False)


def audit(d):
    root=Path(os.environ['SOUNDING_LINE_DATA_ROOT'])
    meter=wc.sealed.ReadBudget(root,maximum=wc.sealed.MAX_READ_BYTES//2)
    allrows=[]
    supported=set()
    totals=Counter()
    with source(meter) as files:
        for i in range(69):
            atomic(d/'WORK.json',dict(at=now(),group=i,total=69))
            sides,t,s=read_group(files,i)
            allrows.extend(speakers(sides))
            for call,stream in turns(sides,t,s):
                for k,z in enumerate(stream):
                    totals['turns']+=1
                    if z[4]:
                        totals['linked']+=1
                    if eligible(stream,k):
                        totals['windows']+=1
                        supported.add(call)
    groups,folds,_=graph.link(allrows)
    require(len(groups)==1656 and len(allrows)==3312,'Call roster')
    # Timing alignment of the same two speakers, with no acoustic payload or survey answers.
    import pyarrow as pa
    import pyarrow.parquet as pq
    data=checked(root,meter,'private/candor-w16-acoustics/prosody_seconds.parquet',clock.AUDIO)
    with pq.ParquetFile(pa.BufferReader(data)) as f:
        keys=clock.decode(f)
    require(set(keys)=={(k,p) for _,k,p,_,_ in allrows},'Prosody/turn mismatch')
    return dict(release=False,charged=meter.charged,counts=dict(totals),
        eligible=len({groups[k] for k in supported})>=11 and set(folds[k] for k in supported)==set(range(5)))


def assemble(u,d,token,replay=False):
    require(u in UNITS,'Scope')
    path=d/'cell-turn-support.json'
    if not replay:
        try:
            data=audit(d)
            require(audit(d)==data,'Two-pass difference')
        except Exception:
            raise ValueError('Private video audit held. Check link layout and home file versions.') from None
        freeze(path,dict(review=token,data=data,sha=digest(data)))
    cell=read(path)
    data=cell['data']
    require(cell['review']==token and cell['sha']==digest(data) and not data['release']
            and 0<2*data['charged']<=wc.sealed.MAX_READ_BYTES,'Private checkpoint drift')
    return dict(unit=u,sample=1,rows=[dict(charged=2*data['charged'],passes=2,release=False)],
        limit='Private turn availability, no survey responses or estimates.')
