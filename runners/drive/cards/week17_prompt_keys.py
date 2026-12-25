"""Check the task context shared by the two speakers, before any voice measurement.
DESIGN CHECK (2026-12-24)
Lessons read: LESSONS sections 2 to 5 and CONTROLS sections 1 and 6.
Gates, null/alternative/direction: under the null a recurring speaker on both
sides of a training split could increase apparent separation. Under the
alternative a lost zero in a task key could reduce usable coverage. Test
exact identifiers, conflicting contexts, repeat speakers and missing audio.
Verdict bands per arm, exhaustive: reject any drift. Keep unmatched contexts
unknown. Eligibility alone cannot establish an effect or open the lead.
"""
from collections import Counter, defaultdict
import csv
from pathlib import Path
import re
from .week15 import require
from . import week16_bind_speech as graph, week17_bind as bind

# Titles are unique scenario descriptions in this exact prompt file. No
# classification from IPC, rank words in a personal story, file labels or pitch.
PROMPTS='af692f173b346fb3c0985ecce64eb0f6602d7958d3fdd9139bc0a65971485318'
FILES='e8ecdfd690286502193489b638208b70d1834dc3e25e2145050618e14dd568dc'
TEXT='bafdae6f760894ca85cbe7fdbee90f65e1b1dcad5b2df9fd3dea930572bab95a'
AUDIO='4de08c351b7a2d7a9d9a0448816f6fc8ca0ce80633f820b0b1dcbe15ae36a813'
EVALUATION={'Promotion':3, 'Interview':2, 'Teaching eval':3, 'Thesis':4}
JOINT={'Brainstorming':4, 'Group work':3, 'Strategy':3,
       'Specifications':3, 'Tutoring':1, 'Recipe':2}
LABELS={**dict.fromkeys(EVALUATION,1),**dict.fromkeys(JOINT,0)}


def scenario(row):
    if row['interaction_type']!='ipc_conversation':
        return None
    shared=[]
    for side in 'ab':
        text=' '.join(row['participant_'+side+'_prompt_text'].split())
        match=re.fullmatch(r'Scenario: ([^:]+): (.+?) \([A-Za-z -]+\): .+',text)
        if not match:
            return None
        shared.append(match.groups())
    return shared[0] if shared[0]==shared[1] else None


def separate(row):
    # Read the complete common brief up to the first role cue on each side.
    if row['interaction_type']!='ipc_conversation':
        return None
    a,b=(re.sub(r'\s+', ' ',row['participant_'+s+'_prompt_text'].strip()) for s in ('a','b'))
    lead,sep,_=a.partition(' (')
    if not sep or not b.startswith(lead+' (') or not lead.startswith('Scenario: '):
        return None
    header,sep,description=lead[10:].partition(': ')
    if not sep or header not in LABELS:
        return None
    for s in (a,b):
        role,mark,body=s[len(lead)+2:].partition('): ')
        if not mark or not body or not role or not all(c.isascii() and (c.isalpha() or c in '- ') for c in role):
            return None
    return (header,description)


def crosswalk(rows):
    codes={}
    descriptions={}
    frequency=Counter()
    for r in rows:
        key=r['prompt_hash']
        require(key and key not in codes,'Ambiguous task')
        item=scenario(r)
        if item and item[0] not in LABELS:
            item=None
        require(item==separate(r),'Inconsistent scenario assignment')
        codes[key]=None
        if item:
            name,detail=item
            require(descriptions.setdefault(name,detail)==detail,'Reused heading')
            frequency[name]+=1
            codes[key]=LABELS[name]
    return codes,frequency


def join(key):
    parts=key.split('_')
    require(len(parts)==4 and len(parts[2])==9 and parts[2][0]=='I','Malformed task identifier')
    session,task,person=graph.parse(key)
    require(task==parts[2][1:] and person==(parts[0][1:],parts[-1][1:]),'Altered task or person')
    return key.rsplit('_',1)[0],task,person


def paired(keys,codes):
    by=defaultdict(list)
    for k in keys:
        session,task,person=join(k)
        require(task in codes,'Unknown prompt')
        if codes[task] is not None:
            by[session].append(k)
    require(all(len(v)==2 and len(set(v))==2 for v in by.values()),'Missing or duplicate side')
    return [tuple(sorted(v)) for k,v in sorted(by.items())]


def variation(rows):
    # rows: person, component, context. Count once per person and component.
    membership={}
    labels=defaultdict(set)
    both=[set(),set()]
    for p,c,tag in rows:
        require(tag in (0,1) and membership.setdefault(p,c)==c,'Crossed speaker')
        labels[p].add(tag)
        both[tag].add((p,c))
    first={(p,membership[p]) for p,s in labels.items() if len(s)==2}
    require(first==both[0]&both[1],'Context support disagreement')
    return len(first),len({c for _,c in first})


def source_paths():
    from runners.stage14.common import filehash
    slug='seamless-interaction-tables'
    src=[bind.one(slug,'assets/interactions.csv'),bind.one(slug,'assets/filelist.csv'),
         bind.folder('seamless-interaction-transcript-vad-annotations')/'MANIFEST.json',
         bind.folder('seamless-interaction-audio')/'MANIFEST_20261204_T35.json']
    require(list(map(filehash,src))==[PROMPTS,FILES,TEXT,AUDIO],'Source edition')
    return src


def links(keys):
    """Verify the whole partner graph including sessions outside the selected prompts."""
    import networkx as nx
    anchor=graph.components(keys)
    network=nx.Graph()
    edges={}
    for k in keys:
        vendor,sid,task,speaker=k.split('_')
        person=(vendor,speaker)
        session=(vendor,sid)
        network.add_edge(person,session)
        edges[k]=person
    index={node:i for i,group in enumerate(nx.connected_components(network)) for node in group}
    actual={k:index[p] for k,p in edges.items()}
    forward={}
    reverse={}
    for key,g in actual.items():
        require(forward.setdefault(g,anchor[key])==anchor[key] and
                reverse.setdefault(anchor[key],g)==g,'Speaker graph differs')
    require(len(actual)==len(keys),'Duplicate file')
    return actual


def structural(tick):
    from runners.stage14.common import read
    task,source,text,audio=source_paths()
    with task.open(encoding='utf-8-sig',newline='') as f:
        codes,totals=crosswalk(csv.DictReader(f))
    require(totals=={**JOINT,**EVALUATION} and len(codes)==1312,'Unreviewed prompts')
    with source.open(encoding='utf-8-sig',newline='') as f:
        roster=[(r['file_id'],r['label']) for r in csv.DictReader(f)]
    keys=[k for k,label in roster]
    require(len(keys)==129370 and len({join(k)[1] for k in keys})==1292,'Incomplete task join')
    groups=links(keys)
    selected=paired(keys,codes)
    eligible={k for pair in selected for k in pair}
    require(all(k not in eligible or label=='improvised' for k,label in roster),'Assignment changed')
    tick(len(keys))
    # Also count an intentionally broad ceiling allowing all improvised tasks,
    # even if nothing in the supplied prompt explicitly describes evaluation.
    broad=defaultdict(set)
    for k,label in roster:
        if label=='improvised':
            _,code,person=join(k)
            broad[person,groups[k]].add(code)
    seen=defaultdict(dict)
    for path,kinds in [(text,('transcript','vad')),(audio,('audio',))]:
        for item in read(path)['files']:
            name=Path(item['path'])
            k=name.stem
            tag=name.parent.name
            if tag not in kinds or k not in eligible:
                continue
            require(tag not in seen[k] and len(item.get('sha256') or '')==64,'Duplicate side')
            seen[k][tag]=item['bytes']>0
    joined=[]
    complete=[]
    for pair in selected:
        rows=[(join(k)[2],groups[k],codes[join(k)[1]]) for k in pair]
        require(rows[0][1:]==rows[1][1:] and rows[0][0]!=rows[1][0],'Switched partner')
        joined.extend(rows)
        if all(len(seen[k])==3 and all(seen[k].values()) for k in pair):
            complete.extend(rows)
    p,g=variation(joined)
    kept,linked=variation(complete)
    return dict(reviewed=len(keys),shared=len(joined),manifest=len(complete),
                repeat_people=p,repeat_components=g,usable_people=kept,usable_components=linked,
                expansive_components=len({c for (s,c),tasks in broad.items() if len(tasks)>1}))
