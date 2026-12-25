"""Authenticate engineering and scientific parents without treating checks as studies.
DESIGN CHECK (2026-12-24)
Lessons read: LESSONS sections 2 to 5 and CONTROLS sections 1 and 6.
Gates, null/alternative/direction: under the null a duplicate source can exaggerate
support. Under the alternative a missing clock can hide a contribution. Count
whole source families and inspect coverage before considering any estimate.
Verdict bands per arm, exhaustive: stop on drift or disagreement. A demonstrated
support failure supplies no estimate. Otherwise require the registered paired
measurement, controls and six-position review before interpretation.
"""
from pathlib import Path
from runners.stage14.common import REPO, read, filehash, freeze
from .week15 import require, digest
from . import week17 as w, week17_gate as gate

from tools import week17_readers as host, week17_social_sources as sources
from . import week17_readers as readers, week17_bind as bind

DOC = w.DESIGN / 'JOINT_ELIGIBILITY.md'
TEST = REPO / 'tests/test_week17_joint_eligibility.py'
STUDY = 'SOCIAL-1'
FOLD = ('AMI', 'ICSI-core', 'iq2', 'switchboard', 'tennis')
SUPPORT = [*readers.UNITS, 'W17-ICSI-cross-meeting', 'W17-SOCIAL-1-side-graph',
           *('W17-AMI-roles-'+str(i) for i in range(1, 6)),
           *('W17-Seamless-timing-'+str(i) for i in range(1, 6))]


def engineering(u):
    """Authenticate a completed auxiliary arm with original worker and charge."""
    d = w.RAW / u
    t = read(d/'COMPLETE.json')
    item = read(d/'RESERVATION.json')['review']
    review = w.STATE/'reviews'/item['review']
    require(review.parent == w.STATE/'reviews' and t['verified']
            and t['unit'] == item['unit'] == u == item['attempt']
            and filehash(review) == t['review'] == item['hash']
            and not (d/'FAILED.json').exists(), 'Qualification identity')
    for k in ('cost','checks','result'):
        require(t[k+'_sha256'] == filehash(d/(k.upper()+'.json')), 'Changed qualification')
    usage = read(d/'COST.json')
    check = read(d/'CHECKS.json')
    require(usage['usage_sha256'] == filehash(d/'EXECUTE_JOB_USAGE.json')
            and usage['reservation_sha256'] == filehash(d/'RESERVATION.json')
            and usage['cpu_seconds'] == read(d/'EXECUTE_JOB_USAGE.json')['cpu_seconds']
            and check['replayed'] and check['files'] and check['files'] ==
            {f.name:filehash(f) for f in d.glob('cell-*.json')}, 'Invalid qualification')
    return d


def base():
    meta = read(readers.ROOT/'custody.json')
    require(host.machine() == meta['machine'], 'W only')
    p = w.STATE/'inspections'/meta['structure']['file']
    require(p.parent == w.STATE/'inspections' and filehash(p) == meta['structure']['hash'],
            'Source inspection identity')
    record = read(p)
    require(record['bound'] == filehash(w.completed('SOCIAL-bind')/'COMPLETE.json')
            and record['operator'] == filehash(Path(sources.__file__))
            and set(record['layouts']) == set(FOLD), 'Wrong edition')
    return record


def pins():
    src = base()
    files = [Path(obj.__file__) for obj in (gate,host,readers,sources,bind)]
    files += [*gate.protocol(), REPO/"tools/week17_wave.py", Path(__file__), DOC, TEST, w.DESIGN/'SOCIAL_1.md',
              w.DESIGN/'SOCIAL_READERS.md', w.DESIGN/'SIDE_GRAPH.md',
              w.DESIGN/'SEAMLESS_TIMING.md', w.DESIGN/'AMI_ROLES.md',
              w.DESIGN/'ICSI_CROSS_MEETING.md', *readers.inputs(readers.UNITS[0])]
    for u in SUPPORT:
        d = engineering(u)
        files.extend(d/f for f in ('COMPLETE.json','CHECKS.json','COST.json','RESULT.json'))
    for k,p in sources.source_files().items():
        require(filehash(p) == src['keys'][k], 'Archive changed')
        files.append(p)
    return files


def record(u, d, token, replay, solver, coverage, excluded):
    require(gate.audit(STUDY)['passed'], 'Calibration')
    src = base()
    require(coverage == src['layouts'], 'Layout or component drift')
    entrants = sorted({'AMI','ICSI-core','Seamless','CANDOR','iq2','switchboard','tennis'}
                      - set(excluded))
    require(len(entrants) < 4, 'Four sources possible. Require full outcome model.')
    proof = {k:filehash(engineering(k)/'COMPLETE.json') for k in SUPPORT}
    signature = digest([coverage, proof, sorted(excluded), entrants])
    detail = dict(unit=u, review=token, sources=src['keys'], audit=signature,
                  excluded=sorted(excluded), upper=entrants)
    if not replay:
        freeze(d/'cell-eligibility.json', detail)
    require(read(d/'cell-eligibility.json') == detail, 'Eligibility replay mismatch')
    primary = dict(lead=STUDY, solver=solver, status='unsupported', people=0, groups=0,
                   fold_hash=digest([coverage[k]['link_digest'] for k in FOLD]),
                   membership=signature, requirements=False, kind='closed')
    return dict(unit=u, sample=7, primary=primary,
                rows=[dict(sources_examined=7, upper_bound=len(entrants), minimum=4)],
                limit='Fewer than four sources can supply a controlled contrast in the bound editions. '
                      'No human estimate or observation count. Retain the protected position.')
