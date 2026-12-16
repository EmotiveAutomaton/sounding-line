"""Round 43 audit of KP1's green continuation slope, using the original writer draws.

DESIGN CHECK. A session can induce a spurious pause/continuation association.
On invented words, the three plain controls remove a session-only signal and
retain a planted signed slope. A nonpositive adjusted upper bound is gone.
Otherwise the audit is undecided without a matched source-sized null world.
KP1's deletion comparison never yielded an estimate and contributed no green.
"""
from pathlib import Path

import numpy as np

from runners.stage14.common import filehash, read
from . import week6_kp_riders_capsule_clock_units_v1 as kp
from . import week11_topup_audit_words as words, week11_topup_taud as audit
from . import week11_topup_worlds as worlds

UNIT = 'TAUD-S15-W6-KP1-COMPLETE-20261121'
PUBLIC = audit.STAGE / 'WEEK5/KP1_PAUSE_REPAIR_20261121.json'
ORIGINAL = audit.ROOT.parent / 'drive-week6-20261115/KP1-original-D33-lattice-from-1900-handoff1'
VARIANT = 'continuation_surprise'


def compress(groups):
    # Subtract each writer's means before resampling, as in KP1. A QR factor
    # preserves the least-squares objective when its writer is drawn repeatedly.
    return [np.linalg.qr(a - a.mean(axis=0), mode='r') for a in groups]


def slope(factors, counts):
    a = np.vstack([r * np.sqrt(n) for r, n in zip(factors, counts) if n])
    x, y = a[:, :-1], a[:, -1]
    nuisance = x[:, 1:]
    residual = x[:, 0] - nuisance @ np.linalg.lstsq(nuisance, x[:, 0], rcond=None)[0]
    if np.linalg.norm(residual) <= 1e-9 * max(np.linalg.norm(x[:, 0]), 1):
        raise ValueError('Audit pause slope is unidentified')
    return float(residual @ y / (residual @ residual))


def fixture():
    rng = np.random.default_rng(43)
    groups = []
    for writer in range(5):
        extra = rng.normal(size=(30 + writer, 3))
        pause = extra.sum(axis=1) + rng.normal(size=len(extra))
        groups.append(np.column_stack((pause, extra, 2 * extra.sum(axis=1) + writer)))
    counts = [2, 0, 1, 1, 3]
    for effect in (0., .25, -.25):
        planted = [a.copy() for a in groups]
        for a in planted:
            a[:, -1] += effect * a[:, 0]
        direct = np.vstack([a - a.mean(axis=0) for a, n in zip(planted, counts) for _ in range(n)])
        expected = np.linalg.lstsq(direct[:, :-1], direct[:, -1], rcond=None)[0][0]
        if not np.allclose([expected, slope(compress(planted), counts)], effect, rtol=0, atol=1e-10):
            raise ValueError('Confounded or signed writer replay failed')


def design(unit):
    if unit != UNIT:
        raise ValueError(unit)
    fixture()
    info = read(PUBLIC)['integrity']
    plan = read(ORIGINAL / 'PLAN.json')
    source = Path(plan['inputs']['source_stage_complete'])
    d33 = read(words.SOURCE / 'PLAN.json')['inputs']
    index, terminal = Path(d33['p6_index']), Path(d33['p6_completion'])
    pins = {ORIGINAL / 'COMPLETE.json': info['terminal_sha256'], ORIGINAL / 'PLAN.json': info['plan_sha256'],
            source: plan['inputs']['source_stage_complete_sha256'], words.SOURCE / 'PLAN.json': read(words.PUBLIC)['plan_sha256'],
            index: read(terminal)['outputs'][index.relative_to(terminal.parent).as_posix()]}
    return dict(source='Original KP1 supported CoAuthor word roster, frozen D33 fit and verified P6 session clocks',
                cap=7200, peak=3.5, operations=['execute'], requires=['TAUD-class'],
                inputs=[Path(__file__), Path(__file__).with_name('week11_topup_audit_fit.py'),
                        PUBLIC, terminal, words.PUBLIC, Path(words.__file__), Path(kp.__file__),
                        Path(kp.core.__file__), Path(kp.source.__file__), Path(kp.source.stage.__file__), *pins],
                expected=pins)


def session_controls(rows):
    index = Path(read(words.SOURCE / 'PLAN.json')['inputs']['p6_index'])
    needed = {r['session'] for r in rows}
    clocks = {}
    for item in read(index):
        sid = item['session']
        if sid not in needed:
            continue
        path = (index.parent / item['file']).resolve()
        path.relative_to(index.parent.resolve())
        if sid in clocks or filehash(path) != item['sha256']:
            raise ValueError('Ambiguous or changed session clock')
        session = words.original.gzread(path)
        seconds = (session['end_at'] - session['timestamp']) / 1000
        count = sum(bool(w['is_word']) for w in session['words'])
        if seconds < 0 or not count:
            raise ValueError('Invalid full-session duration or word count')
        clocks[sid] = seconds, count
    if clocks.keys() != needed:
        raise ValueError('Missing KP1 session clock')
    return words.standardize([(r['index'], *clocks[r['session']]) for r in rows])


def run(unit, directory):
    plan = read(ORIGINAL / 'PLAN.json')
    cfg = plan['config']
    public = read(PUBLIC)
    corpus = kp.source.load_authenticated(plan['inputs'], decisions=cfg['source_decisions'])
    prepared = kp.remainder(corpus['rows'], corpus['frozen_fit'])
    kept = kp.kp1_rows(prepared, VARIANT)
    writers = sorted({r['writer'] for r in prepared})
    group = np.asarray([r['writer'] for r in kept])
    support = public['support'][VARIANT]
    if len(kept) != support['words'] or len(writers) != support['writers'] or set(writers) != set(group):
        raise ValueError('Continuation roster differs')
    extra = session_controls(kept)
    x = np.array([[r['remainder'], *[r[c] for c in kp.COVARIATES]] for r in kept])
    y = np.asarray([r[VARIANT] for r in kept])
    designs = [np.column_stack((x, y)), np.column_stack((x, extra, y))]
    factors = [compress([matrix[group == w] for w in writers]) for matrix in designs]
    old = public['estimates'][VARIANT]
    packs = []
    for bank in factors:
        point = slope(bank, np.ones(len(writers)))
        draws = []
        for draw in range(cfg['bootstrap_draws']):
            rng = np.random.default_rng(np.random.SeedSequence([cfg['seed'], draw, 0]))
            counts = np.bincount(rng.integers(len(writers), size=len(writers)), minlength=len(writers))
            draws.append(slope(bank, counts))
        packs.append(dict(effect=point, ci95=np.quantile(draws, [.025, .975]).tolist()))
    original, adjusted = packs
    if not np.allclose([original['effect'], *original['ci95']], [old['point'], old['ci_low'], old['ci_high']],
                       rtol=0, atol=1e-9):
        raise ValueError('Original writer slope or its full bootstrap interval differs')
    worlds.summary(directory, unit, original=original, adjusted=adjusted, words=len(kept), people=len(writers),
                   sessions=len(set(r['session'] for r in kept)), bootstraps=cfg['bootstrap_draws'],
                   reading='gone' if adjusted['ci95'][1] <= 0 else 'could not say',
                   world='No matched null world was identified for the augmented KP1 continuation model.',
                   limit='Session length and word count use the whole session. Pauses measure time between actions. '
                         'The original deletion comparison had no estimate and is outside this audit of the continuation result.')
