"""Recover source-defined meeting turns without assigning outcomes.
DESIGN CHECK (2026-12-24)
Lessons read: LESSONS sections 2 to 5 and CONTROLS sections 1 and 6.
Gates, null/alternative/direction: under the null a crossed pointer
increases false marker support. Under the alternative, integer parsing of
punctuated IDs can lower recovery. Test inclusive, single and absent links.
Verdict bands per arm, exhaustive: stop on reader drift, flag ambiguous
turns, keep unambiguous source acts for separate contextual review.
"""
from pathlib import PurePosixPath
import re
from xml.etree import ElementTree as ET
from .week15 import require


def marker(node):
    found = [v for k,v in node.attrib.items() if k.split('}')[-1] == 'id']
    return found[0] if len(found)==1 else None


def load_track(raw):
    root = ET.fromstring(raw)
    nodes = list(root)
    order = [marker(n) for n in nodes]
    index={k:i for i,k in enumerate(order) if k is not None}
    require(len(index)==len(order)-order.count(None), 'Duplicate word identifier')
    return nodes,index


def group(links, expected, index):
    ids=[]
    for link in links:
        base, sep, body=link.replace('\\','/').partition('#')
        if not sep or PurePosixPath(base).name != expected:
            return None
        span=re.fullmatch(r'id\(([^()]+)\)(?:\.\.id\(([^()]+)\))?',body)
        if not span:
            return None
        a,b=span.groups()
        if a not in index or (b or a) not in index:
            return None
        lo,hi=index[a],index[b or a]
        if hi<lo or (ids and lo!=ids[-1]+1):
            return None
        ids.extend(range(lo,hi+1))
    return tuple(ids) if ids else None


def roles(bundle):
    rows={}
    for meeting in ET.fromstring(bundle.read('corpusResources/meetings.xml')):
        for actor in meeting:
            room, mic = meeting.get('observation'), actor.get('nxt_agent')
            if room and mic and actor.get('global_name'):
                key=(room,mic)
                label=actor.get('role')
                require(rows.setdefault(key,label)==label, 'Conflicting assigned role')
    return rows


def classify(node,ami,role):
    if ami:
        parts=[n.get('href','').split('#')[-1] for n in node
               if n.tag.split('}')[-1]=='pointer' and n.get('role')=='da-aspect']
        if len(parts)!=1:
            return None
        label=parts[0]
        if role=='PM' and label=='id(ami_da_6)':
            return 'pm_suggestion'
        if label in ('id(ami_da_5)','id(ami_da_8)','id(ami_da_11)','id(ami_da_13)'):
            return 'elicitation'
        return 'other'
    label=node.get('type')
    if not label:
        return None
    return 'statement' if label=='s' else 'other'


def check_links(links,filename,markers):
    # Separate parse using a sorted table and lookup, including both endpoints.
    from bisect import bisect_left
    from itertools import chain
    if not links:
        return None
    def lookup(key):
        j = bisect_left(markers,(key,-1))
        if j<len(markers) and markers[j][0]==key:
            return markers[j][1]
    answer=[]
    for href in links:
        base, _, anchor=href.replace('\\','/').partition('#')
        if base.split('/')[-1]!=filename:
            return None
        endpoints = anchor.split('..')
        if not 1<=len(endpoints)<=2:
            return None
        out=[]
        for part in endpoints:
            if not part.startswith('id(') or not part.endswith(')') or any(c in part[3:-1] for c in '()'):
                return None
            out.append(lookup(part[3:-1]))
        if None in out or out[0]>out[-1]:
            return None
        answer.append(range(out[0],out[-1]+1))
    seq=tuple(chain.from_iterable(answer))
    return seq if all(b==a+1 for a,b in zip(seq,seq[1:])) else None


def clock(nodes):
    from math import isfinite
    at=None
    ok=False
    for n in nodes:
        if n.tag.split('}')[-1] != 'w':
            continue
        try:
            a,b=float(n.get('starttime','')),float(n.get('endtime',''))
        except (TypeError, ValueError):
            return False
        if not isfinite(a) or not isfinite(b) or b<=a or a<0 or (at is not None and a<at):
            return False
        at=a
        ok=True
    return ok



def labeled(bundle, ami, people, tick):
    from collections import Counter
    tail='.dialog-act.xml' if ami else '.dialogue-acts.xml'
    dictionary=roles(bundle) if ami else {}
    targets=sorted(f for f in bundle.namelist() if f.endswith(tail))
    inventory={PurePosixPath(k).name:k for k in bundle.namelist() if k.endswith('.words.xml')}
    require(len(inventory)==sum(k.endswith('.words.xml') for k in bundle.namelist()), 'Track collision')
    counts=Counter(files=len(targets), matched=0,linked=0,clocked=0,acts=0,
                   unknown=0,ambiguous=0,other=0,statement=0,pm_suggestion=0,elicitation=0)
    for i,path in enumerate(targets):
        basename=PurePosixPath(path).name[:-len(tail)]
        tag=basename+'.words.xml'
        parts=basename.split('.')
        key=tuple(parts[:2])
        role=dictionary.get(key)
        if tag not in inventory or len(parts)!=2 or not people.get(key):
            continue
        nodes,index=load_track(bundle.read(inventory[tag]))
        ref=sorted(index.items())
        counts['matched']+=1
        ownership=Counter()
        evidence=[]
        for act in ET.fromstring(bundle.read(path)):
            if act.tag.split('}')[-1] != ('dact' if ami else 'dialogueact'):
                continue
            counts['acts']+=1
            links=[child.get('href','') for child in act if child.tag.split('}')[-1]=='child']
            ids=group(links,tag,index)
            require(ids==check_links(links,tag,ref),'Different endpoints')
            if not ids or (not ami and act.get('participant')!=people[key]):
                continue
            counts['linked']+=1
            ownership.update(ids)
            evidence.append((ids,classify(act,ami,role)))
        for ids, label in evidence:
            if any(ownership[k]!=1 for k in ids):
                counts['ambiguous']+=1
                continue
            if clock(nodes[k] for k in ids):
                counts['clocked']+=1
                counts[label or 'unknown']+=1
        if (i+1)%12==0:
            tick(i+1)
    tick(len(targets))
    return dict(counts)
