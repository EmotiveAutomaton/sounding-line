"""R3 replay on the previously accepted, marked-only ballot population.
DESIGN CHECK (2026-12-28)

Lessons read in LESSONS sections 2 to 5 and CONTROLS sections 1 and 6.
The five accepted DERIVE-2 vote jobs used the retained-mark questionnaire
with ten control banks. The original reserve grid used the earlier full-row
reader. It treated a missing mark as a structural hold. Preserve each
disagreement and charge in the original block. Recover only those five
units under numbered reservations with the exact operator authenticated
by the accepted parent. Keep the original R3 code, other units, source
files, thresholds, assignments and release holds unchanged.

Gates, null/alternative/direction: the null is an identical retained population,
control fingerprints, group support and numerical answer across implementations.
Under the alternative an omitted mark or a change in scope moves support or
intervals in either direction. The gate prevents false agreement by exclusion.
Check both source operator pins, identity, support, folds, seeds, all 25
independent probability calls and the full sealed result including both
cluster intervals. Retain the original numerical tolerance. Only the run
token and its redundant digest may differ.

Verdict bands per arm, exhaustive: wrong identity, missing charges or changed
inputs stop admission. A mismatch blocks the joint review. A full replay
admits only the registered join. No new estimates, hypotheses or release.
"""
from pathlib import Path
from tempfile import TemporaryDirectory
from runners.stage14.common import freeze, read, filehash, REPO
from ..week15 import digest, require
from .. import week17 as w, week17_r3 as r, week17_source_join as fixed

UNITS = [u for u, v in r.FITS.items() if v in fixed.GRID]
DESIGN = w.DESIGN / 'R3_VOTE_RECOVERY.md'


def source(u):
    require(u in UNITS and fixed.short.parent is r.replay.board.ballot.short,
            'Ballot backend not connected')
    unit = r.FITS[u]
    p = r.replay.parent(unit)
    rec = read(p/'RESERVATION.json')['review']
    path = w.STATE/'reviews'/rec['review']
    require(rec['unit'] == unit and rec['attempt'] == p.name and
            filehash(path) == rec['hash'] == read(p/'COMPLETE.json')['review'],
            'Ballot review identity')
    pins = read(path)['pins']
    for module in (fixed, fixed.short):
        f = Path(module.__file__).resolve()
        require(pins.get(str(f)) == filehash(f), 'Parent population changed')
    require(read(p/'cell-votes.json')['review'] == rec['hash'], 'Parent token')
    return unit, p, path


def inputs(u):
    unit, src, path = source(u)
    return r.inputs(u) + fixed.inputs(unit) + [
        DESIGN, REPO/'tools/week17_recover.py', Path(fixed.__file__), Path(fixed.short.__file__),
        src/'cell-votes.json', path, *[w.RAW/u/name for name in
        ('FAILED.json','COST.json','EXECUTE_JOB_USAGE.json','RESERVATION.json')]]


def fixture(u):
    base = r.fixture(u)
    probe = fixed.fixture(r.FITS[u])
    require(probe['draws'] == 2000 and not r.replay.agree({'eligible': 1}, {'eligible': 2})
            and not r.replay.agree([0.25], [0.251]), 'Insufficient discrimination')
    return dict(base, retained=probe)


def assemble(u, d, token, replay=False):
    unit, src, _ = source(u)
    prev = src/'cell-votes.json'
    if not replay:
        r.joint_inputs()
        with TemporaryDirectory(dir=d) as tmp:
            with r.replay.backend() as hits:
                fixed.assemble(unit, Path(tmp), token)
            new = read(Path(tmp)/prev.name)
        old = read(prev)
        require(hits['ballots'] == 25 and new['review'] == token and
                old['unit'] == new['unit'] == unit, 'Independent ballot replay')
        require(all(z['sha'] == digest(z['data']) and 'eligible' in z['data']
                    for z in (old, new)), 'Payload seals and support')
        def body(z):
            return {k:v for k,v in z.items() if k not in {'sha','review','token'}}
        require(r.replay.agree(body(old), body(new)), 'Second numerical replay disagrees')
        data = dict(unit=unit, parent=filehash(prev), compared=True, operations=hits, release=False)
        freeze(d/'cell-proof.json', dict(unit=u, token=token, data=data, checksum=digest(data)))
    proof = read(d/'cell-proof.json')['data']
    require(proof['parent'] == filehash(prev) and proof['compared'] and proof['unit'] == unit
            and proof['operations']['ballots'] == 25, 'Changed ballot proof')
    return r.assemble(u, d, token, True)
