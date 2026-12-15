"""Replay the OWN1 operator at fixed session choice count and encounter position.

DESIGN CHECK. Lessons sections 2–5. Under the null, exchanging complete
visitor traces can retain an apparent gain. Under the alternative, the own
trace improves held-back loss against both the crowd and a stranger in the
same exposure cell. The original margin, shuffle guard and nearest-even
dimension check apply. Retain every cell's support; fit each with at least
100 eligible visitors, the original verifier's floor. Visitors can enter
several cells. Do not pool their intervals or select cells by their gains.
The largest eligible cell is featured, with ties broken by count and position.
Elapsed duration is unavailable, so the full three-column audit is undecided.
"""
from array import array
from contextlib import closing
from itertools import groupby
from pathlib import Path
import sqlite3

import numpy as np

from runners.stage14.common import atomic, filehash, read
from . import week10_own1 as parent, week11_topup_own1_positions as binding
from . import week11_topup_taud as audits, week11_topup_worlds as worlds

UNIT = 'TAUD-W10-OWN1-all-heldback-b2'
PRIVATE = 'private-held-choice-positions.sqlite'
BOUND = audits.ROOT / binding.UNIT
GAINS = ('own_over_crowd', 'own_over_stranger')
FLOOR = 100


def design(unit):
    if unit != UNIT:
        raise ValueError(unit)
    terminal = read(BOUND / 'COMPLETE.json')
    if (not terminal['verified'] or terminal['unit'] != binding.UNIT
            or terminal['review_sha256'] != '83899f44fca1c5e50f2b97a42a75edc4e9bd15c084e9089060818e0a98690f62'):
        raise ValueError('Original position binding required')
    original = read(binding.PARENT / 'LOCAL_REVIEW.json')['pins']
    operator = parent.bundle.BASE / 'ops/op_own_choice.py'
    data = parent.DATA / 'source.sqlite'
    pins = {data: original[str(data)], operator: original[str(operator)],
            BOUND / 'LOCAL_REVIEW.json': terminal['review_sha256'],
            BOUND / 'COMPLETE.json': filehash(BOUND / 'COMPLETE.json'),
            **{BOUND / name: terminal['results'][name] for name in (PRIVATE, 'execute_SUMMARY.json')}}
    fixture()
    return dict(inputs=[*pins, Path(__file__), Path(binding.__file__), Path(parent.__file__),
                        Path(worlds.__file__), Path(__file__).with_name('week11_topup_audit_fit.py')],
                expected=pins, source=binding.SOURCE, peak=5, cap=7000,
                requires=[binding.UNIT], operations=['execute'])


def observations(db):
    # Each qualifying choice occurs once in both tables. Look up the original
    # response by its primary key after selecting the bound choice roster.
    return db.execute("""
        SELECT b.visit_choices,b.scenario_position,p.usr,p.rid,b.held_back,
               p.chosen,p.dim,p.levels,p.positive
          FROM positions b CROSS JOIN original.pairs p ON p.rid=b.rid
         WHERE b.scenario_position IS NOT NULL AND p.n=2 AND p.saved=1
           AND p.interventions=1 AND p.bad=0
         ORDER BY b.visit_choices,b.scenario_position,p.usr,p.rid
    """)


def panel(records):
    people, dims, choices, blocks = array('i'), bytearray(), bytearray(), bytearray()
    scored = total = 0
    for _, visitor in groupby(records, key=lambda r: r[2]):
        rows = list(visitor)
        total += len(rows)
        if {r[4] for r in rows} != {0, 1}:
            continue
        for _, _, _, _, held, action, dimension, levels, outcome in rows:
            entries = [(1, action)]
            if dimension in parent.DIMS and dimension != 'Intervention' and levels == 1:
                entries.append((parent.DIMS.index(dimension), outcome))
            for dim, value in entries:
                people.append(scored)
                dims.append(dim)
                choices.append(value)
                blocks.append(held)
        scored += 1
    vectors = tuple(np.frombuffer(buf, dtype) for buf, dtype in
                    zip((people, dims, choices, blocks), (np.int32, np.uint8, np.uint8, np.uint8)))
    return scored, total, vectors


def fit(cell, vectors, operator):
    people, dims, choices, blocks = vectors
    result = operator.run(*vectors, m=parent.MARGIN, seed=41, B=2000, n_shuffle=200)
    counts = result['counts']
    if counts['n_people'] != cell['people'] or counts['n_refused'] or counts['n_rows'] != len(people):
        raise ValueError('Exposure-cell support changed inside the original operator')
    trace = blocks == 0
    totals = np.bincount(dims[trace], minlength=4)
    ones = np.bincount(dims[trace], weights=choices[trace], minlength=4)
    supported = np.flatnonzero(totals)
    nearest = int(min(supported, key=lambda d: (abs(ones[d]/totals[d] - .5), d)))
    guard = next((row for row in result['by_dim'] if row['d'] == nearest), {})
    return dict(trace=counts['n_trace'], held=counts['n_heldout'],
                gains={k: result[k] for k in GAINS},
                verdicts={k: operator.verdict(result, k, m=parent.MARGIN)['verdict'] for k in parent.KINDS},
                shuffles={k: result['shuffles'][k] for k in parent.KINDS},
                guard_dimension=parent.DIMS[nearest], guard_people=guard.get('n_people', 0),
                guard_low=guard.get('ooc_lo'))


def fixture():
    rows = [(3, 1, 'a', 'a1', 0, 1, 'Fitness', 1, 0),
            (3, 1, 'a', 'a2', 1, 0, '', 0, 0),
            (3, 1, 'b', 'b1', 0, 1, '', 0, 0)]
    n, total, (people, dims, choices, blocks) = panel(rows)
    assert (n, total) == (1, 3) and list(people) == [0, 0, 0]
    assert list(dims) == [1, 3, 1] and list(choices) == [1, 0, 0] and list(blocks) == [0, 0, 1]
    return dict(choice_key_split_preserved=True, one_sided_visitor_omitted=True)


def run(unit, directory):
    if unit != UNIT:
        raise ValueError(unit)
    operator = parent.bundle.operator('own_choice')
    review = filehash(directory / 'LOCAL_REVIEW.json')
    checkpoint = directory / 'exposure-cells.json'
    saved = read(checkpoint) if checkpoint.exists() else dict(review=review, cells={})
    if saved['review'] != review:
        raise ValueError('Exposure-cell checkpoint belongs to a different review')
    source = read(BOUND / 'execute_SUMMARY.json')['cells']
    known = 0
    seen = set()
    with closing(sqlite3.connect((BOUND / PRIVATE).as_uri()+'?mode=ro&immutable=1', uri=True)) as db:
        db.execute('ATTACH DATABASE ? AS original', ((parent.DATA / 'source.sqlite').as_uri()+'?mode=ro&immutable=1',))
        db.execute('PRAGMA query_only=ON')
        db.execute('PRAGMA temp_store=FILE')
        for (count, position), records in groupby(observations(db), key=lambda r: r[:2]):
            key = f'{count}/{position}'
            people, choices, vectors = panel(records)
            cell = dict(count=count, position=position, people=people, choices=choices)
            seen.add(key)
            known += choices
            if key in saved['cells']:
                if any(saved['cells'][key].get(k) != v for k, v in cell.items()):
                    raise ValueError('Replayed exposure-cell support differs')
                continue
            if people >= FLOOR:
                cell.update(fit(cell, vectors, operator))
            saved['cells'][key] = cell
            atomic(checkpoint, saved)
    if known != source['positions_known'] or seen != set(saved['cells']):
        raise ValueError('Matched exposure census differs from authenticated binding')
    fitted = sorted((c for c in saved['cells'].values() if 'gains' in c),
                    key=lambda c: (-c['people'], c['count'], c['position']))
    worlds.summary(directory, unit, label=parent.LABEL, reading='could not say', source_counts=source,
                   assessed=fitted, cells=len(seen), below_floor=len(seen)-len(fitted),
                   local_files={checkpoint.name: filehash(checkpoint)})
