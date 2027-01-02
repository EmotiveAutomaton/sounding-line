"""W18-ROOMS-1 receipt check on W. Read only the AMI roster and ZIP directory.

The original bind includes an independent, partial audio source. This supplement
confers no admission, makes no folds and never decodes a recording or transcript.
"""
from collections import defaultdict
import hashlib
import json
from pathlib import Path
from xml.etree import ElementTree
from zipfile import ZipFile

from . import week18_bind as bind


REPO = Path(__file__).resolve().parents[3]
HANDOFF = '_handoffs/repo-requests/DC-20261226-R48/W18-DATA-CHECK/EVIDENCE.json'
EVIDENCE = 'ff8aaa6460ff567a5c3e9ebb438ec33fb3f2f0840821ccaf5486bce987995160'
SOURCE = 'open/repository-ami-icsi/'
ARCHIVE = 'corpora/store/external/week5_laughter/AMI.zip'
ROSTER = 'corpusResources/meetings.xml'
ROLES = {'PM', 'UI', 'ME', 'ID'}


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def components(rooms):
    """Connect meetings through any returning speaker, including indirect links."""
    by_speaker = defaultdict(set)
    for room, speakers in rooms.items():
        for speaker in speakers:
            by_speaker[speaker].add(room)
    unseen = set(rooms)
    total = 0
    while unseen:
        todo = [unseen.pop()]
        total += 1
        while todo:
            for speaker in rooms[todo.pop()]:
                neighbours = by_speaker[speaker] & unseen
                unseen.difference_update(neighbours)
                todo.extend(neighbours)
    return total


def inventory(xml, members):
    rooms, scenario = {}, {}
    dialogues = 0
    for room in ElementTree.fromstring(xml):
        obs = room.get('observation')
        require(room.tag == 'meeting' and obs and obs not in rooms and len(room),
                'Missing or repeated meeting')
        for key in ('channel', 'global_name', 'nxt_agent'):
            values = {s.get(key, '').strip() for s in room}
            require('' not in values and len(values) == len(room), 'Invalid speaker mapping')
        rooms[obs] = {s.get('global_name').strip() for s in room}
        complete = True
        for speaker in room:
            require(speaker.tag == 'speaker', 'Unexpected roster element')
            stem = obs + '.' + speaker.get('nxt_agent') + '.'
            require('words/' + stem + 'words.xml' in members and
                    'segments/' + stem + 'segments.xml' in members, 'Missing annotation index')
            complete &= 'dialogueActs/' + stem + 'dialog-act.xml' in members
        dialogues += int(complete)
        roles = [s.get('role') for s in room]
        if len(roles) == 4 and set(roles) == ROLES:
            require(complete, 'Missing role dialogue index')
            scenario[obs] = rooms[obs]
    return dict(meetings=len(rooms), channels=sum(map(len, rooms.values())),
                four_speaker_meetings=sum(len(s) == 4 for s in rooms.values()),
                full_dialogue_sets=dialogues, four_roles=len(scenario),
                full_components=components(rooms), restricted_diagnostic=components(scenario))


def fixture():
    require(components({'left': {'a'}, 'right': {'b'}, 'bridge': {'a','b'}}) == 1 and
            components({'left': {'a'}, 'right': {'b'}}) == 2, 'Missed bridge')
    people = [f'<speaker role="{role}" global_name="p{i}" channel="{i}" nxt_agent="{i}"/>'
              for i, role in enumerate(sorted(ROLES))]
    xml = '<root><meeting observation="m">' + ''.join(people) + '</meeting></root>'
    names = {f'{d}/m.{i}.{layer}.xml' for i in range(4) for d, layer in
             [('words','words'), ('segments','segments'), ('dialogueActs','dialog-act')]}
    require(inventory(xml, names)['four_roles'] == 1, 'Missing complete roster')
    require(inventory(xml.replace('role="PM"', ''), names)['four_roles'] == 0,
            'Inferred missing role')
    for broken, index in [(xml.replace('global_name="p1"', 'global_name="p0"'), names),
                          (xml, names - {'dialogueActs/m.1.dialog-act.xml'})]:
        try:
            inventory(broken, index)
        except ValueError:
            continue
        raise ValueError('Roster corruption accepted')


def check():
    base = bind.root()
    evidence = bind.under(base, HANDOFF)
    require(bind.sha(evidence) == EVIDENCE, 'Changed evidence')
    packet = bind.load(evidence)
    pins = packet['sha256']['SOUNDING_LINE_DATA_ROOT']
    for name in ('SOURCE.json', 'REPOSITORY_FILES.json', 'SCHEMA.json', 'REPORTING_R48.md'):
        require(bind.sha(bind.under(base, SOURCE + name)) == pins[SOURCE + name],
                'Annotation receipt mismatch')
    source = bind.load(bind.under(base, SOURCE + 'SOURCE.json'))
    files = bind.load(bind.under(base, SOURCE + 'REPOSITORY_FILES.json'))
    require(source['status'] == 'held' and source['slug'] == 'repository-ami-icsi',
            'Annotation receipt unavailable')
    ami = packet['AMI']
    for entries in (source['repository_files'], files['files']):
        matches = [x for x in entries if x['repository_path'] == ARCHIVE]
        require(matches == [ami['source']], 'Missing, ambiguous or changed repository pointer')
    path = bind.checked(REPO, ARCHIVE, ami['source'])
    with ZipFile(path) as archive:
        names = archive.namelist()
        require(len(set(names)) == len(names), 'Ambiguous archive member')
        roster = archive.read(ROSTER)
        require(hashlib.sha256(roster).hexdigest() == ami['roster_sha256'], 'Changed roster')
        result = inventory(roster, set(names))
    full, subset = ami['all_meetings'], ami['four_role_meetings']
    require(result == dict(meetings=full['meetings'], channels=full['registered_channels'],
                           four_speaker_meetings=full['four_speakers'],
                           full_dialogue_sets=full['full_dialogue_act_file_sets'],
                           four_roles=subset['meetings'], full_components=full['annotation_only_components'],
                           restricted_diagnostic=subset['annotation_only_components']),
            'Archive and local inventories disagree')
    require(subset['full_dialogue_act_file_sets'] == result['four_roles'] < result['meetings']
            and ami['admission'] is False, 'Revisit roster disposition')
    return dict(unit='W18-ROOMS-1-bind', scope='manual roster and member names only',
                structure=result, evidence=EVIDENCE, human_fold=False, release=False,
                audio_read=False, scientific_admission=False)


if __name__ == '__main__':
    fixture()
    print(json.dumps(check(), sort_keys=True))
