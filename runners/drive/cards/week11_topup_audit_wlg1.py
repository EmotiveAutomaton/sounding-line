"""Audit WLG1's equal-writer median pause ratio on its original CoAuthor intervals.

DESIGN CHECK. Longer sessions and the positions at which sentences begin can
inflate a raw ratio. A constructed session-only gradient must vanish after
adjustment, while a planted multiplicative boundary effect survives. Preserve
the original median on the seconds scale, including even-sized samples. An
adjusted upper bound at or below one is gone. Otherwise, without a matched
null simulation, the audit is undecided.
"""
from collections import defaultdict
from pathlib import Path

import numpy as np

from runners.stage14.common import atomic, filehash, now, read
from . import week6_writing_medians_v1 as original, week11_topup_audit_words as clocks
from . import week11_topup_taud as audit, week11_topup_worlds as worlds

UNIT = 'TAUD-S15-W6-WLG1-20261121'
PUBLIC = audit.STAGE / 'WEEK5/WLG1_WRITING_PAUSES_20261121.json'
OLD = audit.ROOT.parent / 'drive-week6-20261115/WLG1-logs-BO-full-20261121'


def ratios(parts):
    values = np.vstack(parts)
    start = values[:, 0].astype(bool)
    if not start.any() or start.all():
        return None
    seconds = values[:, 1]
    controls = np.log1p(values[:, 2:])
    if not np.isfinite(values).all() or np.any(seconds <= 0) or np.any(values[:, 2:] < 0):
        raise ValueError('Invalid interval or session measure')
    controls -= controls[0].copy()
    x = controls.copy()
    y = np.log(seconds)
    # Estimate a common nuisance slope within each writer, allowing a distinct
    # mean at each boundary type. Do not regress away the boundary difference.
    for mask in (start, ~start):
        x[mask] -= controls[mask].mean(axis=0)
        y[mask] -= y[mask].mean()
    difference = controls[start].mean(axis=0) - controls[~start].mean(axis=0)
    raw = float(np.median(seconds[start]) / np.median(seconds[~start]))
    _, singular, directions = np.linalg.svd(x, full_matrices=False)
    identifiable = directions[singular > max(1., singular[0]) * 1e-10]
    if not np.allclose((difference @ identifiable.T) @ identifiable, difference, atol=1e-8, rtol=1e-8):
        return raw, None
    beta = np.linalg.lstsq(x, y, rcond=1e-10)[0]
    adjusted = seconds * np.exp(-(controls - controls.mean(axis=0)) @ beta)
    if not np.isfinite(adjusted).all():
        raise ValueError('Nonfinite adjusted pause')
    return raw, float(np.median(adjusted[start]) / np.median(adjusted[~start]))


def fixture():
    rng = np.random.default_rng(43)
    start = np.repeat([False, True], 40)
    controls = rng.uniform(1, 10, size=(80, 3)) + 4 * start[:, None]
    for effect in (1., 2., .5):
        pause = np.exp(np.log1p(controls) @ [.3, .5, -.1]) * effect ** start
        raw, adj = ratios([np.column_stack((start, pause, controls))])
        if not np.isclose(adj, effect) or raw <= effect:
            raise ValueError('Constructed confounding or signed ratio failed')
    fixed = np.column_stack((start, 1. + start, controls[:, 0], np.full(80, 7.3), np.full(80, 22.)))
    if not np.allclose(ratios([fixed]), [2, 2]):
        raise ValueError('Constant session controls altered a known ratio')
    fixed[:, 3] += start
    if ratios([fixed]) != (2., None):
        raise ValueError('A fully confounded adjustment must stay unidentified')


def inputs():
    pp = Path(read(OLD / 'PLAN.json')['inputs']['pp1_receipt'])
    p6 = read(clocks.SOURCE / 'PLAN.json')['inputs']
    return pp, pp.parent / 'output/PP1_INTERVALS.json.gz', Path(p6['p6_index']), Path(p6['p6_completion'])


def design(unit):
    if unit != UNIT+'-repair1':
        raise ValueError(unit)
    fixture()
    pp, intervals, index, terminal = inputs()
    old = read(PUBLIC)
    pins = {OLD / 'COMPLETE.json': old['terminal_sha256'], OLD / 'PLAN.json': old['plan_sha256'],
            pp: read(OLD / 'PLAN.json')['pins'][str(pp)], intervals: read(pp)['outputs']['output/PP1_INTERVALS.json.gz'],
            clocks.SOURCE / 'PLAN.json': read(clocks.PUBLIC)['plan_sha256'],
            index: read(terminal)['outputs'][index.relative_to(terminal.parent).as_posix()]}
    return dict(source='Original CoAuthor PP1 pause ledger and verified P6 full-session clocks and counts',
                cap=7200, peak=6., operations=['execute'], requires=['TAUD-class'],
                inputs=[Path(__file__), Path(__file__).with_name('week11_topup_audit_fit.py'), PUBLIC, clocks.PUBLIC,
                        Path(original.__file__), Path(clocks.__file__), terminal, *pins], expected=pins)


def run(unit, directory):
    _, intervals, index, _ = inputs()
    ix = read(index)
    roster = {s['session']:s for s in ix}
    if len(roster) != len(ix):
        raise ValueError('Duplicate P6 session')
    pieces = defaultdict(list)
    seen = set()
    support = [0, 0]
    for session in original.gzread(intervals):
        sid = session['session']
        item = roster[sid]
        if sid in seen or item['writer'] != session['writer']:
            raise ValueError('Session identity differs')
        seen.add(sid)
        path = (index.parent / item['file']).resolve()
        path.relative_to(index.parent.resolve())
        if filehash(path) != item['sha256']:
            raise ValueError('Session source hash differs')
        record = clocks.original.gzread(path)
        duration = (record['end_at'] - record['timestamp']) / 1000
        word_count = sum(bool(w['is_word']) for w in record['words'])
        if duration < 0:
            raise ValueError('Invalid session duration')
        pts = [(x['location']=='before_sentence', x['interval_seconds'], x['ordinal'], duration, word_count)
               for x in session['intervals'] if x['target']=='single_character_insert'
               and x['location'] in ('before_sentence','before_word')]
        if pts:
            arr = np.asarray(pts, dtype=float)
            pieces[session['writer']].append(arr)
            starts = int(arr[:, 0].sum())
            support[0] += starts
            support[1] += len(arr) - starts
        if len(seen) % 100 == 0:
            atomic(directory/'WLG1_PROGRESS.json', dict(at=now(), sessions=len(seen)))
    if seen != roster.keys():
        raise ValueError('Incomplete original session roster')
    values = [ratios(pieces[w]) for w in sorted(pieces)]
    data = [v for v in values if v is not None]
    historical = read(PUBLIC)
    counts = historical['support']
    if [len(data), *support] != [counts['included_writers'], counts['start_samples'], counts['comparison_samples']]:
        raise ValueError('Original WLG1 support differs')
    raw = original.compute(np.array([raw for raw, _ in data]), 2026112102, False)[0]
    undefined = sum(adj is None for _, adj in data)
    adjusted = (dict(estimate=None, interval=[None,None], valid_draws=0) if undefined else
                original.compute(np.array([adj for _, adj in data]), 2026112102, False)[0])
    expected = historical['metrics']
    if not np.allclose([raw['estimate'], *raw['interval']], [expected['estimate'], *expected['interval']], rtol=0, atol=1e-9):
        raise ValueError('Original writer ratio or bootstrap interval differs')
    def pack(fit):
        return dict(effect=fit['estimate'], ci95=fit['interval'])
    worlds.summary(directory, unit, original=pack(raw), adjusted=pack(adjusted), people=len(data),
                   sessions=len(seen), intervals=sum(support), starts=support[0], comparisons=support[1],
                   unidentified_writers=undefined, bootstraps=adjusted['valid_draws'],
                   reading='gone' if not undefined and adjusted['interval'][1]<=1 else 'could not say',
                   world='No matched null simulation was identified for this adjusted median-ratio estimator.',
                   limit='Full-session measures use information recorded after a pause. Position is the logged event ordinal. '
                         'The records time document changes and cannot identify what a writer was attending to.')
