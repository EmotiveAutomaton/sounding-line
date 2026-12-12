"""Round 42 cleaning-game binding for the kernel and its source-matched calibration.

DESIGN CHECK (2026-12-10). Lessons read: LESSONS sections 2, 3 and 5. Gates, null/alternative/direction: Under the null there is no negative older weight after accounting for immediate progress. Under the alternative genuine older progress has a joint negative weight with positive immediate weight. Failure direction: padding can bias the shuffle toward a false pass, while a weak immediate signal can falsely kill the case. Verdict bands per arm, exhaustive: no usable margin or an insensitive calibration yields a description. Otherwise the native met, missed, undecided or void rule uses the source margin, person floor and shuffle safeguard.
"""
from dataclasses import dataclass
from pathlib import Path
from zipfile import ZipFile

import numpy as np
import pandas as pd

from runners.stage14.common import atomic, filehash, read
from . import week11_bundle as bundle
from . import week11_gen3_powerwash as intake


@dataclass
class Histories:
    signals: np.ndarray
    y: np.ndarray
    after: np.ndarray
    lengths: np.ndarray
    person: np.ndarray
    half: np.ndarray

    def rated(self, trial_values):
        values = np.take_along_axis(trial_values, self.after - 1, axis=1)
        return np.where(np.isfinite(self.y), values, np.nan)


def pack(ordered):
    sessions = []
    for (person, _), group in ordered.loc[ordered.rate.notna()].groupby(['pid', 'series'], sort=False):
        mood = group.LastStudyPromptType.eq('Wellbeing').to_numpy()
        if mood.sum() >= 5:
            sessions.append((person, group.rate.to_numpy(float), np.flatnonzero(mood) + 1,
                             group.loc[mood, 'response'].to_numpy(float)))
    if not sessions:
        raise ValueError('No session contains five eligible mood ratings')
    n = len(sessions)
    lengths = np.array([len(rate) for _, rate, _, _ in sessions])
    people = pd.factorize(pd.Index([p for p, _, _, _ in sessions]), sort=False)[0]
    signals = np.zeros((n, lengths.max(), 1))
    y = np.full((n, max(len(j) for _, _, j, _ in sessions)), np.nan)
    after = np.empty(y.shape, dtype=int)
    # Mark session halves in order for each person. The unconditional kernel
    # groups its intercepts by session and resamples entire people.
    order = pd.Series(people).groupby(people, sort=False)
    half = (order.cumcount() >= (order.transform('size') + 1) // 2).to_numpy(int)
    for i, (_, rate, locations, ratings) in enumerate(sessions):
        signals[i, :len(rate), 0] = rate
        y[i, :len(locations)] = ratings
        after[i, :] = locations[-1]
        after[i, :len(locations)] = locations
    if not np.isfinite(signals).all() or np.any(signals < 0) or np.isinf(y).any():
        raise ValueError('Invalid source rate or mood rating')
    return Histories(signals, y, after, lengths, people, half)


def source():
    with ZipFile(intake.root() / 'raw/data.zip') as archive:
        with archive.open('data/study_prompt_answered.csv') as member:
            frame = pd.read_csv(member, usecols=intake.KEY, low_memory=False)
    histories = pack(intake.ordered(frame))
    binding = read(bundle.gear.ROOT / 'GEN3-pws-bind/execute_SUMMARY.json')
    if (len(histories.lengths), len(np.unique(histories.person))) != (
            binding['qualified_segments'], binding['people_with_five']):
        raise ValueError('Session or person coverage differs from the completed binding')
    return histories


def shuffle_prefixes(signals, lengths, rng):
    n, width, _ = signals.shape
    order = rng.random((n, width))
    padding = np.arange(width)[None, :] >= lengths[:, None]
    # All real positions sort first. Tied suffix entries retain their order.
    perm = np.argsort(np.where(padding, np.inf, order), axis=1, kind='stable')
    return np.take_along_axis(signals, perm[:, :, None], axis=1)


def kernel(op, lengths, y, signals, after, person, half, rate, *, K=4, lobe_from=1,
           first=0, B=2000, seed=42, n_shuffle=200, B_shuffle=None, streams=None):
    lengths = np.asarray(lengths)
    if np.any(after > lengths[:, None]) or len(lengths) != len(signals):
        raise ValueError('Rating outside its session')
    draws = min(B, 200) if B_shuffle is None else B_shuffle
    fit = op.kernel(y, signals, after, person, half, rate, K=K, lobe_from=lobe_from,
                    first=first, B=B, seed=seed, n_shuffle=0, B_shuffle=draws, streams=streams)
    # Use the bundle's original complete-case mask, person bootstrap, seeds and
    # verdicts. Only the support of each session's permutation differs.
    keep = np.isfinite(y[:, first:]).ravel()
    width = y.shape[1] - first
    ratings = y[:, first:].ravel()[keep]
    clusters = np.repeat(person, width)[keep]
    plays = np.repeat(np.arange(len(y)), width)[keep]
    counts = fit['shuffles']
    S = signals.shape[2]
    for i in range(n_shuffle):
        shuffled = shuffle_prefixes(signals, lengths, np.random.default_rng([seed, 7, i]))
        features = op.features(shuffled, after, rate, K=K, first=first)
        X = np.concatenate([features['lags'], features['tail']], axis=2).reshape(len(keep), -1)
        est, boot, *_ = op._fit_rows(ratings, X[keep], clusters, plays, draws,
                                     np.random.default_rng([seed, 8, i]))
        point = op._kstats(est, S, K, rate, lobe_from)
        bands = op._kstats(boot, S, K, rate, lobe_from)
        w0 = np.percentile(bands['w0'], 2.5, axis=0)
        lobes = np.percentile(bands['lobe'], [2.5, 97.5], axis=0)
        shapes = np.percentile(bands['shape'], [2.5, 97.5], axis=0)
        for s in range(S):
            for kind in ('negative_lobe', 'longer_memory', 'shorter_memory'):
                decision, _ = op._read(kind, w0[s], point['w0'][s], *lobes[:, s], *shapes[:, s], None)
                counts[kind][s] += int(decision == 'met')
    counts['n'] = n_shuffle
    return fit


def design(unit):
    if unit not in ('GEN3-pws-kernel', 'CAL4-GEN3-pws'):
        raise ValueError(unit)
    spec = intake.design('GEN3-pws-bind')
    pins = bundle.materialize()
    spec['inputs'] += [*pins, Path(intake.__file__), Path(bundle.__file__), Path(__file__)]
    spec['expected'].update(pins)
    spec.update(peak=3.5, cap=120000 if unit.startswith('CAL4') else 11000,
                requires=['GEN3-pws-bind'] + ([] if unit.startswith('CAL4') else ['CAL4-GEN3-pws']))
    return spec


def fixture():
    rng = np.random.default_rng(20261209)
    toy = pd.DataFrame({
        'pid': [0] * 16 + [1] * 7, 'series': [0] * 6 + [1] * 10 + [0] * 7,
        'rate': np.arange(1., 24), 'response': np.arange(23),
        'LastStudyPromptType': ['Wellbeing'] * 19 + ['Focus'] * 4})
    toy.loc[2, 'LastStudyPromptType'] = 'Focus'
    h = pack(toy)
    assert h.lengths.tolist() == [6, 10] and h.person.tolist() == [0, 0]
    assert h.half.tolist() == [0, 1] and h.after[0, :5].tolist() == [1, 2, 4, 5, 6]
    assert np.array_equal(h.rated(h.signals[:, :, 0]), h.y + 1, equal_nan=True)
    for seed in range(12):
        sh = shuffle_prefixes(h.signals, h.lengths, np.random.default_rng(seed))
        for i, size in enumerate(h.lengths):
            assert np.array_equal(np.sort(sh[i, :size, 0]), np.sort(h.signals[i, :size, 0]))
            assert np.array_equal(sh[i, size:], h.signals[i, size:])
    op = bundle.operator('kernel')
    sig = rng.normal(size=(38, 12, 1))
    y = sig[:, :, 0] + rng.normal(size=(38, 12))
    after = np.tile(np.arange(1, 13), (38, 1))
    person = np.arange(38) // 2
    args = (y, sig, after, person, np.arange(38) % 2, .5)
    kw = dict(K=4, lobe_from=1, first=0, B=40, seed=9, n_shuffle=8, B_shuffle=30)
    assert kernel(op, np.full(38, 12), *args, **kw) == op.kernel(*args, **kw)
    # Padded placeholders must never affect data, fitted weights or controls.
    lengths = np.where(np.arange(38) % 2 == 0, 8, 12)
    shortened = np.minimum(after, lengths[:, None])
    partial = np.where(after > lengths[:, None], np.nan, y)
    poisoned = np.where((after > lengths[:, None])[:, :, None], 1e7, sig)
    args = (shortened, person, np.arange(38) % 2, .5)
    assert kernel(op, lengths, partial, sig, *args, **kw) == kernel(op, lengths, partial, poisoned, *args, **kw)
    return dict(original_operator_and_controls_match=True, padded_suffix_cannot_affect_fit_or_shuffles=True,
                participants_cluster_across_sessions=True, unrated_prompt_retains_exposure=True)


def run(unit, directory, mode):
    if unit != 'GEN3-pws-kernel' or mode != 'execute':
        raise ValueError((unit, mode))
    h = source()
    cal = read(bundle.gear.ROOT / 'CAL4-GEN3-pws/execute_SUMMARY.json')
    op = bundle.operator('kernel')
    fit = kernel(op, h.lengths, h.y, h.signals, h.after, h.person, h.half, .5, streams=['progress_per_minute'])
    if cal.get('margin') is None:
        reading = dict(verdict='descriptive', reason='The source-shaped calibration supplied no margin.')
    elif cal['worlds'][0]['met'] / cal['worlds'][0]['worlds'] > .10 or cal['worlds'][1]['met'] / cal['worlds'][1]['worlds'] < .50:
        reading = dict(verdict='descriptive', reason='The source-shaped null or smallest planted recovery failed its registered threshold.')
    else:
        reading = op.verdict(fit, 'negative_lobe', m=cal['margin'])
    atomic(directory/'execute_SUMMARY.json', dict(unit=unit, people=fit['n_people'], sessions=len(h.lengths),
           trials=int(h.lengths.sum()), ratings=fit['n_rows'], margin=cal.get('margin'), shape_rates=cal.get('worlds'),
           fit=fit, reading=reading, limit='Only eligible scheduled mood ratings in compatible sessions enter the fit. Progress and mood may both change with play time.'))


def check(unit, directory):
    p = directory/'execute_SUMMARY.json'
    if read(p)['unit'] != unit:
        raise ValueError('Wrong unit')
    return {p.name: filehash(p)}
