"""Separate graph traversal and panel recount for speech eligibility.
DESIGN CHECK (2026-12-22)
Lessons read: LESSONS sections 3 to 5 and CONTROLS section 1.
Gates, null/alternative/direction: under the null and under the alternative
require complete records and intact clusters. Failure in either direction
can create a false positive by leakage or a false negative by mispairing.
Verdict bands per arm, exhaustive: withhold unsupported or ambiguous fields,
quarantine failed checks, otherwise retain audited structure only.
"""
import csv
from collections import defaultdict
from pathlib import Path
from . import week16 as reg, week16_audit as audit
from .week16_inventory import manifest, safe
from runners.stage14.common import read
from .week15 import require


def paths():
    return [audit.source('seamless-interaction-tables','assets/'+name+'.csv')
            for name in ['filelist','interactions']]+[manifest('seamless-interaction-'+name)[0]
            for name in ('transcript-vad-annotations','audio')]


def inputs(u):
    return audit.registered('SPEECH-bind',paths())


def parse(key):
    v,s,i,p=key.split('_')
    require(v.startswith('V') and s.startswith('S') and i.startswith('I') and p.startswith('P'),'ID format')
    return (v,s),(v,p),i[1:]


def graph(keys):
    graph=defaultdict(set)
    for k in keys:
        session,who,_=parse(k)
        graph[session].add(who)
        graph[who].add(session)
    components={}
    for seed in graph:
        if seed in components:
            continue
        todo=[seed]
        while todo:
            node=todo.pop()
            if node not in components:
                components[node]=seed
                todo.extend(graph[node]-components.keys())
    return components


def fixture(u):
    network=graph(['V1_S2_I0_P2','V1_S1_I0_P2','V1_S1_I0_P3','V2_S1_I0_P2'])
    require(len(set(network.values()))==2,'Network component leakage')
    return dict(components=2)


def study():
    root=reg.completed('SPEECH-cal')
    counts=defaultdict(int)
    for i in range(200):
        x=read(root/f'cell-{i:04d}.json')['result']
        for key,r in x.items():
            counts[key]+=int(r['call'])
    ordered=[counts[k] for k in ['plant .10','plant .25','plant .45']]
    require(len(counts)==7 and (ordered!=sorted(ordered) or ordered[-1]<160 or
            any(v>10 for k,v in counts.items() if not k.startswith('plant '))),'Changed signal recovery')
    f,p,annot,audio=paths()
    with f.open(encoding='utf-8-sig',newline='') as h:
        ids=[r['file_id'] for r in csv.DictReader(h)]
    require(len(ids)==len(set(ids)),'Side duplication')
    network=graph(ids)
    covered=defaultdict(set)
    with p.open(encoding='utf-8-sig',newline='') as h:
        for r in csv.DictReader(h):
            for k in ('ipc_a','ipc_b'):
                if r[k].strip() not in ('','NA','NaN','nan','N/A'):
                    covered[k].add(r['prompt_hash'].zfill(8))
    fields=defaultdict(set)
    for path in [annot,audio]:
        for entry in read(path)['files']:
            require(safe(entry['path']),'Invalid member')
            member=Path(entry['path'])
            fields[member.parts[-2]].add(member.stem)
    summary={}
    for label in ['1P-IS','3P-IS']:
        people=set()
        sessions=set()
        hits=defaultdict(int)
        for x in ids:
            if all(x in fields[k] for k in [label,'transcript','vad','audio']):
                room,person,prompt=parse(x)
                sessions.add(network[room])
                people.add(person)
                hits[label]+=1
                for col in ('ipc_a','ipc_b'):
                    hits[label+'.'+col]+=int(prompt in covered[col])
        summary.update(hits)
        summary[label+'.groups']=len(sessions)
        summary[label+'.speakers']=len(people)
    return audit.record(summary['1P-IS'],summary,
        'The independent screen can establish coverage without qualifying the detector.',screen_held=True)


def assemble(u,d,token,replay=False):
    return audit.persist(d,token,replay,study)
