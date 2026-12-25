"""ICSI source verification before any context or speech comparison.
DESIGN CHECK (2026-12-24)
Lessons read: LESSONS sections 2 to 5 and CONTROLS sections 1 and 6.
Gates, null/alternative/direction: under the null no token past the
native end can be a real opportunity. Rounding down causes a false positive.
Under the alternative a token ending on the last boundary must remain,
so discarding equality creates a false negative. Require exact byte and
sample checksums and identical paired bounds in both cases. A shifted or
truncated recording can bias the difference in either direction.
Verdict bands per arm, exhaustive: refuse unverified channels and roster
drift, retain boundary exclusions and count only fully covered turns.
No independent claim, new exposure, score, transcript or waveform output.
"""
from collections import Counter, defaultdict
from decimal import Decimal
from fractions import Fraction
from pathlib import Path, PurePosixPath
from tempfile import TemporaryDirectory
from zipfile import ZipFile
import numpy as np

from runners.stage14.common import REPO, filehash, freeze, read
from . import week17 as w, week17_channels as c, week17_readers as words
from . import week7_icsi_recordings as native, week7_lgh1_sound_v1 as sound
from .week15 import digest, require

UNIT = 'W17-ICSI-clock-audit'
PARENTS = c.PARENTS
D = w.RAW / c.UNIT
DECODER = c.PRIOR.parent / 'icsi-decoder' / 'sph2pipe.exe'
REVIEW = '6a025413572f2c56c1f6d1dbfaf163fafdbbb3cab7b29252680304965dc6b38f'


def inputs(u):
    require(u == UNIT, 'Wrong audit')
    return [*c.inputs(c.UNIT), Path(c.__file__), Path(native.__file__), Path(sound.__file__),
            DECODER, w.DESIGN / 'ICSI_CLOCKS.md', REPO / 'tests/test_week17_icsi_clocks.py',
            REPO / 'tools/week17_icsi_clock_review.py',
            w.STATE / 'reviews' / read(D / 'RESERVATION.json')['review']['review'],
            *[D / p for p in ('COMPLETE.json', 'CHECKS.json', 'RESULT.json', 'COST.json',
                               'cell-mapping.json', 'RESERVATION.json', 'EXECUTE_JOB_USAGE.json')]]


def decoder_proof():
    pins = read(c.PRIOR)['pins']
    for path in (Path(native.__file__), Path(sound.__file__), DECODER):
        require([v for k, v in pins.items() if Path(k).name == path.name] == [filehash(path)],
                'Changed decoder or reference reader')
    require(filehash(DECODER) == 'cc9cd514a31122f2dbba6f7b18c3aa6f6e55819ee64c7e61ad8edef5e32ede35',
            'Unexpected native decoder')


def original():
    c.original()
    decoder_proof()
    done = read(D / 'COMPLETE.json')
    item = read(D / 'RESERVATION.json')['review']
    path = w.STATE / 'reviews' / item['review']
    require(done['verified'] and done['review'] == filehash(path) == item['hash'] == REVIEW
            and all(filehash(Path(k)) == v for k, v in read(path)['pins'].items()), 'Channel review drift')
    for name in ('result', 'checks', 'cost'):
        require(done[name + '_sha256'] == filehash(D / (name.upper() + '.json')), 'Changed terminal')
    require(read(D / 'CHECKS.json') == dict(replayed=True,
                files={'cell-mapping.json': filehash(D / 'cell-mapping.json')})
            and c.assemble(c.UNIT, D, REVIEW, True) == read(D / 'RESULT.json'), 'Bad mapping replay')
    former = read(c.PRIOR)['inventory']
    latest = c.channels(read(c.MANIFEST))
    require(set(latest) == set(former) and all(former[k] == {f: x[f] for f in ('sha256', 'bytes')}
            for k, (_, x) in latest.items()), 'Conflicting recording evidence')
    return read(D / 'cell-mapping.json')['counts']


def contained(data, n, rate, second):
    """Do not round an out-of-range token back into the recording."""
    number = Fraction if second else Decimal
    total = inside = 0
    for item, kind in words.tokens(data, second):
        if kind == 'timed':
            _, start, end = item
            total += 1
            if 0 <= number(str(start))*rate < number(str(end))*rate <= n:
                inside += 1
    return total, inside


def decoded(path, pin):
    x, rate = native.decode_sphere(path, pin, DECODER)
    with path.open('rb') as stream:
        data = stream.read(8192)
    n, hz = c.header(data)
    require((len(x), rate) == (n, hz) and x.dtype == np.dtype('<i2') and x.ndim == 1 and np.isfinite(x).all(), 'Bad samples or clock')
    return n, rate


def scan(expected):
    files = c.channels(read(c.MANIFEST))
    counts = Counter()
    mapping = defaultdict(list)
    with ZipFile(c.CORE) as core, ZipFile(c.transcript_archive()) as original_zip:
        who = c.sources.speakers(core, False)
        for p in core.namelist():
            if p.endswith('.words.xml'):
                room, tag = PurePosixPath(p).name.split('.')[:2]
                mapping[room].append((who.get((room, tag)), p))
        editions = native.editions(original_zip)
        require(set(mapping) == set(editions) and len(mapping) == 75, 'Meeting edition mismatch')
        for room, source in sorted(editions.items()):
            roster = c.assignments(original_zip.read(source), room)
            keys = {Path(k).stem: pair for k, pair in files.items() if pair[1]['meeting'] == room}
            clocks = {}
            for mic, (path, _) in keys.items():
                with path.open('rb') as stream:
                    clocks[mic] = c.header(stream.read(8192))
            people = [who for who, track in mapping[room]]
            if not c.complete(roster, people, clocks):
                counts['incomplete'] += 1
                continue
            counts['complete'] += 1
            covered = True
            for person, name in mapping[room]:
                mic = roster[person]
                n, rate = decoded(*keys[mic])
                require((n, rate) == clocks[mic], 'Changed sampling clock')
                counts['decoded'] += 1
                xml = core.read(name)
                a = contained(xml, n, rate, False)
                require(a == contained(xml, n, rate, True), 'Different boundary counts')
                covered &= a[0] > 0 and a[0] == a[1]
            counts['full' if covered else 'boundary_review'] += 1
    require(all(counts[k] == expected[k] for k in ('complete', 'incomplete'))
            and counts['decoded'] >= 2 * counts['complete'] > 0, 'Changed admitted roster')
    return {k: counts[k] for k in ('complete', 'incomplete', 'decoded', 'full', 'boundary_review')}


def fixture(u):
    require(u == UNIT, 'Unknown clock audit')
    decoder_proof()
    # Include native LF and CR-LF samples, extreme signed PCM, and zeros.
    data = np.tile(np.array([10, 13, 2573, -32768, 32767, 0, -1, 100], dtype='<i2'), 1000)
    total = int(data.sum(dtype=np.int64)) % 65536
    raw = ('NIST_1A\n   1024\nchannel_count -i 1\nsample_rate -i 8000\n'
           'sample_count -i 8000\nsample_n_bytes -i 2\nsample_sig_bits -i 16\n'
           'sample_byte_format -s2 01\nsample_coding -s3 pcm\n'
           f'sample_checksum -i {total}\nend_head\n').encode().ljust(1024) + data.tobytes()
    with TemporaryDirectory(dir=w.STATE / 'inspections') as scratch:
        p = Path(scratch) / 'invented.sph'
        p.write_bytes(raw)
        pin = dict(bytes=len(raw), sha256=filehash(p))
        x, hz = native.decode_sphere(p, pin, DECODER)
        require(hz == 8000 and x.dtype == np.dtype('<i2') and np.array_equal(x, data), 'Native PCM mismatch')
    xml = b'<root><w starttime="0.8" endtime="1">a</w><w starttime="1" endtime="1.00001">b</w></root>'
    require(contained(xml, 8000, 8000, False) == contained(xml, 8000, 8000, True) == (2, 1),
            'Boundary rounding')
    return dict(native_pcm=True, exact_boundary=True, overrun_excluded=True)


def assemble(u, d, token, replay=False):
    require(u == UNIT, 'Wrong diagnostic')
    target = d / 'cell-clocks.json'
    if not replay:
        counts = scan(original())
        freeze(target, dict(token=token, counts=counts, seal=digest(counts), public=False))
    record = read(target)
    counts = record['counts']
    require(record['token'] == token and record['public'] is False and record['seal'] == digest(counts)
            and set(counts) == {'complete', 'incomplete', 'decoded', 'full', 'boundary_review'}
            and counts['complete'] + counts['incomplete'] == 75
            and counts['full'] + counts['boundary_review'] == counts['complete']
            and 2 * counts['complete'] <= counts['decoded'] <= 468 and min(counts.values()) >= 0,
            'Corrupt clock proof')
    return dict(unit=u, sample=75, rows=[dict(checked=True, release=False)],
                limit='Native sample bounds only. Alignment and activity remain separate requirements.')
