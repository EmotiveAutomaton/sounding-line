"""Reconstruct activity and alignment on the verified ICSI meeting set.
DESIGN CHECK (2026-12-24)
Lessons read: LESSONS sections 2 to 5 and CONTROLS sections 1 and 6.
Gates, null/alternative/direction: under the null a displaced track or
a flat stream must not increase alignment passes. Under the alternative
wrong speaker, frame phase or clipping can lower recovery. Verify the
exact roster and independently test aligned and displaced PCM.
Verdict bands per arm, exhaustive: reject broken custody or disagreement,
retain ambiguous cases for review, carry matched timing evidence forward.
No study outcome, changes to the clock or public results.
"""
from collections import defaultdict, Counter
from pathlib import Path, PurePosixPath
from zipfile import ZipFile
import numpy as np
from runners.stage14.common import atomic, filehash, freeze, now, read, REPO
from . import week17 as w, week17_channels as ch, week17_icsi_clocks as cc
from . import week17_align_primary as primary, week17_align_verify as verify
from .week15 import require, digest

UNITS = ['W17-ICSI-activity-' + str(i+1) for i in range(5)]
PARENTS = ['SOCIAL-bind', 'SOCIAL-1-cal']
CAP = w.STATE / 'inspections/source-1798126445272762000'
CLOCK_REVIEW = '94e06c24d724c28f6efccd3bda34ad7194c18af62e992deb14ebb5e073d8cea8'


def original():
    ch.original()
    cc.decoder_proof()
    revisions = read(CAP / 'originals.json')['records']
    for op, sha in [(ch, cc.REVIEW), (cc, CLOCK_REVIEW)]:
        d = w.RAW / op.UNIT
        item = read(d/'RESERVATION.json')['review']
        signed = w.STATE / 'reviews' / item['review']
        done = read(d/'COMPLETE.json')
        require(sha == filehash(signed) == item['hash'] == done['review'] and done['verified'], 'Parent review')
        for name, expected in read(signed)['pins'].items():
            f = Path(name)
            if f.stem in revisions and f.parent == Path(__file__).resolve().parent:
                capsule = CAP / (expected + '.source')
                meta = revisions[f.stem]
                require(filehash(capsule) == meta['old'] == expected and filehash(f) == meta['new']
                        and capsule.read_bytes().split(b'"""', 2)[2] == f.read_bytes().split(b'"""', 2)[2],
                        'Archived source or executable changed')
            else:
                require(filehash(f) == expected, 'Input drift')
        for k in ('result', 'checks', 'cost'):
            require(filehash(d / (k.upper()+'.json')) == done[k+'_sha256'], 'Bad terminal')
        require(op.assemble(op.UNIT, d, sha, True) == read(d / 'RESULT.json'), 'Bad replay')
    prior = read(cc.D/'cell-mapping.json')['counts']
    ref = read(w.RAW/cc.UNIT/'cell-clocks.json')['counts']
    require(prior['complete'] == ref['complete'] == ref['full'] == 54 and ref['decoded'] == 333
            and ref['incomplete'] == 21, 'Review population')
    return ref


def inputs(u):
    require(u in UNITS, 'Unknown shard')
    pins = [*cc.inputs(cc.UNIT), Path(cc.__file__), Path(primary.__file__), Path(verify.__file__),
            w.DESIGN/'ICSI_ACTIVITY.md', REPO/'tests/test_week17_activity.py',
            REPO/'tools/week17_activity.py', CAP/'originals.json']
    pins += [CAP/(v['old']+'.source') for v in read(CAP/'originals.json')['records'].values()]
    d = w.RAW / cc.UNIT
    pins += [w.STATE/'reviews'/read(d/'RESERVATION.json')['review']['review']]
    return pins+[d / p for p in ('COMPLETE.json', 'RESERVATION.json', 'COST.json', 'CHECKS.json',
                                   'RESULT.json', 'cell-clocks.json', 'EXECUTE_JOB_USAGE.json')]


def split(weights):
    loads = [0]*5
    buckets = [[] for _ in loads]
    for room in sorted(weights, key=lambda k: (-weights[k], k)):
        pos = loads.index(min(loads))
        buckets[pos].append(room)
        loads[pos] += weights[room]
    require(all(buckets) and sorted(sum(buckets, [])) == sorted(weights), 'Lost meeting')
    return buckets


def layout():
    files = ch.channels(read(ch.MANIFEST))
    former = read(ch.PRIOR)['inventory']
    require(set(files)==set(former) and all(former[k]=={v: item[v] for v in ('bytes','sha256')}
            for k, (_,item) in files.items()), 'Channel ledger disagreement')
    mapping = defaultdict(list)
    rooms = {}
    with ZipFile(ch.CORE) as core, ZipFile(ch.transcript_archive()) as origin:
        people = ch.sources.speakers(core, False)
        for path in core.namelist():
            if path.endswith('.words.xml'):
                room, tag = PurePosixPath(path).name.split('.')[:2]
                mapping[room].append((people.get((room, tag)), path))
        editions = cc.native.editions(origin)
        require(set(editions)==set(mapping) and len(editions)==75, 'Unexpected edition')
        for room, source in sorted(editions.items()):
            roster = ch.assignments(origin.read(source), room)
            local = {Path(rel).stem: f for rel, f in files.items() if f[1]['meeting']==room}
            clocks = {}
            for mic, (path, _) in local.items():
                with path.open('rb') as inp:
                    clocks[mic] = ch.header(inp.read(8192))
            if ch.complete(roster, [p for p, track in mapping[room]], clocks):
                rooms[room] = [(track, *local[roster[person]], clocks[roster[person]])
                               for person, track in sorted(mapping[room])]
    require(len(rooms)==54 and sum(map(len, rooms.values()))==333, 'Matched source changed')
    weights = {room:sum(row[2]['bytes'] for row in items) for room,items in rooms.items()}
    return rooms, split(weights)


def analyze(pcm, hz, times, independent):
    a, x = primary.frames(pcm, hz)
    b, y = verify.frames(pcm, hz)
    require(np.array_equal(a,b) and np.array_equal(x,y), 'Energy or saturation mismatch')
    left = primary.marks(len(a), times)
    right = verify.marks(len(b), independent)
    require(np.array_equal(left, right), 'Different token clocks')
    return primary.assess(primary.reduction(a,x,left), verify.reduction(b,y,right))


def fixture(u):
    require(u in UNITS, 'Unknown shard')
    rng = np.random.default_rng(1724)
    rate = 8000
    wave = np.zeros(60*rate, dtype='<i2')
    spans = []
    for start in range(120, 5800, 217):
        stop = start + 32
        spans.append((start/100, stop/100))
        wave[start*80:stop*80] = rng.integers(-3000,3000,(stop-start)*80, dtype=np.int16)
    ok = analyze(wave,rate,spans,spans)
    require(ok == dict(aligned=True, available=True, quiet=True), 'Aligned signal')
    require(not analyze(np.roll(wave,rate),rate,spans,spans)['aligned'], 'Wrong clock accepted')
    flat = analyze(wave*0,rate,spans,spans)
    require(not flat['aligned'] and not flat['quiet'], 'Silence inferred from dropout')
    return dict(known=True, shifted=True, flat=True, balanced=split({i: i+1 for i in range(10)}))


def measure(u, d):
    original()
    rooms, batches = layout()
    batch = batches[UNITS.index(u)]
    stats = Counter()
    with ZipFile(ch.CORE) as core:
        for room in batch:
            all_clear = True
            for track, path, item, clock in rooms[room]:
                pcm, hz = cc.native.decode_sphere(path,item,cc.DECODER)
                require((len(pcm), hz)==clock, 'Source time changed')
                xml = core.read(track)
                a, b = [[(x[1], x[2]) for x, kind in cc.words.tokens(xml, second) if kind == 'timed']
                        for second in (False, True)]
                result = analyze(pcm,hz,a,b)
                del pcm
                all_clear &= result['aligned']
                stats.update({k:int(v) for k,v in result.items()})
                stats['decoded'] += 1
                atomic(d/'WORK.json', dict(at=now(), reviewed=stats['decoded'], meetings=stats['rooms']))
            stats['rooms'] += 1
            stats['all_clear'] += int(all_clear)
    require(stats['rooms']==len(batch) and stats['decoded']==sum(len(rooms[k]) for k in batch), 'Partial audit')
    return dict(partition=digest(batches), group=digest(batch), counts=dict(stats))


def assemble(u, d, token, replay=False):
    require(u in UNITS, 'Unknown group')
    p = d/'cell-activity.json'
    if not replay:
        data = measure(u,d)
        freeze(p, dict(unit=u, token=token, data=data, seal=digest(data), public=False))
    blob = read(p)
    rows = blob['data']
    count = rows['counts']
    require(blob['unit']==u and blob['token']==token and digest(rows)==blob['seal']
            and blob['public'] is False and set(rows)=={'counts','group','partition'}
            and set(count)=={'rooms','decoded','aligned','available','quiet','all_clear'}
            and 0 < count['rooms'] <= 54 and count['rooms']*2 <= count['decoded'] <= 333
            and count['all_clear'] <= count['rooms'] and count['aligned'] <= count['available']
            and all(0<=v<=count['decoded'] for v in count.values()), 'Invalid activity receipt')
    return dict(unit=u,sample=count['decoded'],rows=[dict(checked=True, release=False)],
                limit='Acoustic timing screen only. No automatic exclusion, retiming, effect, or release.')
