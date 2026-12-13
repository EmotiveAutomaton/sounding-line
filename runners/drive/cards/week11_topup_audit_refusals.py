"""Audit B2 with equal exposure at the same scenario position and visit size.

The source provides a decision count per visit and scenario positions. It has
no elapsed-time field. No result here can settle the full session-duration
audit. Choices about the offered scenarios remain distinct from respondent
demographics. Only aggregate numbers leave the measured job.
"""
from collections import defaultdict
from itertools import groupby, zip_longest
from pathlib import Path
from tempfile import TemporaryDirectory
import csv
import gzip
import io
import json
import sqlite3
import tarfile

import numpy as np
import pandas as pd

from runners.stage14.common import atomic, now, read
from runners.theory_days import moral
from . import week11_topup_audit_fit as router, week11_topup_taud as audit
from . import week11_topup_worlds as worlds

BASE = audit.ROOT.parent / 'theory-days-20261106'
SOURCE = BASE/'B2-source'
ANALYSIS = BASE/'B2-analysis'
PUBLIC = audit.STAGE/'THEORY_DAYS'
DIMS = ('Species', 'Intervention', 'Gender', 'Fitness')
GOOD = 'n=2 AND saved=1 AND interventions=1 AND bad=0'
CREATE = """CREATE TABLE pairs(rid TEXT PRIMARY KEY,usr TEXT,session TEXT,n INTEGER,
    saved INTEGER,interventions INTEGER,chosen INTEGER,levels INTEGER,bad INTEGER,
    dim TEXT,positive INTEGER,first_pos INTEGER,last_pos INTEGER) WITHOUT ROWID"""
UPSERT = moral.UPSERT.replace('VALUES(?,?,?,?,?,?,?,?,?,?,?)', 'VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?)') + """,
    first_pos=min(pairs.first_pos,excluded.first_pos),
    last_pos=max(pairs.last_pos,excluded.last_pos)"""


def add_frame(db, frame):
    pos = pd.to_numeric(frame.ScenarioOrder, errors='coerce')
    clean = pos.where(pos.ge(0) & pos.lt(2**31) & pos.eq(np.floor(pos)), -1).fillna(-1).astype('int64')
    db.executemany(UPSERT, (row + (int(p), int(p)) for row, p in zip(moral.rows(frame), clean, strict=True)))


def order_counts(db):
    db.execute(f'CREATE TABLE sizes AS SELECT usr,session,count(*) AS length FROM pairs WHERE {GOOD} GROUP BY usr,session')
    db.execute('CREATE UNIQUE INDEX session_key ON sizes(usr,session)')
    # Keep the discordant/missing positions in the replay census but exclude
    # them from position matching. Each valid decision also supplies Intervention.
    db.execute(f"""CREATE TABLE strata AS SELECT p.usr,s.length,
        CASE WHEN first_pos=last_pos THEN first_pos ELSE -1 END AS pos,
        CASE WHEN levels=1 THEN dim ELSE '' END AS dim,
        count(*) AS n,sum(positive) AS yes,sum(chosen) AS intervened
        FROM pairs p JOIN sizes s ON p.usr=s.usr AND p.session=s.session
        WHERE {GOOD} GROUP BY 1,2,3,4""")
    return db.execute('SELECT usr,length,pos,dim,n,yes,intervened FROM strata ORDER BY usr,length,pos,dim')


def matched(records, rng):
    total = np.zeros((4, 2), dtype=np.int64)
    cells = defaultdict(lambda: np.zeros((4, 2), dtype=np.int64))
    bad_positions = 0
    for _, length, pos, dim, n, yes, intervention in records:
        count = np.array([n, intervention])
        total[1] += count
        if pos >= 0:
            cells[length, pos][1] += count
        else:
            bad_positions += n
        if dim in moral.LEVELS:
            j = DIMS.index(dim)
            total[j] += [n, yes]
            if pos >= 0:
                cells[length, pos][j] += [n, yes]
    chosen = np.zeros(4, dtype=np.int64)
    exposure = 0
    for bucket in cells.values():
        k = int(bucket[:, 0].min())
        if k:
            exposure += k
            for j, (n, yes) in enumerate(bucket):
                chosen[j] += rng.hypergeometric(yes, n-yes, k)
    mask = sum((1 << j) for j, value in enumerate(chosen) if value in (0, exposure))
    return total, exposure, mask, bad_positions


def frames(archive):
    # pandas checks seekability even when consuming the member in chunks.
    with tarfile.open(archive, 'r:gz') as container:
        member = next(iter(container))
        if not member.isfile() or not member.name.lower().endswith('.csv'):
            raise ValueError('Expected the original CSV')
        with container.extractfile(member) as stream:
            header = next(csv.reader([stream.readline().decode('utf-8-sig')]))
            if any('time' in col.lower() or 'date' in col.lower() for col in header):
                raise ValueError('An elapsed-clock candidate requires a new source review')
            yield from pd.read_csv(stream, names=header, usecols=[*moral.COLUMNS,'ScenarioOrder'],
                                   keep_default_na=False, dtype=str, chunksize=100000)


def fixture():
    db = sqlite3.connect(':memory:')
    try:
        db.execute(CREATE)
        frame = pd.DataFrame([['r','s','v','0','1','Pets','Species','Species',1],
                              ['r','s','v','1','0','Humans','Species','Species',2]],
                             columns=[*moral.COLUMNS,'ScenarioOrder'])
        with TemporaryDirectory() as tmp:
            path = Path(tmp)/'fixture.tar.gz'
            contents = frame.to_csv(index=False).encode()
            with tarfile.open(path, 'w:gz') as archive:
                member = tarfile.TarInfo('fixture.csv')
                member.size = len(contents)
                archive.addfile(member, io.BytesIO(contents))
            projected, = frames(path)
            add_frame(db, projected)
        rows = list(order_counts(db))
        assert rows == [('v',1,-1,'Species',1,0,1)]
    finally:
        db.close()
    rows = [('v',13,3,'Species',6,6,3),('v',13,3,'Gender',6,3,3),('v',13,3,'Fitness',6,3,3)]
    total, k, mask, bad = matched(rows, np.random.default_rng(43))
    assert k == 6 and mask & 1 and not mask & 12 and bad == 0 and total[1].tolist() == [18,9]
    for different in [('v',12,3,'Species',6,6,3),('v',13,1,'Species',6,6,3)]:
        assert matched([different,*rows[1:]], np.random.default_rng(43))[1] == 0


def design():
    fixture()
    expected = {}
    for directory, record in ((SOURCE,'B2_SOURCE.json'),(ANALYSIS,'B2_REFUSALS.json')):
        public = read(PUBLIC/record)
        expected[directory/'PLAN.json'] = public['plan_sha256']
        expected[directory/'COMPLETE.json'] = public['complete_sha256']
        source = read(directory/'PLAN.json')['inputs']['source']
        expected[Path(source['path'])] = source['sha256']
    model = Path(moral.__file__)
    expected[model] = read(SOURCE/'PLAN.json')['pins'][str(model)]
    return dict(source='Moral Machine complete choice archive and original verified B2 fingerprint counts',
                peak=1.25, cap=7000, operations=['execute'], requires=['TAUD-class'],
                inputs=[Path(__file__),Path(router.__file__),Path(worlds.__file__),
                        PUBLIC/'B2_SOURCE.json',PUBLIC/'B2_REFUSALS.json',*expected], expected=expected)


def run(unit, directory):
    archive = Path(read(SOURCE/'PLAN.json')['inputs']['source']['path'])
    counts = Path(read(ANALYSIS/'PLAN.json')['inputs']['source']['path'])
    prior = read(PUBLIC/'B2_REFUSALS.json')['result']
    if moral.analyze(counts) != prior:
        raise ValueError('Original equal-exposure estimate or confidence limits differ')
    census = read(PUBLIC/'B2_SOURCE.json')['source']
    total_rows = 0
    with TemporaryDirectory(dir=directory, prefix='private-position-') as work:
        db = sqlite3.connect(Path(work)/'pairs.sqlite')
        try:
            db.execute('PRAGMA journal_mode=OFF')
            db.execute('PRAGMA synchronous=OFF')
            db.execute('PRAGMA cache_size=-65536')
            db.execute('PRAGMA temp_store=FILE')
            db.execute("PRAGMA temp_store_directory='" + work.replace("'", "''") + "'")
            db.execute(CREATE)
            for frame in frames(archive):
                add_frame(db,frame)
                db.commit()
                total_rows += len(frame)
                if total_rows % 1000000 == 0:
                    atomic(directory/'POSITION_PROGRESS.json',dict(at=now(),rows=total_rows))
            if total_rows != census['rows']:
                raise ValueError('Incomplete source traversal')
            grouped = groupby(order_counts(db), key=lambda row: row[0])
            hist = np.zeros(16,dtype=np.int64)
            old_n = pairs = invalid_position = 0
            rng = np.random.default_rng(20261106)
            with gzip.open(counts,'rt',encoding='utf8') as f:
                for indexed, line in zip_longest(grouped, f):
                    if indexed is None or line is None:
                        raise ValueError('Fingerprint coverage differs')
                    user, records = indexed
                    old = json.loads(line)
                    data = list(records)
                    pairs += sum(row[4] for row in data)
                    if user != old['user']:
                        raise ValueError('Source fingerprint ordering differs')
                    if not old['eligible']:
                        continue
                    old_n += 1
                    total, exposure, mask, excluded = matched(data,rng)
                    expected = [old['dimensions'][dim][:2] for dim in DIMS]
                    if total.tolist() != expected:
                        raise ValueError('Original decision counts or choices differ')
                    invalid_position += excluded
                    if exposure >= 3:
                        hist[mask] += 1
            if old_n != prior['common_fingerprints'] or pairs != census['complete_valid_pairs']:
                raise ValueError('Original returning cohort or complete decisions differ')
        finally:
            db.close()
    n = int(hist.sum())
    adjusted = moral.contrast(hist,n) if n >= 1000 else None
    worlds.summary(directory,unit,original=prior['primary'],people=old_n,matched=n,
                   unsupported=old_n-n, adjusted=adjusted,invalid_positions=invalid_position,
                   source_rows=total_rows,reading='could not say',world='No made world for this position- and visit-size-matched contrast.',
                   limit='A browser fingerprint can represent more than one person. The release records position and number of decisions but no elapsed visit time. The position-matched comparison describes only fingerprints with sufficient common exposure.')
