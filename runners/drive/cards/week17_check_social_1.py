"""CHECK17 SOCIAL-1. Rebuild speaker components and fold loads directly from archives.
DESIGN CHECK (2026-12-24)
Lessons read: LESSONS sections 2 to 5 and CONTROLS sections 1 and 6.
Gates, null/alternative/direction: under the null a duplicate source can exaggerate
support. Under the alternative a missing clock can hide a contribution. Count
whole source families and inspect coverage before considering any estimate.
Verdict bands per arm, exhaustive: stop on drift or disagreement. A demonstrated
support failure supplies no estimate. Otherwise require the registered paired
measurement, controls and six-position review before interpretation.
"""
from collections import defaultdict, Counter
from hashlib import sha256
import json
from xml.etree import ElementTree
from zipfile import ZipFile
from pathlib import Path
from runners.stage14.common import REPO, read, filehash, freeze
from .week15 import require, digest
from . import week17 as w, week17_gate as gate

from . import week17_joint_records as proof, week17_bind as bind


def inputs(u):
    require(u == 'W17-CHECK17-SOCIAL-1','Unexpected verifier')
    return [*proof.pins(), REPO/'tools/week17_pairs.py']


def independent(link):
    # Traverse alternating session and speaker nodes. The smallest person tag is
    # the canonical name of a component in the original largest-first packing.
    appearances = defaultdict(set)
    for room,people in link.items():
        for person in people:
            appearances[person].add(room)
    left = set(link)
    labels = {}
    while left:
        stack = [left.pop()]
        people, rooms = set(), set()
        while stack:
            room = stack.pop()
            rooms.add(room)
            for name in link[room] - people:
                people.add(name)
                new = appearances[name] & left
                left.difference_update(new)
                stack.extend(new)
        labels.update(dict.fromkeys(rooms,('person',min(people))))
    weights = Counter(labels.values())
    sizes = [0]*5
    folds = {}
    for label in sorted(weights, key=lambda x:(-weights[x],sha256(str(x).encode()).digest())):
        best = min(range(5),key=sizes.__getitem__)
        folds[label] = best
        sizes[best] += weights[label]
    h = digest([[room,folds[labels[room]]] for room in sorted(labels)])
    return dict(rooms=len(labels),people=len(appearances),connected=len(weights),
                room_folds=sizes,link_digest=h),sum(len(v)>1 for v in appearances.values())


def conference(z,ami):
    by_channel = defaultdict(set)
    if ami:
        with z.open('corpusResources/meetings.xml') as f:
            for session in ElementTree.parse(f).getroot():
                for tag in session:
                    code = tag.get('nxt_agent')
                    if code and tag.get('global_name'):
                        by_channel[session.attrib['observation'],code].add(tag.attrib['global_name'])
    else:
        for name in z.namelist():
            if name.startswith('ICSI/DialogueActs/') and name.endswith('.xml'):
                with z.open(name) as f:
                    for _,part in ElementTree.iterparse(f,events=('end',)):
                        who = part.get('participant')
                        if who:
                            for target in part:
                                if target.tag.split('}')[-1] == 'child':
                                    ref = target.get('href','').partition('#')[0]
                                    bits = ref.replace(chr(92),'/').split('/')[-1].split('.')
                                    if len(bits)>=3:
                                        by_channel[tuple(bits[:2])].add(who)
    tracks = [tuple(s.rsplit('/',1)[-1].split('.')[:2]) for s in z.namelist()
              if s.endswith('.words.xml')]
    assigned = {k:next(iter(v)) for k,v in by_channel.items() if len(v)==1}
    people = defaultdict(set)
    for item in set(tracks).intersection(assigned):
        people[item[0]].add(assigned[item])
    g,_ = independent(people)
    return dict(g,tracks=len(tracks),unmapped=len(set(tracks).difference(assigned)))


def transcript(z,name):
    streams = [s for s in z.namelist() if s.endswith('/utterances.jsonl') and
               not s.startswith('__MACOSX')]
    if name == 'iq2':
        require(len(streams)==2 and z.read(streams[0])==z.read(streams[1]),'Alias mismatch')
        stream = 'iq2_corpus/utterances.jsonl'
    else:
        stream, = streams
    links = defaultdict(set)
    n = clocks = stamped = 0
    with z.open(stream) as f:
        for line in f:
            row = json.loads(line.decode('utf-8'))
            n += 1
            if name=='iq2' and row['meta']['speakertype'] not in {'against','for'}:
                continue
            who = row['speaker'] if 'user' not in row else row['user']
            if isinstance(who,dict):
                who=who['name']
            if name=='tennis' and str(who).upper() in {'QUESTIONER','INTERVIEWER','REPORTER'}:
                continue
            where = row['root'] if 'root' in row else row['conversation_id']
            require(where is not None and who is not None, 'Lost key')
            links[str(where)].add(str(who))
            t = row.get('timestamp')
            clocks += int(isinstance(t,(float,int)))
            stamped += int(t is not None and t!='')
    stats,repeats = independent(links)
    return dict(stats,records=n,timestamped=clocks,repeat_speakers=repeats),stamped


def possible(audio, timed):
    # Give every unexcluded source full benefit of the doubt.
    return {'Seamless','ICSI-core','CANDOR'} | (audio & {'AMI','iq2','switchboard'}) | (
        timed & {'iq2','switchboard'})


def fixture(u):
    info,n = independent({'a':{'x','z'},'b':{'y','x'},'c':{'t'}})
    require(info['connected']==2 and n==1 and info['room_folds']==[2,1,0,0,0],'Folds')
    require(len(possible(set(),set()))==3 and len(possible({'AMI'},set()))==4 and
            len(possible(set(),{'switchboard'}))==4,'Boundary')
    return dict(known_upper=3, connected=True, survey_reads=0)


def measure():
    inputs = {x:bind.one(x+'-corpus','*.zip') for x in ('tennis','switchboard','iq2')}
    for label in ('ICSI-core','AMI'):
        inputs[label] = bind.LOCAL/'week5_laughter'/(label+'.zip')
    info = {}
    timed, audio = set(), set()
    for key,path in inputs.items():
        with ZipFile(path) as z:
            if any(i.filename.lower().endswith(('.flac','.mp3','.wav','.sph','.ogg','.m4a'))
                   for i in z.infolist()):
                audio.add(key)
            if key in ('AMI','ICSI-core'):
                info[key] = conference(z,key=='AMI')
            else:
                info[key],n = transcript(z,key)
                if n:
                    timed.add(key)
    return info, (set(inputs)|{'Seamless','CANDOR'}) - possible(audio,timed)


def assemble(u,d,token,replay=False):
    require(u == 'W17-CHECK17-SOCIAL-1', 'Unexpected arm')
    return proof.record(u,d,token,replay,'independent',*measure())
