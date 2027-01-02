"""Second module for the three W18-CHECK18 descriptive replays.
DESIGN CHECK (2026-12-28)
Lessons read: LESSONS sections 2 to 5 and CONTROLS section 6.
Gates, null/alternative/direction: under the null, selected replies, shared
speakers and common budgets can produce false precision. Under the alternative,
reversing the roles or using a post-offer predictor can mask a true effect.
Check both directions with ordered fixtures and intact cluster resampling.
Verdict bands per arm, exhaustive: hold on broken support, missing evidence,
excess null calls, weak or decreasing recovery or replay disagreement.
A pass qualifies the named description alone. No protected vote changes.
"""
from collections import defaultdict
from zipfile import ZipFile
import json
import xml.etree.ElementTree as ET

from . import week18_companion_check as check


def reply(path,labels):
    matched,_ = check.reply(path)
    needed = defaultdict(set)
    for (thread,sender,receiver,year),(last,opening) in matched.items():
        group = thread.partition('-')[0]
        needed[group].update([last,opening])
    # A reverse message may itself be the last message of its own year.
    # Index the raw turns once, then join in reverse chronological order.
    messages = {}
    with ZipFile(path) as z:
        for line in z.read('diplomacy-corpus/utterances.jsonl').splitlines()[::-1]:
            item = json.loads(line)
            game = item['root'].split('-')[0]
            num = item['meta']['absolute_message_index']
            if num in needed[game]:
                messages[game,num] = item
    for key in sorted(matched):
        thread,a,b,year = key
        game = thread.partition('-')[0]
        u,v = (messages[game,i] for i in matched[key])
        if not (v['speaker']==b and v['meta']['receiver']==a and u['speaker']==a
                and u['meta']['receiver']==b and u['root']==v['root']==thread
                and int(v['meta']['year'])==int(u['meta']['year'])+1==year+1):
            raise ValueError('Reverse reply')
        yield key,game,(float(u['meta']['game_score']),labels[u['meta']['speaker_intention']],
                        float(v['meta']['game_score_delta']))


def negotiation(path,labels):
    limits = check.negotiations(path)[0]
    for d in json.loads(path.read_bytes()):
        k = d['dialogue_id']
        if k not in limits:
            continue
        seats = d['participant_info']
        for focal in sorted(seats):
            peer, = set(seats)-{focal}
            valid = [t['text'] for t in d['chat_logs'][:limits[k]]
                     if t['text'].strip() and t['id']==peer]
            cue = sum(map(check.specific,valid))/len(valid)
            role = labels[seats[peer]['personality']['svo']]
            yield (k,peer),k,(cue,role,float(seats[focal]['outcomes']['points_scored']))


def share(data,ontology):
    root = ET.fromstring(data)
    counts = []
    for node in root:
        targets = [child.attrib['href'] for child in node if child.tag.endswith('pointer')
                   and child.get('role')=='da-aspect']
        if not targets:
            continue
        link, = targets
        vocabulary,term = link.split('#')
        if vocabulary!='da-types.xml' or not (term.startswith('id(') and term.endswith(')')):
            raise ValueError('Ontology')
        counts.append(ontology[term[3:-1]]=='elicit')
    return sum(counts)/len(counts)


def roles(path):
    selected,components,_ = check.roles(path)
    with ZipFile(path) as f:
        categories = ET.fromstring(f.read('ontologies/da-types.xml'))
        ontology = {t.attrib['{http://nite.sourceforge.net/}id']:category.get('name')
                    for category in categories for t in category}
        for meeting,seats in sorted(selected.items()):
            weighted = []
            for role,(_,agent) in seats.items():
                xml = f.read('dialogueActs/'+meeting+'.'+agent+'.dialog-act.xml')
                weighted.append(share(xml,ontology)*(1 if role=='PM' else -1/3))
            yield meeting,components[meeting],sum(weighted)


def run(name,path,labels):
    if name=='REPLY':
        return reply(path,labels)
    if name=='SPECIFICITY':
        return negotiation(path,labels)
    if name=='ROLES':
        return roles(path)
    raise ValueError('Unknown scope')
