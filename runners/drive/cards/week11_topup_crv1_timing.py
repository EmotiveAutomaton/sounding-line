"""Adjusted infant-minus-adult timing for paired picture-book readings.

DESIGN CHECK (2026-12-14). Lessons read: LESSONS sections 2, 3 and 5.
Under the null, block order alone can produce a raw difference. Counterbalancing
should recover zero for that difference after adjustment. Under the alternative,
an added register effect should survive. Unequal numbers of visits can inflate
the influence of one parent. Give each parent equal total weight in every fit.
A constant nonzero order contrast absorbs the intercept and forbids an estimate.
Verdict bands per arm, exhaustive: an interval above zero, below zero, or covering zero;
missing required support leaves the adjustment undecided. These fixtures qualify
the operator. A separate source check must qualify the recorded covariates.
"""
from collections import defaultdict
import csv
import math
from pathlib import Path

import numpy as np

from . import week7_crv1_timing as original
from . import week11_income_gear as gear
from runners.stage14.common import read

UNIT = 'TAUD-CRV1-timing-bind-fit'
SOURCE = 'Rosslund et al. 2024, OSF mbuzs v1, paired picture-book readings'
OLD = gear.ROOT.parent / 'drive-week7-20261122/CRV1-Rosslund-timing-20261126'


def archive():
    return Path(read(gear.REPO / '.agent-state/data_collection_root.json')['root'])


def pins(unit):
    if unit != UNIT:
        raise ValueError(unit)
    source = archive() / 'open/rosslund-infant-directed-speech-2024'
    handoff = archive() / '_handoffs/repo-requests/DC-20261214-TAUD-CRV1-TIMING'
    historical = read(OLD / 'RESERVATION.json')['pins']
    return {
        OLD / 'RESERVATION.json': 'fe73d6e1003aad445c46f4d9083776a147e6e3754531e905c92f96056166a911',
        OLD / 'COMPLETE.json': '318c0a9c7a522ecf1df3a6eccdc2ac22926821d0298ce24e6ae892ebb2e82658',
        OLD / 'verify_INTERNAL.json': read(OLD / 'COMPLETE.json')['result_sha256'],
        handoff / 'RETURN.md': '583d4943b62719b11477c7d373f511fe9035079eaf04a75575c307981e92afd2',
        handoff / 'DELIVERY.json': '0b35e5173fa6946ee8f1da58ee59200937e747c626b6675052ad17319938f2be',
        **{Path(p): h for p, h in historical.items() if Path(p).is_relative_to(source) or Path(p) == Path(original.__file__)},
    }


def first_register(code, register):
    if code.casefold() in ('', 'na', 'nan'):
        return None
    sequences = {'ADS_IDS': 'ADS', 'IDS_ADS': 'IDS'}
    if code not in sequences:
        raise ValueError('Unregistered reading order')
    return sequences[code]


def spans_from_phrases(path):
    bounds = {}
    invalid = set()
    with path.open(encoding='utf-8-sig', newline='') as stream:
        for row in csv.DictReader(stream):
            key = ((row['id_parent'].strip(), row['session'].strip()), row['register'].strip().upper())
            try:
                start, end, duration = (float(row[k]) for k in ('phrase_onset', 'phrase_offset', 'duration_ms'))
            except (TypeError, ValueError):
                invalid.add(key)
                continue
            if not all(map(math.isfinite, (start, end, duration))) or duration <= 0 or end <= start:
                invalid.add(key)
                continue
            if abs(end - start - duration) > 1.100001:
                raise ValueError('Phrase time units or endpoints differ from the qualified mapping')
            lo, hi = bounds.get(key, (start, end))
            bounds[key] = (min(start, lo), max(end, hi))
    return {key: hi - lo for key, (lo, hi) in bounds.items() if key not in invalid}


def bind(unit, directory):
    if unit != UNIT:
        raise ValueError(unit)
    raw = archive() / 'open/rosslund-infant-directed-speech-2024/raw'
    phrases = raw / 'pitch_pitch_range_articulation_rate.csv'
    spans = spans_from_phrases(phrases)
    expected = read(OLD / 'verify_INTERNAL.json')
    panels = {}
    for measure, path in [('vowel_ms', raw / 'vowel_duration.csv'), ('syllables_per_phonation_second', phrases)]:
        replay = checked_replay(path, measure, expected[measure])
        parents, values, controls, missing = paired_table(path, measure, first_register, spans)
        if len(values) + sum(missing.values()) != replay['paired_sessions']:
            raise ValueError('Adjusted paired visits do not reconcile to the historical sample')
        adjusted = fit(parents, values, controls) if parents else dict(
            estimate=None, interval=None, people=0, paired_sessions=0, valid_draws=0, requested_draws=2000)
        panels[measure] = dict(original=replay, adjusted=adjusted, exclusions=missing)
    return dict(decision='could not say', cells=panels,
                limit='Actual full block duration and number of attempts are unavailable. '
                      'The recorded passage span covers the first to last annotated phrase. '
                      'The observed count covers timing measurements, and the two blocks were elicited separately.')


def paired_table(path, measure, first_reading, passage_spans=None):
    """Use only registered columns. first_reading decodes provider order metadata."""
    vowel = measure == 'vowel_ms'
    if not vowel and measure != 'syllables_per_phonation_second':
        raise ValueError(measure)
    fields = {'vowel_dur'} if vowel else {'phonation_time_ms', 'n_syllables'}
    observations = defaultdict(list)
    orders = defaultdict(set)
    with path.open(encoding='utf-8-sig', newline='') as stream:
        reader = csv.DictReader(stream)
        if not (fields | {'id_parent', 'session', 'register', 'rec_order'}) <= set(reader.fieldnames or []):
            raise ValueError('Missing historical timing or design field')
        for row in reader:
            parent, visit, register = [row[k].strip() for k in ('id_parent', 'session', 'register')]
            if any(value.casefold() in ('', 'na', 'nan') for value in (parent, visit, register)):
                continue
            register = register.upper()
            if register not in ('IDS', 'ADS'):
                raise ValueError('Unexpected reading register')
            try:
                length = float(row['vowel_dur' if vowel else 'phonation_time_ms'])
                count = 0.0 if vowel else float(row['n_syllables'])
            except (TypeError, ValueError):
                continue
            if not math.isfinite(length) or length <= 0 or not count.is_integer() or count < 0:
                continue
            key = (parent, visit)
            orders[key].add(first_reading(row['rec_order'].strip(), register))
            observations[key, register].append(length if vowel else 1000 * count / length)
    parents, differences, controls = [], [], []
    excluded = dict(missing_order=0, missing_span=0)
    for key in sorted(orders):
        infant, adult = [observations.get((key, r)) for r in ('IDS', 'ADS')]
        if not infant or not adult:
            continue
        known = orders[key] - {None}
        if len(known) > 1:
            raise ValueError('Conflicting reading orders in one paired visit')
        if None in orders[key] or not known:
            excluded['missing_order'] += 1
            continue
        spans = None
        if passage_spans is not None:
            spans = [passage_spans.get((key, r)) for r in ('IDS', 'ADS')]
            if None in spans:
                excluded['missing_span'] += 1
                continue
        value, covariates = session_contrast(np.mean(infant), np.mean(adult), next(iter(known)),
                                             (len(infant), len(adult)), spans)
        parents.append(key[0])
        differences.append(value)
        controls.append(covariates)
    return parents, differences, controls, excluded


def checked_replay(path, measure, expected):
    replay = original.summarize(path, measure)
    for key, value in expected.items():
        if key in ('mean', 'interval') and value is not None:
            if not np.allclose(replay[key], value, rtol=0, atol=1e-10):
                raise ValueError('Historical point or parent interval changed for ' + measure)
        elif replay[key] != value:
            raise ValueError('Historical row accounting changed for ' + measure)
    return replay


def session_contrast(infant_mean, adult_mean, first_register, observed_counts, spans=None):
    """Difference at a visit, with order, item count and optional passage span."""
    if first_register not in ('IDS', 'ADS'):
        raise ValueError('The first reading must bind to a documented register')
    counts = np.asarray(observed_counts, dtype=float)
    if counts.shape != (2,) or not np.all(np.isfinite(counts) & (counts > 0) & (counts == np.floor(counts))):
        raise ValueError('Expected two positive observed item counts in IDS, ADS order')
    controls = [-1.0 if first_register == 'IDS' else 1.0, np.log(counts[0]) - np.log(counts[1])]
    if spans is not None:
        passage = np.asarray(spans, dtype=float)
        if passage.shape != (2,) or not np.all(np.isfinite(passage) & (passage > 0)):
            raise ValueError('Both annotated passage spans must be finite and positive')
        controls.append(np.log(passage[0]) - np.log(passage[1]))
    difference = float(infant_mean) - float(adult_mean)
    if not np.isfinite(difference):
        raise ValueError('Expected two finite register means')
    return difference, controls


def fit(parents, differences, controls, *, draws=2000, seed=20261125):
    """Register contrast at equal exposure. Resample whole parents with all visits."""
    labels, index, visits = np.unique(parents, return_inverse=True, return_counts=True)
    y = np.asarray(differences, dtype=float)
    x = np.asarray(controls, dtype=float)
    if y.shape != (len(index),) or x.ndim != 2 or x.shape[0] != len(y) or not len(y):
        raise ValueError('One contrast and one control vector are required per paired visit')
    if not np.isfinite(y).all() or not np.isfinite(x).all():
        raise ValueError('A missing control needs a counted source disposition')

    def estimate(frequencies):
        w = np.sqrt(frequencies[index] / visits[index])
        keep = w > 0
        nuisance = x[keep] * w[keep, None]
        constant = w[keep]
        # Work in the actual nuisance span, including duplicate or zero columns.
        # The residual of the intercept is zero when order aliases the contrast.
        proj = np.linalg.lstsq(nuisance, constant, rcond=None)[0]
        residual = constant - nuisance @ proj
        denominator = residual @ residual
        if denominator <= 1e-20 * (constant @ constant):
            return None
        return float(residual @ (y[keep] * constant) / denominator)

    point = estimate(np.ones(len(labels)))
    result = dict(people=len(labels), paired_sessions=len(y), estimate=point,
                  interval=None, valid_draws=0, requested_draws=draws)
    if point is None or len(labels) < 20:
        return result
    rng = np.random.default_rng(seed)
    samples = []
    for _ in range(draws):
        selected = rng.integers(len(labels), size=len(labels))
        value = estimate(np.bincount(selected, minlength=len(labels)))
        if value is not None:
            samples.append(value)
    result['valid_draws'] = len(samples)
    if len(samples) == draws and samples:
        result['interval'] = np.percentile(samples, [2.5, 97.5]).tolist()
    return result


def fixture():
    people, rows = [], []
    for person in range(32):
        for visit in range(1 + person % 3):
            first = 'IDS' if person % 2 == 0 else 'ADS'
            counts = [10 + visit, 12 + person % 5]
            _, controls = session_contrast(0, 0, first, counts)
            y = 4 * controls[0] + 2 * controls[1]
            people.append(person)
            rows.append((y, controls))
    outcomes, controls = zip(*rows)
    for effect in (0, 3):
        result = fit(people, np.add(outcomes, effect), controls, draws=64)
        if result['interval'] is None or not np.allclose([result['estimate'], *result['interval']], effect):
            raise ValueError('Failed to recover a known timing contrast')
    weighted = fit([1, 1, 1, 2], [8, 8, 8, 2], np.zeros((4, 1)))
    aliased = fit(people, outcomes, np.ones((len(rows), 1)))
    if not np.isclose(weighted['estimate'], 5) or aliased['estimate'] is not None:
        raise ValueError('Parent weighting or fixed-order refusal failed')
    if (first_register('ADS_IDS', 'IDS'), first_register('IDS_ADS', 'ADS')) != ('ADS', 'IDS'):
        raise ValueError('Provider order mapping failed')
    return dict(null=True, planted=True, equal_parent_weight=True, fixed_order_refused=True)
