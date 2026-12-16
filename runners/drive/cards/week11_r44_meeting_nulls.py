"""
DESIGN CHECK (2026-12-16) · Round 44 historical controls.
Lessons read: sections 2–5, L73 and L132. Compare each frozen interval
with the absolute 95th percentile under broken alignment. A stable effect
can clear either boundary. Full inclusion is gone, overlap is inconclusive.
Changing the eligible roster or splitting a response vector can narrow the
reference and favour retention. Check exact support and replay before use.
"""

"""Reuse the original 200 pooled relabelings of nonnegative fractions.
The historical table has no sampling interval for its unadjusted fraction.
No re-decoding, speaker-level export, or substitution of the later adjusted
interval is needed to check this limit.
"""
import csv
from pathlib import Path
import numpy as np

from runners.stage14.common import read, filehash
from . import week11_topup_audit_lgh3 as prev
from .week11_r44_common import result, design_for, summary


def design(u, parent, verdict):
    prev.fixture()
    proof=read(prev.PUBLIC)
    path=prev.OLD/'verify/new_tables/context_shuffles.csv'
    terminal=prev.OLD/'COMPLETE.json'
    if filehash(terminal)!=proof['terminal'] or not read(terminal)['fresh_replay']:
        raise ValueError('Original context receipt changed')
    pins={path:proof['output_hashes']['new_tables/context_shuffles.csv'],terminal:proof['terminal']}
    for p in (prev.PUBLIC,Path(prev.__file__),Path(prev.context.__file__)):
        pins[p]=filehash(p)
    if not all(np.isclose(np.quantile(np.abs(x),.95),np.quantile(x,.95))
               for x in (np.linspace(0,1,200),np.zeros(200))):
        raise ValueError('A nonnegative fraction must have the same absolute quantile')
    return design_for('ICSI. Original context controls on the held-out recordings.',[parent],pins,cap=180,peak=1.)


def run(u,parent,d,verdict):
    prior=result(parent)
    table=prev.OLD/'verify/new_tables/context_shuffles.csv'
    with table.open(newline='') as f:
        rows=list(csv.DictReader(f))
    if len(rows)!=4:
        raise ValueError('Expected four original context facts')
    cells=[]
    for row,old in zip(rows,prior['panels'],strict=True):
        point,margin=float(row['fraction_explained']),float(row['shuffle_95'])
        if (int(row['fact'])!=old['fact'] or int(row['n'])!=prior['people']
                or not 0<=point<=1 or not 0<=margin<=1
                or (point,margin)!=(old['original'],old['original_shuffle95'])):
            raise ValueError('Historical context table does not match verified replay')
        cells.append(dict(name='Timing fact '+row['fact'],estimate=point,people=prior['people'],
                          observations=prior['observations'],interval=[None,None],margin=margin,
                          reading='could not say'))
    summary(d,u,historical_reference='ICSI Meeting Corpus, CC BY 4.0. Original held-out LGH3 laughter groups.',
            decision='could not say',copies=200,cells=cells,
            method='Reconciled all four archived fractions and thresholds against the independent replay. '
                   'The original operator reassigned the context across the held-out events 200 times. '
                   'Explained fractions are nonnegative, so the archived 95th percentile is the absolute margin.',
            reason='The historical table gives points and margins only. The interval rule cannot classify these points.',
            limit='Later intervals describe session-adjusted fractions. Applying them to the unadjusted historical fractions would change the quantity.')
