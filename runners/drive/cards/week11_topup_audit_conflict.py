"""Add recorded session controls to the S6 joint conflict model.

DESIGN CHECK. LESSONS 2, 3 and 5. Under the null the new columns can explain
the original positive own-history coefficient. A planted coefficient of
either sign must retain its sign and size when the added columns also affect
the outcome. Failure direction: dropping either conflict term could restore
a spurious positive association. Reuse the frozen model and writer roster.
A nonpositive upper bound loses the positive reading; a crossing interval or
a positive estimate without a matched bundled simulator is inconclusive.
"""
import gzip
import json
from pathlib import Path

import numpy as np

from runners.stage14.common import filehash, read
from . import week4_conflict_stats as original
from . import week11_topup_audit_words as words
from . import week11_topup_taud as audit, week11_topup_worlds as worlds


WEEK = audit.ROOT.parent / 'drive-week4-20261102'
SOURCE = WEEK / 'S6-source-full'
HUMAN = WEEK / 'S6-human-full'
PUBLIC = audit.STAGE / 'DRIVE/WEEK4_S6_PRIMARY_20261104.json'
EXTRA = ('log_word_position', 'log_session_duration', 'log_word_count')
NAMES = original.NAMES + EXTRA


def basis(groups):
    keep, omitted = original.copied(original.original.basis, NAMES=NAMES)(groups)
    if any(name in omitted for name in original.NAMES[-2:] + EXTRA):
        raise ValueError('One of the registered conflict or session controls is unidentified')
    return keep, omitted


fit = original.copied(original.original.fit, NAMES=NAMES, basis=basis)


def design():
    record = read(PUBLIC)
    terminal = read(HUMAN / 'COMPLETE.json')['outputs']
    parent = read(HUMAN / 'PLAN.json')['pins']
    source_terminal = read(SOURCE / 'COMPLETE.json')['outputs']
    source_plan = read(SOURCE / 'PLAN.json')
    index = Path(source_plan['inputs']['p6_index'])
    index_terminal = Path(source_plan['inputs']['p6_completion'])
    pins = {HUMAN / 'COMPLETE.json': record['complete_sha256'], HUMAN / 'PLAN.json': record['plan_sha256'],
            HUMAN / 'output/SUMMARY.json': terminal['output/SUMMARY.json'],
            SOURCE / 'COMPLETE.json': parent[str(SOURCE / 'COMPLETE.json')],
            SOURCE / 'PLAN.json': source_terminal['PLAN.json'],
            SOURCE / 'output/PRIVATE_DESIGN.json.gz': source_terminal['output/PRIVATE_DESIGN.json.gz'],
            index_terminal: source_plan['pins'][str(index_terminal)],
            index: read(index_terminal)['outputs'][index.relative_to(index_terminal.parent).as_posix()]}
    rng = np.random.default_rng(43)
    x = rng.normal(size=(140, len(NAMES)))
    x[:, 2] = 1.
    group = np.repeat(np.arange(14), 10)
    noise = rng.normal(scale=.02, size=len(x))
    for planted in (-.4, .4):
        y = planted*x[:, 0] + .8*x[:, -2] + noise
        got = fit(original.sufficient(x, y, group))['own']
        if abs(got-planted) > .02:
            raise ValueError('Known positive or negative coefficient failed')
    return dict(source='CoAuthor S6 verified conflict and pause design, and P6 recorded session clocks',
                cap=2400, peak=1.8, operations=['execute'], requires=['TAUD-class'],
                inputs=[PUBLIC, Path(__file__), Path(__file__).with_name('week11_topup_audit_fit.py'),
                        Path(original.__file__), Path(original.original.__file__),
                        Path(words.__file__), Path(words.timing_stats.__file__), *pins], expected=pins)


def run(unit, directory):
    with gzip.open(SOURCE / 'output/PRIVATE_DESIGN.json.gz', 'rt', encoding='utf8') as stream:
        rows = json.load(stream)
    index = Path(read(SOURCE / 'PLAN.json')['inputs']['p6_index'])
    needed = {row['session'] for row in rows}
    clock = {}
    for item in read(index):
        key = item['session']
        if key not in needed:
            continue
        path = (index.parent / item['file']).resolve()
        path.relative_to(index.parent.resolve())
        if key in clock or filehash(path) != item['sha256']:
            raise ValueError('Duplicate or changed session clock')
        with gzip.open(path, 'rt', encoding='utf8') as stream:
            session = json.load(stream)
        seconds = (session['end_at'] - session['timestamp']) / 1000
        if seconds < 0:
            raise ValueError('Invalid session duration')
        clock[key] = (seconds, sum(bool(word['is_word']) for word in session['words']))
    if set(clock) != needed:
        raise ValueError('Missing original session')
    x, y, writers = original.design(rows)
    recorded = read(HUMAN / 'output/SUMMARY.json')
    baseline = original.adjusted_fit(original.sufficient(x, y, writers))['own']
    old = recorded['statistics']['adjusted_own']
    if (len(rows) != recorded['observations'] or len(set(writers)) != recorded['writers']
            or not np.isclose(baseline, old['effect'], rtol=0, atol=1e-9)):
        raise ValueError('Original S6 comparison did not reproduce')
    extra = words.standardize([(row['index'], *clock[row['session']]) for row in rows])
    groups = original.sufficient(np.column_stack((x, extra)), y, writers)
    point = fit(groups)['own']
    cfg = read(HUMAN / 'PLAN.json')['config']
    rng = np.random.default_rng(cfg['seed'])
    draws = [fit([groups[i] for i in ids])['own']
             for ids in rng.integers(0, len(groups), size=(cfg['draws'], len(groups)))]
    low, high = np.quantile(draws, [.025, .975])
    worlds.summary(directory, unit, people=len(groups), words=len(rows), bootstrap=len(draws),
                   original=dict(effect=baseline, ci95=[old['ci_low'], old['ci_high']]),
                   adjusted=dict(effect=point, ci95=[low, high]), reading='gone' if high <= 0 else 'could not say',
                   world='No bundled null world matches the joint S6 model with these three session controls.',
                   limit='Full duration and total word count are known after the session. The logged association cannot establish deliberation.')
