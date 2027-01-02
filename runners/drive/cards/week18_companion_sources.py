"""Three separate Week 18 structural readers on W.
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
from collections import Counter, defaultdict
from pathlib import Path
import json
import re
import xml.etree.ElementTree as xml
import zipfile

from . import week18_queue as w, week18_ami_annotations as ami
from . import week18_companion_check as other

need = w.require
BASE = '_handoffs/repo-requests/DC-20261226-R48/'
PARENT = w.STORE / 'MODEL-2-opportunities'
SOURCES = {'REPLY':'diplomacy','SPECIFICITY':'casino','ROLES':'repository-ami-icsi'}
BOUNDARY = {'Submit-Deal','Reject-Deal','Accept-Deal','Walk-Away'}
ISSUE = re.compile(r'\b(?:water|food|firewood)\b')
LIMIT = re.compile(r"\b(?:need(?:s|ed)?|must have|short of|require[sd]?|out of|running low on)\b")
NEGATE = re.compile(r"\b(?:not|never|no|don['’]?t|doesn['’]?t|won['’]?t|didn['’]?t)\b")
REASON = re.compile(r'\b(?:because|since|so that)\b')
DETAIL = re.compile(r'\b(?:\d+|one|two|three|four|baby|babies|children|child|kids?|family|'
                    r'sick|medicine|health|allerg\w+|cook\w*|shelter|heat\w*|freezing|cold)\b')


def receipts(study):
    root = w.b.root()
    is_ami = study == 'ROLES'
    directory = BASE + ('W18-AMI-TIMING/' if is_ami else 'W18-MODEL-2/')
    pins = {
        w.b.REQUEST:'04d5e4763201be58692d6b2a8f9b2cb7e1123683a50758eb8e2af6ad2dee72b6',
        directory+'READY.json':('5b521954e4fdc176f2c71f8c2594da5e2b7427a8e70da054ebfa748e81f8a10a'
                                 if is_ami else 'bc9e39058298621c029a406d1d3780e3e4d0796a1485dbb0643dad25ae27da32'),
        directory+'RETURN.md':('3712fd99e38f3f6859fbc5fef87b83ac50693296da34708ad56d540a06bc8d42'
                                if is_ami else 'dfcd4097d2b91dd62d42df3b37a925d255ef8873b56b1e39e59c9a1c69ff311e')}
    if is_ami:
        pins[ami.HANDOFF] = ami.EVIDENCE
    for path,digest in pins.items():
        need(w.filehash(w.b.under(root,path)) == digest,'Archive receipt drift')
    if is_ami:
        source = w.b.load(w.b.under(root,ami.HANDOFF))['AMI']['source']
        need(source['repository_path']==ami.ARCHIVE,'Manual archive')
    else:
        need(w.filehash(PARENT/'REVIEW.json')=='a7ebce2d71abbecf0bea15b459b6b6175c89b9e92995ecf8a8432a69d7f5b7be'
             and w.filehash(PARENT/'RECONCILED.json')=='e979db3a576ed3b6d9ab91e6734644e0e696d3fdb1b9f543e5b43f000dfb00b8'
             and w.filehash(PARENT/'EXIT.json')=='eaf31e0f76753ceeafa3d6ec46ad04333de47bab0b0c9a7c994129bdd3f401f8'
             and w.filehash(PARENT/'attempt01/STRUCTURE.json')==w.read(PARENT/'EXIT.json')['structure'],
             'Historical opportunity receipt')
        source = w.read(PARENT/'REVIEW.json')['sources'][SOURCES[study]]
    return dict(receipts=pins,source=source)


def checked(study):
    pin = receipts(study)['source']
    if study == 'ROLES':
        return w.b.checked(ami.REPO,ami.ARCHIVE,pin)
    return w.b.checked(w.b.root(),pin['path'],pin)


def specific(text):
    for clause in re.split(r'[.!?;\n]',text.lower()):
        parts = REASON.split(clause,1)
        if (len(parts)==2 and not NEGATE.search(clause) and ISSUE.search(parts[0])
                and LIMIT.search(parts[0]) and DETAIL.search(parts[1])):
            return True
    return False


def prefixes(rows):
    seen, selected = set(), {}
    skips = Counter()
    for row in rows:
        ident = row['dialogue_id']
        need(ident and ident not in seen,'Repeated conversation')
        seen.add(ident)
        seats = set(row['participant_info'])
        need(seats=={'mturk_agent_1','mturk_agent_2'},'Negotiation seats')
        active = set()
        for i,t in enumerate(row['chat_logs']):
            need(t['id'] in seats and isinstance(t['text'],str),'Malformed turn')
            body = t['text'].strip()
            if body in BOUNDARY:
                if active == seats:
                    selected[ident] = i
                else:
                    skips['limited'] += 1
                break
            if body:
                active.add(t['id'])
        else:
            skips['absent'] += 1
    return selected,dict(skips)


def messages(path):
    with zipfile.ZipFile(path) as z, z.open('diplomacy-corpus/utterances.jsonl') as f:
        for line in f:
            r = json.loads(line)
            m = r['meta']
            need({'game_score_delta','game_score','speaker_intention'}<=m.keys()
                 and str(m['year']).isdecimal(),'Game schema')
            yield r['root'],r['speaker'],m['receiver'],int(m['year']),m['absolute_message_index']


def reverse(turns):
    seen, first, last, begin = set(), {}, {}, {}
    for thread,a,b,y,i in turns:
        game,left,right = thread.split('-')
        x,_,g = a.rpartition('-')
        z,_,h = b.rpartition('-')
        need(g==h==game and {left,right}=={x,z} and x!=z and type(i) is int
             and (game,i) not in seen,'Order or seat')
        seen.add((game,i))
        key = (thread,a,b,y)
        first[key] = min(i,first.get(key,i))
        last[key] = max(i,last.get(key,i))
        target = (game,a,y)
        begin[target] = min(i,begin.get(target,i))
    pairs, skips = {}, Counter()
    for key,i in last.items():
        t,a,b,y = key
        j = first.get((t,b,a,y+1))
        start = begin.get((t.split('-')[0],b,y+1))
        if start is None:
            skips['absent'] += 1
        elif start<=i:
            skips['ambiguous'] += 1
        elif j is None:
            skips['other'] += 1
        else:
            pairs[key] = (i,j)
    return pairs,dict(skips)


def graph(roster):
    owners = defaultdict(set)
    for name,people in roster.items():
        for p in people:
            owners[p].add(name)
    unseen = set(roster)
    out = {}
    while unseen:
        group = {unseen.pop()}
        todo = list(group)
        while todo:
            for p in roster[todo.pop()]:
                new = owners[p] & unseen
                todo.extend(new)
                group.update(new)
                unseen -= new
        out.update(dict.fromkeys(group,min(group)))
    return out


def rooms(path):
    with zipfile.ZipFile(path) as z:
        raw = xml.fromstring(z.read(ami.ROSTER))
        types = xml.fromstring(z.read('ontologies/da-types.xml'))
        labels = {e.get('{http://nite.sourceforge.net/}id') for t in types if t.get('name')=='elicit' for e in t}
        need(labels=={'ami_da_5','ami_da_8','ami_da_11','ami_da_13'},'Changed ontology')
        full,keep = {},{}
        for r in raw:
            obs = r.get('observation')
            full[obs] = {p.get('global_name').strip() for p in r}
            if len(r)==4 and {p.get('role') for p in r}==ami.ROLES:
                keep[obs] = {p.get('role'):(p.get('global_name').strip(),p.get('nxt_agent')) for p in r}
    groups = graph(full)
    need(len(full)==171 and len(set(groups.values()))==34 and len(keep)==138,'Role scope')
    return keep,groups,full


def bind(study):
    path = checked(study)
    if study=='REPLY':
        selected,skips = reverse(messages(path))
        need((selected,skips)==other.reply(path),'Reverse reconstruction')
        original = w.read(PARENT/'attempt01/STRUCTURE.json')['sources']['diplomacy']
        sizes = sorted(Counter(k[0].split('-')[0] for k in selected).values())
        need(len(sizes)==original['games'] and sum(sizes)==original['reverse']==1335
             and sum(sizes)+sum(skips.values())==original['directed_years'],'Pair coverage')
    elif study=='SPECIFICITY':
        dialogues = w.b.load(path)
        selected,skips = prefixes(dialogues)
        need((selected,skips)==other.negotiations(path),'Negotiation reconstruction')
        original = w.read(PARENT/'attempt01/STRUCTURE.json')['sources']['casino']
        need(len(selected)==original['two_speakers']==1030,'Changed opportunity')
        sizes = [2]*len(selected)
        lengths = [sum(t['id']==p and bool(t['text'].strip())
                       for t in d['chat_logs'][:selected[d['dialogue_id']]])
                   for d in dialogues if d['dialogue_id'] in selected for p in sorted(d['participant_info'])]
        need(min(lengths)>0 and max(lengths)>1 and lengths==other.volumes(path,selected),
             'Opportunity totals')
    else:
        ami.check()
        keep,groups,full = rooms(path)
        need((keep,groups,full)==other.roles(path),'Meeting reconstruction')
        sizes = sorted(Counter(groups[r] for r in keep).values())
        skips = {'outside':len(full)-len(keep)}
    need(w.filehash(path)==receipts(study)['source']['sha256'],'File changed')
    return dict(study=study,sizes=sizes,excluded=skips,units=sum(sizes),groups=len(sizes),
                turns=lengths if study=='SPECIFICITY' else [],
                verified=True,human_fold=False,release=False)


def fixture():
    turns = [('1-a-b','a-1','b-1',1,i) for i in (4,2)]
    turns += [('1-a-b','b-1','a-1',2,i) for i in (9,6)]
    turns += [('1-a-b','a-1','b-1',4,10),('1-b-c','b-1','c-1',2,5)]
    need(reverse(turns)==other.directed(turns) and list(reverse(turns)[0].values())==[(4,6)],'Year')
    need(reverse(turns+ [tuple([*turns[2][:4],1])])[1]['ambiguous']==1,'Ordering')
    try:
        reverse(turns+turns[:1])
    except RuntimeError:
        pass
    else:
        raise ValueError('Duplicate index')
    need(graph({'a':{1},'b':{2},'z':{1,2}})==dict.fromkeys('abz','a'),'Lost bridge')
    a,b = 'mturk_agent_1','mturk_agent_2'
    def deal(i,seq):
        return dict(dialogue_id=i,participant_info={a:{},b:{}},chat_logs=seq)
    lines = [dict(id=a,text='hello'),dict(id=b,text='yes'),dict(id=b,text='Submit-Deal')]
    sample = [deal(1,lines+[{}]),deal(2,lines[:1]+lines[2:]),deal(3,lines[:2])]
    need(prefixes(sample)==({1:2},{'limited':1,'absent':1}),'Censoring')
    for line,truth in [('We need water because our baby is sick.',True),
                       ('Firewood is required since we must cook.',True),
                       ('We need food because it matters.',False),
                       ('I do not need food because I have three.',False),
                       ('We need it since my child is sick.',False),
                       ('Food. I need it because my kids are cold.',False)]:
        need(specific(line)==truth==other.specific(line),'Rubric mismatch')
    return True
