"""Source-sized null for the position-matched B2 comparison.

DESIGN CHECK (2026-12-15)
Lessons read: LESSONS on L73, L132, exposure and order-sensitive shuffles.
Gates, null/alternative/direction: the null preserves unequal option
frequencies. Under the alternative the gap exceeds the null band.
Failure direction: biased reference rates can inflate the absolute
contrast above its true size. Dealing all choices without preserving
the four margins pushes the chance threshold DOWN (false positive).
Permuting whole identities pushes it UP (false negative) because the
statistic is invariant to the names of otherwise intact respondents.
Verdict bands per arm, exhaustive: intervals strictly beyond the band
are kept, fully inside are gone, and other intervals cannot decide.
No respondent demographics, subgroup estimates or demographic splits.
"""
from itertools import groupby, zip_longest
from pathlib import Path
from tempfile import TemporaryDirectory
import gzip
import json
import sqlite3

import numpy as np
from runners.stage14.common import atomic, filehash, now, read
from . import week11_topup_audit_refusals as audit
from .week11_r44_common import design_for, result, summary


class Tally:
    """Keep only the four success totals from the audit's exact exposure draw."""
    def __init__(self, rng):
        self.rng = rng
        self.yes = np.zeros(4, dtype=np.int64)
        self.n = 0

    def hypergeometric(self, yes, no, size):
        value = self.rng.hypergeometric(yes, no, size)
        self.yes[self.n % 4] += value
        self.n += 1
        return value


def dealt(counts, totals, copies=200):
    counts = np.asarray(counts, dtype=np.int64)
    starts = np.r_[0, counts.cumsum()[:-1]]
    size = counts.sum()
    rng = np.random.default_rng(0)
    null = np.zeros(copies)
    for total, weight in zip(totals, [.5, .5, -.5, -.5], strict=True):
        if not 0 <= total <= size:
            raise ValueError('Impossible tally')
        column = np.arange(size) < total
        for i in range(copies):
            yes = np.add.reduceat(rng.permutation(column), starts)
            null[i] += weight * np.mean((yes == 0) | (yes == counts))
    return null


def design():
    spec = audit.design()
    pins = {p:filehash(p) for p in spec['inputs']}
    pins.update(spec['expected'])
    pins[Path(__file__)] = filehash(Path(__file__))
    # These are the original offered scenarios, never respondent attributes.
    if set(audit.moral.COLUMNS) != {'ResponseID','ExtendedSessionID','UserID','Intervention',
                                    'Saved','AttributeLevel','ScenarioType','ScenarioTypeStrict'}:
        raise ValueError('Unexpected choice projection')
    sample = [('a',8,1,kind,5,2,1) for kind in audit.moral.LEVELS]
    draw = Tally(np.random.default_rng(454))
    plain = audit.matched(sample,np.random.default_rng(454))
    matched = audit.matched(sample,draw)
    assert matched[1:] == plain[1:] and draw.n == 4
    assert matched[2] == sum(1 << j for j,v in enumerate(draw.yes) if v in (0,matched[1]))
    assert np.array_equal(dealt([3,4],[7,0,0,7],10),np.zeros(10))
    toy = dealt([3]*10,[30,0,15,15],30)
    assert np.ptp(toy)>0 and np.mean(toy)>.5
    return design_for(spec['source'],['TAUD-SL-B2-reader1','UNUL-SL-S6'],pins,cap=7000,peak=2.8)


def reconstruct(db, directory, ref):
    path = Path(read(audit.SOURCE/'PLAN.json')['inputs']['source']['path'])
    counts = Path(read(audit.ANALYSIS/'PLAN.json')['inputs']['source']['path'])
    census = read(audit.PUBLIC/'B2_SOURCE.json')['source']
    db.execute('PRAGMA journal_mode=OFF')
    db.execute('PRAGMA synchronous=OFF')
    db.execute('PRAGMA cache_size=-65536')
    db.execute('PRAGMA temp_store=FILE')
    db.execute(audit.CREATE)
    rows = 0
    for frame in audit.frames(path):
        audit.add_frame(db,frame)
        db.commit()
        rows += len(frame)
        if rows % 1000000 == 0:
            atomic(directory/'POSITION_PROGRESS.json',dict(at=now(),rows=rows))
    if rows != ref['source_rows'] or rows != census['rows']:
        raise ValueError('Incomplete traversal')
    grouped = groupby(audit.order_counts(db),key=lambda row:row[0])
    rng = np.random.default_rng(20261106)
    hist = np.zeros(16,dtype=np.int64)
    totals = np.zeros(4,dtype=np.int64)
    sizes = []
    eligible = pairs = bad = 0
    with gzip.open(counts,'rt',encoding='utf8') as stream:
        for batch,line in zip_longest(grouped,stream):
            if batch is None or line is None:
                raise ValueError('Incomplete fingerprint coverage')
            key,items = batch
            data = list(items)
            old = json.loads(line)
            if old['user'] != key:
                raise ValueError('Different fingerprint order')
            pairs += sum(row[4] for row in data)
            if not old['eligible']:
                continue
            eligible += 1
            tap = Tally(rng)
            original,n,mask,missing = audit.matched(data,tap)
            if tap.n % 4 or original.tolist() != [old['dimensions'][dim][:2] for dim in audit.DIMS]:
                raise ValueError('Exposure drift')
            bad += missing
            if n>=3:
                sizes.append(n)
                hist[mask] += 1
                totals += tap.yes
    if (eligible != ref['people'] or pairs != census['complete_valid_pairs'] or
            bad != ref['invalid_positions'] or len(sizes) != ref['matched'] or
            audit.moral.contrast(hist,len(sizes)) != ref['adjusted']):
        raise ValueError('Matched estimate or interval changed')
    return sizes,totals


def run(u,directory,verdict):
    ref = result('TAUD-SL-B2-reader1')
    with TemporaryDirectory(dir=directory,prefix='private-deal-') as work:
        db = sqlite3.connect(Path(work)/'choices.sqlite')
        try:
            db.execute("PRAGMA temp_store_directory='" + work.replace("'", "''") + "'")
            sizes,totals = reconstruct(db,directory,ref)
        finally:
            db.close()
    values = dealt(sizes,totals)
    margin = np.quantile(np.abs(values),.95)
    point = ref['adjusted']
    summary(directory,u,decision=verdict(*point['interval'],margin),
            cells=dict(people=len(sizes),copies=len(values),estimate=point['difference'],
                       interval=point['interval'],margin=margin,median=np.median(values)),
            limit='A browser fingerprint can represent several people. This control conditions on '
                  'the original exposure sample and response totals. It cannot recover elapsed time '
                  'or preserve associations among the four responses to a scenario.')
