"""Columbia GAT1 replay and adjustment for order and session exposure.

DESIGN CHECK (2026-12-14). Lessons read: LESSONS sections 2, 3 and 5.
Gates, null/alternative/direction: under the null the product needs no separate
coefficient once recorded position and count are held. Under the alternative its
coefficient stays positive.
Failure direction: removing a clock that increases with the product can inflate
the product coefficient under the null. Duplicating a count can hide a true effect.
The constructed checks cover both a
redundant control and a control exactly aliasing the target.
Verdict bands per arm, exhaustive: report the original and adjusted estimates
and intervals. Missing clocks and an uncalibrated source-sized comparison leave
the full elapsed-time audit undecided, whatever the measured-control result.
"""
import csv
import hashlib
import io
from pathlib import Path
from zipfile import ZipFile

import numpy as np
import pandas as pd
from scipy.special import expit, logit

from runners.stage14.common import atomic, now, read
from . import week7_gat2, week7_phase1_operators as original, week11_income_gear as gear

UNIT = 'TAUD-GAT1-bind-fit'
SOURCE = 'Columbia Speed Dating Experiment, original keyed CSV and accompanying data key'
OLD = gear.ROOT.parent / 'drive-week7-20261122/GAT1-Columbia-keyed-dictionary-repair-20261124'
RATINGS = ['attr', 'amb', 'intel', 'shar']
COLUMNS = ['iid', 'wave', 'order', 'round', 'dec', *RATINGS]
CONTROLS = ['date order', 'logged encounters per rater', 'nominal minutes at four minutes per round']


def archive():
    root = Path(read(gear.REPO / '.agent-state/data_collection_root.json')['root'])
    return root / 'incoming/speed-dating-columbia-keyed/speed-dating-experiment-v1.zip'


def verify_dictionary():
    with ZipFile(archive()) as z:
        raw = z.read('Speed Dating Data Key.doc')
        key = ' '.join(raw.decode('latin1').replace(chr(7), ' ').lower().split())
        if hashlib.sha256(raw).hexdigest() != read(OLD/'LOCAL_REVIEW.json')['key_sha256']:
            raise ValueError('Historical data key changed')
        for phrase in ('number of people that met in wave', 'number of date that night when met partner',
                       'four minutes is', '1=yes 0=no', '1=awful, 10=great'):
            if phrase not in key:
                raise ValueError('Missing historical binding: ' + phrase)
        with z.open('Speed Dating Data.csv') as f:
            header = next(csv.reader(io.TextIOWrapper(f, encoding='cp1252')))
        if len(header) != len(set(header)) or not set(COLUMNS) <= set(header):
            raise ValueError('Ambiguous or missing dating column')


def pins(unit):
    if unit != UNIT:
        raise ValueError(unit)
    verify_dictionary()
    return {
        archive(): '9b5e059a8ed6d4c54fabf369fb4dfa8b6e9b21dab7705b6c1c6ee86503ba87cf',
        OLD/'LOCAL_REVIEW.json': '301346e45815e95d7688723123291967949b40df9e6e7b4901ad0af910040425',
        OLD/'COMPLETE.json': 'c8d244dc648e2a4cee2cd3a177beb99649316038e4e24ed4e2e8abbf48c3271b',
        OLD/'verify_INTERNAL.json': read(OLD/'COMPLETE.json')['verified_result'],
        Path(original.__file__): '78d57e4289fa5a841939bd4945e627d483db40bd948af80392b0396dbf97c23c',
        Path(week7_gat2.__file__): read(gear.ROOT.parent/'drive-week7-20261122/GAT2-Columbia-relative-mean-20261124/RESERVATION.json')['pins'][str(Path(week7_gat2.__file__))],
    }


def original_design(ids, y, reason, gate):
    n = np.bincount(ids)
    r = reason - (np.bincount(ids, weights=reason) / n)[ids]
    g = gate - (np.bincount(ids, weights=gate) / n)[ids]
    tendency = logit((np.bincount(ids, weights=y)[ids] - y + .5) / n[ids])
    return np.column_stack((np.ones(len(y)), r, g, r*g, tendency, r*r, g*g))


def augment(x, controls):
    # Establish the nuisance span first. An order column equal to the product
    # makes the product unidentified, even if dropping order would allow a fit.
    nuisance = np.delete(x, 3, axis=1)
    kept = []
    for j, col in enumerate(controls.T):
        centered = col - col.mean()
        scale = centered.std()
        if not scale:
            continue
        candidate = np.column_stack((nuisance, centered / scale))
        if np.linalg.matrix_rank(candidate) > nuisance.shape[1]:
            kept.append(j)
            nuisance = candidate
    z = np.column_stack((x, nuisance[:,x.shape[1]-1:]))
    return (z if np.linalg.matrix_rank(z) == z.shape[1] else None), kept


def fixture():
    rng = np.random.default_rng(86247)
    ids = np.repeat(np.arange(100), 15)
    r, g = rng.normal(size=(2, len(ids)))
    order = np.tile(np.arange(15), 100)
    y = (rng.random(len(ids)) < expit(r + .7*g + .9*r*g)).astype(float)
    x = original_design(ids, y, r, g)
    z, kept = augment(x, np.column_stack((order, order*4, np.ones(len(ids)))))
    weights = rng.multinomial(100, np.full(100, .01))
    baseline = week7_gat2.slope(x, y, weights[ids])
    if not np.isclose(baseline, original.choice_product(ids, y, r, g, weights=weights)):
        raise ValueError('Whole-rater weighted replay differs from the registered operator')
    if kept != [0] or week7_gat2.slope(z, y, weights[ids]) <= 0:
        raise ValueError('Planted product or redundant duration fixture failed')
    if augment(x, x[:,3:4])[0] is not None:
        raise ValueError('A fully position-determined product must be unidentified')
    return {'registered_weighted_fit': True, 'planted_product': True,
            'redundant_exposure': True, 'unidentified_product': True}


def bind(unit, directory):
    if unit != UNIT:
        raise ValueError(unit)
    verify_dictionary()
    with ZipFile(archive()) as z, z.open('Speed Dating Data.csv') as source:
        frame = pd.read_csv(source, encoding='cp1252', usecols=COLUMNS).apply(pd.to_numeric, errors='raise')
    if frame.iid.isna().any() or frame.wave.isna().any() or frame.groupby('iid').wave.nunique().max() != 1:
        raise ValueError('Unbound rater or wave')
    frame['logged_count'] = frame.groupby('iid').iid.transform('size')
    complete = frame.dec.isin([0,1]) & frame[RATINGS].ge(1).all(axis=1) & frame[RATINGS].le(10).all(axis=1)
    f = frame.loc[complete]
    f = f.loc[f.groupby('iid').iid.transform('size') >= 2]
    ids = pd.factorize(f.iid, sort=True)[0]
    y = f.dec.to_numpy(float)
    x = original_design(ids, y, f[RATINGS[:3]].mean(axis=1).to_numpy(), f.shar.to_numpy(float))
    count = int(ids.max()) + 1
    historical = read(OLD/'verify_INTERNAL.json')
    if (len(frame),int(complete.sum()),len(f),count) != tuple(
            historical[k] for k in ('total_rows','complete_rating_decision','analysed_rows','raters')):
        raise ValueError('Historical cohort differs')
    controls = np.column_stack((f.order, f.logged_count, 4*f['round'])).astype(float)
    observed = np.isfinite(controls).all(axis=1) & (controls>0).all(axis=1)
    adjusted, kept = augment(x, controls) if observed.all() else (None, [])
    points = [week7_gat2.slope(a, y, np.ones(len(y))) if a is not None else None for a in (x,adjusted)]
    rng = np.random.default_rng(2026112401)
    draws = [[], []]
    for i in range(2000):
        weights = rng.multinomial(count, np.full(count, 1/count))[ids]
        for j, a in enumerate((x, adjusted)):
            if points[j] is not None:
                value = week7_gat2.slope(a, y, weights)
                if value is not None:
                    draws[j].append(value)
        if (i+1) % 100 == 0:
            atomic(directory/'DRAWS.json', dict(at=now(), completed=i+1, requested=2000))
    panels = [dict(estimate=point, valid_draws=len(values),
                   interval=np.quantile(values,[.025,.975]).tolist() if len(values)==2000 else None)
              for point, values in zip(points, draws)]
    if (panels[0]['interval'] is None or not np.allclose([points[0],*panels[0]['interval']],
            [historical['point'],*historical['interval']], rtol=0, atol=1e-9)):
        raise ValueError('Historical product or whole-rater interval differs')
    return dict(decision='could not say', cells=dict(original=panels[0], adjusted=panels[1]),
                raters=count, encounters=len(f), missing_controls=int((~observed).sum()),
                controls=CONTROLS, independent_controls=[CONTROLS[j] for j in kept])
