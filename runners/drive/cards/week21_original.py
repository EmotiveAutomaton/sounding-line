"""ICSI original participant channels. Never derive identity from a microphone.
DESIGN CHECK (2026-12-30)
Lessons read: LESSONS §§2–5 and CONTROLS §6.
Gates, null/alternative/direction:
Under the null the two calculations agree. Under the alternative, leakage
or duplication inflates support, missing speakers or a sign change can
erase real signal. Require a corruption witness for both directions.
Verdict bands per arm, exhaustive:
Pass only for exact membership and finite differences strictly below 1e-8.
All other outcomes hold the affected check. No release or admission follows.
"""
from zipfile import ZipFile
from pathlib import PurePosixPath
from collections import defaultdict
from xml.etree import ElementTree
import re
import numpy as np
from . import week21_official as graph,week21_audio as audio,week21_bind as bind
from .week21_run import need,sha,REPO
HUMAN=False
FILES=graph.FILES+['week21_official.py']
PEAK=1
ARCHIVE='_registry/evidence/DC-20261122-01/ICSI_original_transcripts.zip'
CORE=REPO/'corpora/store/external/week5_laughter/ICSI-core.zip'

def review(args):
    need(args==['icsi'] and audio.review(['icsi','0'])['count']==156,'Coverage')
    x=sha(bind.prior.path(ARCHIVE));y=sha(CORE)
    need(x=='9db98ebdd61a085b4f45f24f46e9c9f6c6f26c3c9cd41643a3b9e74362c85de7' and
         y=='cf4860245b9ca9c9ed11a66e5a74cfea2a99a686a52f7580aa0a6bc2225895a9','Roster editions')
    return dict(original=x,core=y,aligned=False)

def header(payload,key):
    root=ElementTree.fromstring(payload)
    need(root.get('Session')==key,'Session mismatch')
    by_channel=defaultdict(set);people=set()
    for node in root.iter('Participant'):
        who=node.get('Name');label=node.get('Channel')
        if not who:continue
        people.add(who)
        if label:
            need(re.fullmatch(r'chan[0-9AB]',label),'Channel code')
            by_channel[label].add(who)
    need(people,'Roster empty')
    return people,by_channel

def fixture():
    a,b=header(b'<Session Session="M"><Participant Name="A" Channel="chan1"/><Participant Name="B" Channel="chan1"/></Session>','M')
    return graph.fixture() and a==b['chan1']=={'A','B'}

def execute(d,rec):
    rooms={};maps={}
    with ZipFile(bind.prior.path(ARCHIVE)) as z:
        for e in z.infolist():
            p=PurePosixPath(e.filename)
            if p.suffix.lower()!='.mrt' or p.stem.lower()=='preambles':continue
            who,m=header(z.read(e),p.stem)
            need(rooms.setdefault(p.stem,who)==who and maps.setdefault(p.stem,m)==m,'Contradictory meeting header')
    with ZipFile(CORE) as z:
        tracks=[PurePosixPath(n).name.split('.')[0] for n in z.namelist() if n.endswith('.words.xml')]
    need(len(rooms)==75 and len(tracks)==494 and set(tracks)==set(rooms),'Word coverage')
    g=graph.assignment(rooms)
    pairs=[];resolved=[]
    for r in audio.members('icsi'):
        name=r['meeting'];mic=PurePosixPath(r['path']).name.split('.')[0]
        need(name in g,'No original roster')
        pairs.append(g[name])
        resolved.append(len(maps[name].get(mic,set()))==1)
    need(len(pairs)==468,'Channel count')
    out=d/'work/components.npy';np.save(out,np.array(pairs,dtype=np.int16))
    return dict(products={out.name:sha(out)},assigned=len(pairs),headers_matched=sum(resolved),components=len(set(pairs)),
                clock_joined=False,historical_mask=False,release=False,human_fold=False)
