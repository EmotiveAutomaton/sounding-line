"""ICSI native clock and channel coverage only. No speech measurement.
DESIGN CHECK (2026-12-24)
Lessons read: LESSONS sections 2 to 5 and CONTROLS sections 1 and 6.
Gates, null/alternative/direction: under the null a spare microphone can
be quiet during another person's speech, biasing silence counts upward
and producing false positives. Under the alternative a shared input can
hide a true pause and bias counts downward. Require matching inventories,
unique participant channels and the same native rate in both cases.
A checksum mismatch can shift timestamps in either direction.
Verdict bands per arm, exhaustive: refuse changed sources, retain missing
assignments as exclusions, carry complete joins to a separate acoustic review.
No effect or new protected position.
"""
from collections import Counter
from hashlib import sha256
from pathlib import Path, PurePosixPath
import re
from xml.etree import ElementTree as ET
from zipfile import ZipFile

from runners.stage14.common import REPO, filehash, freeze, read
from tools import week17_social_sources as sources, week17_readers as verified
from . import week17 as w, week17_bind as bind, week17_gate as gate
from . import week17_acoustic_support as audio, week17_acoustic_replay as check
from .week15 import require, digest

UNIT = 'W17-ICSI-channel-audit'
PARENTS = ['SOCIAL-bind', 'SOCIAL-1-cal']
ROOT = bind.folder('icsi-close-talk')
MANIFEST = ROOT / 'SOURCE.json'
CORE = bind.LOCAL / 'week5_laughter/ICSI-core.zip'
PRIOR = REPO / '.agent-state/drive-20261115/week7-phase1/ICSI_CHANNEL_REPAIR.json'
INDEX = bind.LOCAL / 'week5_laughter/RETRIEVAL.json'


def transcript_archive():
    receipt = read(PRIOR)
    target = bind.BASE / '_registry/evidence/DC-20261122-01/ICSI_original_transcripts.zip'
    require(target.resolve().is_relative_to(bind.BASE.resolve())
            and receipt['constructed_checks_passed'] and
            [h for k, h in receipt['pins'].items() if Path(k).name == target.name]
            == [filehash(target)] == ['9db98ebdd61a085b4f45f24f46e9c9f6c6f26c3c9cd41643a3b9e74362c85de7'],
            'Missing original microphone assignment evidence')
    return target


def prior_reader():
    return verified.terminal('W17-SOCIAL-1-reader-ICSI')


def inputs(u):
    require(u == UNIT, 'Unknown review')
    return [MANIFEST, CORE, PRIOR, INDEX, transcript_archive(),
            w.DESIGN / 'ICSI_CHANNELS.md', w.DESIGN / 'MEETING_SUPPORT.md',
            REPO / 'tools/week17_channel_review.py', REPO / 'tests/test_week17_channels.py',
            REPO / 'tests/test_week17_acoustic_support.py',
            *[Path(m.__file__) for m in (audio, check, audio.clock, bind, gate, sources, verified, verified.op)],
            *gate.protocol(),
            *[prior_reader() / f for f in ('RESULT.json', 'CHECKS.json', 'COST.json', 'COMPLETE.json')]]


def original():
    require(gate.barrier()['SOCIAL-1']['passed'], 'Calibration gate')
    prior_reader()
    d = w.completed('SOCIAL-bind')
    r = read(d / 'RESERVATION.json')['review']
    path = w.STATE / 'reviews' / r['review']
    require(filehash(path) == r['hash'] == read(d / 'COMPLETE.json')['review'], 'Changed binding')
    old = read(path)['pins']
    for p in (INDEX, MANIFEST):
        require(old[str(p.resolve())] == filehash(p), 'Changed source inventory')
    require([row['sha256'] for row in read(INDEX) if row['source'] == 'ICSI-core'] == [filehash(CORE)],
            'Unverified ICSI annotation archive')
    transcript_archive()
    channels(read(MANIFEST))


def header(data):
    """Parse original SPHERE text with separate field and line checks."""
    require(data.startswith(b'NIST_1A\n') and len(data) >= 16, 'Missing SPHERE signature')
    length = int(data[8:16])
    require(16 < length <= len(data) and b'end_head' in data[16:length], 'Incomplete header')
    raw = data[16:length].split(b'end_head', 1)[0]
    values = []
    for name in (b'channel_count', b'sample_count', b'sample_rate'):
        fields = [line.split() for line in raw.splitlines() if line.split()[:1] == [name]]
        require(len(fields) == 1 and len(fields[0]) == 3 and fields[0][1] == b'-i', 'Bad clock field')
        found = re.findall(rb'(?m)^' + name + rb'[ \t]+-i[ \t]+([0-9]+)[ \t\r]*$', raw)
        require(len(found) == 1 and int(found[0]) == int(fields[0][2]), 'Native clock disagreement')
        values.append(int(found[0]))
    channels, size, rate = values
    require(channels == 1 and size > 0 and 8000 <= rate <= 96000, 'Unsupported microphone')
    return size, rate


def channels(meta):
    require(meta['slug'] == 'icsi-close-talk', 'Wrong holding')
    rows = meta['local_files']
    require(len(rows) == 624 and len({r['meeting'] for r in rows}) == 75, 'Incomplete release')
    needed = meta['coverage']['required_channel_paths']
    require(len(set(needed)) == len(needed) == 468, 'Changed participant inventory')
    result = {}
    for item in rows:
        rel = '/'.join(Path(item['path']).parts[-2:])
        require(type(item['assigned_in_annotation_metadata']) is bool and
                item['assigned_in_annotation_metadata'] == (rel in needed), 'Assignment mismatch')
        if rel not in needed:
            continue
        path = (bind.BASE / item['path']).resolve()
        require(path == (ROOT / 'raw' / rel).resolve() and path.is_relative_to(ROOT.resolve())
                and PurePosixPath(rel).parent.name == item['meeting']
                and item['format'] == 'NIST SPHERE' and rel not in result,
                'Changed path, kind or assignment')
        result[rel] = path, item
    require(set(result) == set(needed) and len({path for path, item in result.values()}) == len(needed)
            and len({item['meeting'] for path, item in result.values()}) == 75, 'Missing microphone')
    return result


def read_clock(path, item):
    require(path.stat().st_size == item['bytes'], 'Changed file length')
    h = sha256()
    with path.open('rb') as stream:
        start = stream.read(8192)
        h.update(start)
        for block in iter(lambda: stream.read(2**20), b''):
            h.update(block)
    require(h.hexdigest() == item['sha256'], 'Unverified participant channel')
    return header(start)


def assignments(data, meeting):
    """Read channel headers only. Never derive microphone IDs from word filenames."""
    root = ET.fromstring(data)
    require(root.get('Session') == meeting, 'Different recording')
    result = {}
    for node in root.iter('Participant'):
        name, mic = node.get('Name'), node.get('Channel')
        if name:
            require(not mic or re.fullmatch(r'chan[0-9AB]', mic), 'Unknown channel')
            require(result.setdefault(name, mic) == mic, 'Conflicting channel')
    require(result, 'Absent participant header')
    return result


def complete(roster, speakers, clocks):
    if (not speakers or None in speakers or len(speakers) != len(set(speakers))
            or set(speakers) != set(roster) or not all(roster.values())
            or len(set(roster.values())) != len(roster)
            or set(clocks) != set(roster.values())):
        return False
    return len(roster) >= 2 and len({rate for size, rate in clocks.values()}) == 1


def scan():
    mapping = {}
    with ZipFile(transcript_archive()) as bundle:
        for entry in bundle.infolist():
            p = PurePosixPath(entry.filename)
            if p.suffix.lower() != '.mrt' or p.stem.lower() == 'preambles':
                continue
            roster = assignments(bundle.read(entry), p.stem)
            require(mapping.setdefault(p.stem, roster) == roster, 'Competing assignments')
    with ZipFile(CORE) as bundle:
        who = sources.speakers(bundle, False)
        tracks = [tuple(PurePosixPath(n).name.split('.')[:2])
                  for n in bundle.namelist() if n.endswith('.words.xml')]
    require(len(tracks) == 494 and set(mapping) == {m for m, a in tracks}
            and len(mapping) == 75, 'Different transcript coverage')
    files = channels(read(MANIFEST))
    # A repaired assignment and the original inventory can legitimately
    # differ. Never fill an unrecorded channel with an ambient microphone.
    flags = Counter()
    for meeting, roster in sorted(mapping.items()):
        speakers = [who.get(key) for key in tracks if key[0] == meeting]
        clocks = {}
        for rel, (path, item) in files.items():
            if item['meeting'] == meeting:
                clocks[Path(rel).stem] = read_clock(path, item)
        flags['assigned'] += len(clocks)
        good = complete(roster, speakers, clocks)
        flags['complete' if good else 'incomplete'] += 1
    require(flags['assigned'] == 468 and flags['complete'] + flags['incomplete'] == 75,
            'Lost meeting')
    return {k: flags[k] for k in ('assigned', 'complete', 'incomplete')}


def fixture(u):
    require(u == UNIT, 'Unknown diagnostic')
    roster = assignments(b'<Meeting Session="one"><Participant Name="a" Channel="chan1"/>'
                         b'<Participant Name="b" Channel="chan2"/></Meeting>', 'one')
    text = (b'NIST_1A\n   1024\nchannel_count -i 1\nsample_count -i 64000\n'
            b'sample_rate -i 16000\nend_head\n').ljust(1024)
    clock = header(text)
    require(clock == (64000, 16000), 'Wrong native clock')
    clocks = {c: clock for c in roster.values()}
    require(complete(roster, ['b', 'a'], clocks), 'Complete mapping lost')
    require(not complete(roster, ['b', 'b'], clocks)
            and not complete(roster, ['b', None], clocks)
            and not complete(roster, ['a', 'b'], dict(clocks, chan1=(64000, 8000)))
            and not complete(dict(roster, a='chan2'), ['a', 'b'], clocks),
            'Invalid roster admitted')
    return dict(header=True, shared=True, unassigned=True, clock=True)


def assemble(u, d, token, replay=False):
    require(u == UNIT, 'Unknown diagnostic')
    p = d / 'cell-mapping.json'
    if not replay:
        original()
        counts = scan()
        freeze(p, dict(token=token, counts=counts, seal=digest(counts), release=False))
    value = read(p)
    counts = value['counts']
    require(value['token'] == token and not value['release'] and value['seal'] == digest(counts)
            and set(counts) == {'assigned', 'complete', 'incomplete'}
            and counts['assigned'] == 468 and counts['complete'] + counts['incomplete'] == 75
            and min(counts.values()) >= 0, 'Invalid mapping receipt')
    return dict(unit=u, rows=[dict(checked=True, release=False)], sample=75,
                limit='ICSI assignment and header review only. No decoded signals or scientific release.')
