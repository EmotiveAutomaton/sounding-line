"""Week 19, MB–MG. Design check dated 28 December 2026.
Lessons 2, 3 and 5 and Controls 6. Leakage inflates null calls and noise hides
plants. Test constructed rivals and recoveries independently. Fail closed on
source drift, a missing condition or disagreement. No partial release.
"""

"""Verify R49 documentation against the actual held annotations, without outcomes."""
import re
from pathlib import PurePosixPath
from zipfile import ZipFile
from xml.etree import ElementTree as E
from . import week19_rooms as prior
from .week19_bind import one,path,pinned
from .week19_run import need,freeze,read,sha,atomic,now
HUMAN=False
PEAK=2
FILES=prior.FILES+['week19_rooms.py']
PIN='8571d5d6a66cc87d6a8e97bb4e9cab56a5a5d71f515bf6b469ef5e6c92eeb9e8'
def review(args):
    need(args in (['ami'],['icsi']),'Scope')
    p=path('_handoffs/repo-requests/DC-20261228-R49/W19-LAUGH-SUPPORT/READY.json')
    need(sha(p)==PIN,'Archive receipt version')
    m=read(p)
    for x in ['note','evidence']:pinned(m[x])
    return dict(evidence=PIN,prior=prior.review(args))
def enrolled(tag):
    m=re.fullmatch('[A-Za-z]+([0-9]{3})',tag)
    return bool(m and 0<int(m[1])<901)
def fixture():
    return enrolled('ABC001') and not any(map(enrolled,['ABC901','ABC908','X','']))
def icsi(d,rec):
    p=path(prior.MRT)
    need(sha(p)==rec['parameters']['prior']['dependencies']['transcript'],'MRT')
    rooms={};unresolved=0
    with ZipFile(p)as f:
        for name in f.namelist():
            key=PurePosixPath(name)
            if key.suffix.lower()!='.mrt' or key.stem.lower()=='preambles':continue
            doc=E.fromstring(f.read(name))
            meet=doc.get('Session')
            tag={v.get('Name')for v in doc.iter('Participant') if v.get('Name')}
            need(meet==key.stem and rooms.setdefault(meet,tag)==tag,'Transcript')
    with ZipFile(one('ami','ICSI-core'))as f:
        known={v.get('tag')for v in E.fromstring(f.read('ICSI/speakers.xml')).iter('speaker') if v.get('tag')}
        retained={k:{s for s in tags if enrolled(s) and s in known}for k,tags in rooms.items()}
        regions=prior.graph({k:v for k,v in retained.items() if v})
        exact=unknown=tagged=0;hit=set()
        for name in f.namelist():
            if not name.endswith('.dialogue-acts.xml'):continue
            key=PurePosixPath(name).name.split('.')[0]
            for act in E.fromstring(f.read(name)).iter('dialogueact'):
                speaker=act.get('participant')
                if speaker not in retained.get(key,()):unknown+=1;continue
                hit.add(key)
                tagged+=1
                exact+=int(act.get('type')=='j')
    need(len(rooms)==75,'Roster')
    return dict(rooms=len(rooms),linked=len(hit),retained_rosters=len(regions),enrolled_components=len(set(regions.values())),
                unassigned_acts=unknown,linked_acts=tagged,exact_j=exact,compound_key=False,eligible=False)
def ami(d):
    with ZipFile(one('ami','AMI.zip'))as f:
        rows=E.fromstring(f.read('corpusResources/meetings.xml'))
        rooms={r.attrib['observation']:{v.attrib['global_name']for v in r}for r in rows}
        component=prior.graph(rooms)
        scenarios={r.attrib['observation']for r in rows if sorted(v.get('role','')for v in r)==['ID','ME','PM','UI']}
        need(len(scenarios)==138 and len(set(component.values()))==34,'All speakers')
        marked=set();present=0
        for name in f.namelist():
            if not name.endswith('.dialog-act.xml'):continue
            room=PurePosixPath(name).name.split('.')[0]
            n=sum(bool(v.get('addressee','').strip())for v in E.fromstring(f.read(name)).iter('dact'))
            if n:marked.add(room);present+=n
    return dict(coverage=len(marked),scenario_coverage=len(marked&scenarios),marks=present,
                eligible=False,recipient_dictionary=False,reply_independence=False)
def execute(d,rec):
    src,=rec['args']
    info=ami(d) if src=='ami' else icsi(d,rec)
    freeze(d/'STRUCTURE.json',info)
    return dict(structure=sha(d/'STRUCTURE.json'),human_fold=False,release=False)
