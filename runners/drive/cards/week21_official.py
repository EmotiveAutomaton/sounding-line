"""Meetings and full speaker components for the official W-only channels.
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
from collections import defaultdict
from pathlib import Path
from xml.etree import ElementTree
from zipfile import ZipFile
import numpy as np
from . import week18_ami_annotations as ann,week21_audio as audio,week21_bank as bank
from .week21_run import need,sha,LOCAL
HUMAN=False
FILES=audio.FILES+['week21_audio.py','week18_ami_annotations.py']
PEAK=1

def review(args):
    need(args==['ami'] and audio.review(['ami','0'])['count']==96,'Official scope')
    return dict(binding=sha(LOCAL/'bind-voice/BLOCK_DONE.json'),packet=ann.EVIDENCE,
                roster=sha(ann.REPO/ann.ARCHIVE),scope='original channels on W, no clock join')

def assignment(rooms):
    by_person=defaultdict(set)
    for name,people in rooms.items():
        for person in people:by_person[person].add(name)
    idx={};j=0
    for name in sorted(rooms):
        if name in idx:continue
        todo=[name]
        while todo:
            room=todo.pop()
            if room in idx:continue
            idx[room]=j
            for person in rooms[room]:
                todo.extend(by_person[person]-idx.keys())
        j+=1
    need(j==ann.components(rooms),'Full graph')
    return idx

def fixture():
    g=assignment({'a':{0},'b':{0,1},'c':{1},'d':{4}})
    return ann.fixture() is not False and g['a']==g['c']!=g['d']

def execute(d,rec):
    full=ann.check()['structure']
    with ZipFile(ann.REPO/ann.ARCHIVE) as z:
        data=ElementTree.fromstring(z.read(ann.ROSTER))
    rooms={o.get('observation'):{p.get('global_name')for p in o} for o in data}
    keys={(o.get('observation'),p.get('channel')):p.get('global_name')for o in data for p in o}
    g=assignment(rooms)
    need(len(keys)==full['channels']==682 and len(set(g.values()))==full['full_components']==34,'Roster')
    assigned=audio.members('ami')
    claimed=[];seen=set()
    for item in assigned:
        p=Path(item['path']);name=p.parent.name
        ch=p.stem.rsplit('Headset-',1)[-1]
        key=(name,ch)
        need(key in keys and key not in seen and p.name==f'{name}.Headset-{ch}.wav','Official mapping')
        seen.add(key);claimed.append(g[name])
    need(len(seen)==288,'Assignment')
    out=d/'work/components.npy'
    np.save(out,np.asarray(claimed,dtype=np.int16))
    return dict(products={out.name:sha(out)},assigned=288,graph=34,components=len(set(claimed)),
                clock_joined=False,historical_mask=False,release=False,human_fold=False)
