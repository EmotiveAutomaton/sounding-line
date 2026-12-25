"""Open-source context and independent-unit checks inside W17-SOCIAL-1.
DESIGN CHECK (2026-12-24)
Lessons read: LESSONS sections 2 to 5 and CONTROLS sections 1 and 6.
Gates, null/alternative/direction: under the null, treating repeated votes or
partners as independent can create a positive contrast. Under the alternative,
missing acts and mistaken task identity can lower recoverable support. Compare
two membership calculations and require exact identity and clock joins.
Verdict bands per arm, exhaustive: stop on changed inputs or disagreement.
Record structural limits locally. No comparison, effect, release or new lead.
"""
from collections import Counter,defaultdict
import json
from pathlib import Path
import re
import unicodedata
from xml.etree import ElementTree as ET
from zipfile import ZipFile

from runners.stage14.common import REPO,atomic,filehash,freeze,read,now
from .week15 import digest,require
from . import week17 as w,week17_dialogue as dialogue,week17_pointers as ptr
from . import week17_prompt_keys as prompts,week17_pitch_source as pitch

SOURCES=['Seamless','AMI','ICSI-core','iq2','switchboard']
UNITS=['W17-SOCIAL-1-support-'+k for k in SOURCES]
PARENTS=['SOCIAL-bind','SOCIAL-1-cal']
PRIOR=w.STATE/'inspections/turn-verification-1798140484185184000.json'
TURN=w.STATE/'blocks/1798140036339645100/BLOCK_DONE.json'


def original():
    dialogue.original()
    pitch.archive()
    require(filehash(PRIOR)=='4183210daf1a12c4f7b52d554e04a8442c24d3628a4111777e072107849db4af'
            and read(PRIOR)['block']==filehash(TURN) and read(PRIOR)['totals']['rooms']==54,
            'Turn evidence changed')


def inputs(u):
    name=SOURCES[UNITS.index(u)]
    from . import week17_gate as gate
    common=[PRIOR,TURN,Path(dialogue.__file__),Path(ptr.__file__),Path(prompts.__file__),
            Path(prompts.graph.__file__),Path(prompts.bind.__file__),Path(pitch.__file__),
            Path(pitch.activity.__file__),Path(pitch.activity.ch.__file__),Path(gate.__file__),
            *gate.protocol(),*pitch.archive(),w.DESIGN/'SOCIAL_1.md',w.DESIGN/'SOCIAL_CONTEXT_SUPPORT.md',
            REPO/'tools/week17_context_support.py',REPO/'tests/test_week17_context_support.py']
    if name=='Seamless':
        return [*common,*prompts.source_paths()]
    prior=dialogue.UNITS[dialogue.SOURCES.index(name)]
    d=w.RAW/prior
    r=read(d/'RESERVATION.json')['review']
    evidence=read(d/'COMPLETE.json')
    signed=w.STATE/'reviews'/r['review']
    require(filehash(signed)==evidence['review']==r['hash'] and evidence['verified']
            and read(d/'CHECKS.json')['files']=={'cell-dialogue.json':filehash(d/'cell-dialogue.json')}
            and dialogue.assemble(prior,d,r['hash'],True)==read(d/'RESULT.json'),'Prior source check')
    if name=='ICSI-core':
        ch=pitch.activity.ch
        common.extend([ch.MANIFEST,ch.PRIOR,ch.transcript_archive(),Path(pitch.activity.cc.__file__),
                       Path(pitch.activity.cc.native.__file__)])
    return [*common,*dialogue.inputs(prior),signed,
            *(d/k for k in ('RESERVATION.json','RESULT.json','CHECKS.json','COMPLETE.json','cell-dialogue.json'))]


def marker(words):
    # Deliberately generous ceiling. Require a subsequent word, but allow
    # an unknown concept, duration, overlap or transcription method.
    tokens=[unicodedata.normalize('NFKC',word or '').casefold().strip(" .?!,:;") for word in words]
    result=set()
    after=False
    for word in reversed(tokens):
        if word in ('uh','um'):
            if after:
                result.add(word)
        elif any(c.isalpha() for c in word):
            after=True
    return result


def crossing(rows,tag,opposite):
    labels=defaultdict(set)
    sessions=defaultdict(set)
    for room,person,attrs in rows:
        labels[person].update(attrs)
        sessions[person].add(room)
    left={p for p,x in labels.items() if {tag,opposite}<=x}
    right={p for _,p,x in rows if tag in x}&{p for _,p,x in rows if opposite in x}
    require(left==right,'Crossover count changed')
    return len(left),len({room for p in left for room in sessions[p]})


def fixture(u):
    require(u in UNITS,'Unknown adapter')
    code='00001111'
    pair=['V01_S01_I'+code+'_P001','V01_S01_I'+code+'_P002']
    require(prompts.paired(pair,{code:0})==[tuple(pair)],'Lost zero')
    require(prompts.variation([('a',1,0),('a',1,1),('b',1,1)])==(1,1),'Component')
    require(marker(['hello','um','uh','next'])=={'uh','um'} and not marker(['uh','...']),'Marker')
    require(crossing([('a','x',{'um'}),('b','x',{'uh'}),('b','y',{'uh'})],'um','uh')==(1,2),
            'Marker pairing')
    return dict(roles=True,cohorts=True,release=False)


def meetings(name,tick):
    ami=name=='AMI'
    permitted=None if ami else set(pitch.activity.layout()[0])
    tail='.dialog-act.xml' if ami else '.dialogue-acts.xml'
    rows=[]
    with ZipFile(dialogue.sources.source_files()[name]) as z:
        actors=dialogue.sources.speakers(z,ami)
        roles=ptr.roles(z) if ami else {}
        layers=sorted(k for k in z.namelist() if k.endswith(tail))
        words={Path(k).name:k for k in z.namelist() if k.endswith('.words.xml')}
        require(len(layers)==(556 if ami else 465),'Source layer count')
        for i,path in enumerate(layers):
            if i%25==0:
                tick(i)
            base=Path(path).name[:-len(tail)]
            tag=base+'.words.xml'
            key=tuple(base.split('.'))
            who=actors.get(key)
            if not who or tag not in words or (permitted is not None and key[0] not in permitted):
                continue
            nodes,idx=ptr.load_track(z.read(words[tag]))
            other=sorted(idx.items())
            freq=Counter()
            acts=[]
            for a in ET.fromstring(z.read(path)):
                if a.tag.split('}')[-1]!=('dact' if ami else 'dialogueact'):
                    continue
                refs=[item.get('href','') for item in a if item.tag.split('}')[-1]=='child']
                span=ptr.group(refs,tag,idx)
                require(span==ptr.check_links(refs,tag,other),'Word references disagree')
                if span:
                    freq.update(span)
                    if ami or a.get('participant')==who:
                        acts.append((ptr.classify(a,ami,roles.get(key)),span))
            for label,span in acts:
                if not all(freq[k]==1 for k in span) or not ptr.clock(nodes[k] for k in span):
                    continue
                flags=marker([nodes[k].text for k in span if nodes[k].tag.split('}')[-1]=='w'])
                if label:
                    flags.add(label)
                rows.append((key[0],who,flags))
    tick(len(layers))
    require(rows and (ami or {x[0] for x in rows}<=permitted),'Meeting coverage')
    result=dict(reviewed=len(layers),acts=len(rows),sessions=len({x[0] for x in rows}),
                people=len({x[1] for x in rows}))
    for tag in ('um','uh'):
        result[tag]=len({who for _,who,f in rows if tag in f})
    result['both'],result['both_rooms']=crossing(rows,'um','uh')
    if ami:
        result['role_candidates'],result['role_rooms']=crossing(rows,'pm_suggestion','elicitation')
    return result


def lexical(name,tick):
    debate=name=='iq2'
    ref=dialogue.reference()[1]['layouts'][name]
    rows=[]
    edges=set()
    segments=Counter()
    rounds=defaultdict(set)
    with ZipFile(dialogue.sources.source_files()[name]) as z:
        with z.open(dialogue.sources.canonical(z,name)) as src:
            for i,line in enumerate(src,1):
                if i%2000==0:
                    tick(i)
                row=json.loads(line)
                edge=dialogue.readers.op.eligible(row,name)
                if not edge:
                    continue
                room,who=edge
                edges.add(edge)
                if debate:
                    seg=row['meta']['segment']
                    require(type(seg) is int and seg in (0,1,2),'Unknown IQ2 segment')
                    segments[seg]+=1
                    rounds[seg,who].add(room)
                    if seg!=0:
                        continue
                text=unicodedata.normalize('NFKC',row.get('text') or '')
                flags=marker(re.findall(r'[^\W_]+',text))
                rows.append((room,who,flags))
    tick(i)
    membership,summary=dialogue.sources.voice_graph(edges)
    require(i==ref['records'] and rows and all(summary[k]==ref[k] for k in
             ('people','rooms','link_digest','connected')),'Lexical graph changed')
    result=dict(reviewed=i,people=len({x[1] for x in rows}),sessions=len({x[0] for x in rows}))
    result['both'],result['both_rooms']=crossing(rows,'um','uh')
    for tag in ('um','uh'):
        holders={(r,p) for r,p,attrs in rows if tag in attrs}
        result[tag]=len({p for r,p in holders})
        result[tag+'_components']=len({membership[r] for r,p in holders})
    if debate:
        require(set(segments)=={0,1,2},'Debate rounds changed')
        # At most one independent vote swing per debate. Never form a
        # response row by replicating that swing across a speaker's turns.
        repeated={who for (seg,who),rooms in rounds.items() if seg==0 and len(rooms)>1}
        again=Counter(p for r,p in {(r,p) for r,p,_ in rows})
        require(repeated=={p for p in again if again[p]>1},'Debate recurrence')
        result['repeat']=len(repeated)
        for tag in ('um','uh'):
            result[tag+'_repeat']=len({p for r,p,attrs in rows if p in repeated and tag in attrs})
    return result


def assemble(u,d,token,replay=False):
    source=SOURCES[UNITS.index(u)]
    p=d/'cell-support.json'
    def tick(n):
        atomic(d/'WORK.json',dict(at=now(),reviewed=n))
    if not replay:
        original()
        if source=='Seamless':
            counts=prompts.structural(tick)
        elif source in ('AMI','ICSI-core'):
            counts=meetings(source,tick)
        else:
            counts=lexical(source,tick)
        data=dict(source=source,counts=counts)
        freeze(p,dict(unit=u,token=token,data=data,seal=digest(data),public=False))
    blob=read(p)
    data=blob['data']
    c=data['counts']
    require(blob['unit']==u and blob['token']==token and blob['public'] is False and
            digest(data)==blob['seal'] and set(data)=={'source','counts'} and data['source']==source
            and all(type(v) is int and v>=0 for v in c.values())
            and c['reviewed']==[129370,556,465,26562,122646][SOURCES.index(source)]
            and read(d/'WORK.json')['reviewed']==c['reviewed'],'Bad source coverage')
    if source=='Seamless':
        require(c['usable_components']<=c['repeat_components']<=c['expansive_components']
                and c['usable_people']<=c['repeat_people']<=c['shared']<=c['reviewed']
                and c['manifest']<=c['shared'],'Invalid context support')
    else:
        require(c['both']<=min(c['um'],c['uh'])<=max(c['um'],c['uh'])<=c['people']
                and c['both_rooms']<=c['sessions'],'Invalid recurrence')
    return dict(unit=u,sample=c['reviewed'],rows=[dict(checked=True,release=False)],
                limit='Structural ceilings only. No outcomes, context slope, release or new lead.')
