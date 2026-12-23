"""Recovery of an interrupted synthetic Week 16 SPEECH calibration.
DESIGN CHECK (2026-12-22)
Lessons read: LESSONS sections 3 to 5 and CONTROLS section 1.
Gates, null/alternative/direction: under the null the same simulated folds
must reproduce their records. Redrawing a difficult fold can cause a false
positive. Under the alternative the objective must converge on the same
training rows. A prematurely accepted fit can erase a real gain and cause a
false negative. Refuse either gradient above the original tolerance.
Verdict bands per arm, exhaustive: reuse the authenticated prefix only, solve
the same remaining folds, or fail on drift, an unresolved fit or a bad replay.
"""
from pathlib import Path
import numpy as np
from scipy.optimize import minimize
from runners.stage14.common import read, filehash, freeze
from . import week16 as reg, week16_tobit as tobit, week16_bank as bank
from .week15 import digest, require

UNIT = 'W16-SPEECH-3-cal'
SOURCE = 'week16_speech_3_cal.py'
MANIFEST = 'f96b02054ccabdc65760391ad9d9c922183bae428defe2d6c0c44ed0719ca01b'


def provenance():
    root = reg.STATE / 'recovery' / 'SPEECH-3-cal'
    d = reg.RAW / UNIT
    manifest = root / 'prefix.json'
    require(filehash(manifest) == MANIFEST, 'Unrecognized SPEECH recovery')
    m = read(manifest)
    review = reg.STATE / 'reviews' / m['review']
    old = root / SOURCE
    failed, cost, reservation = (d / name for name in ('FAILED.json', 'COST.json', 'RESERVATION.json'))
    require(m['unit'] == UNIT == read(failed)['unit'] == read(review)['attempt'] and
            filehash(failed) == m['failed'] and filehash(cost) == m['cost'] == read(failed)['cost_sha256']
            and read(cost)['reservation_sha256'] == filehash(reservation)
            and read(cost)['usage_sha256'] == filehash(d / 'EXECUTE_JOB_USAGE.json')
            and read(failed)['review'] == filehash(review) == m['token']
            and filehash(old) == m['old_source_sha256'], 'Unverified earlier attempt')
    pins = read(review)['pins']
    source = Path(__file__).with_name(SOURCE).resolve()
    require(pins[str(source)] == filehash(old) and
            all(filehash(Path(p)) == h for p, h in pins.items() if Path(p) != source),
            'A shared input changed')
    expected = {f'cell-{i:04d}.json' for i in range(-3, 97)}
    require(set(m['prefix']) == expected == {p.name for p in d.glob('cell-*.json')},
            'Interrupted prefix is incomplete or changed')
    files = [manifest, review, old, failed, cost, reservation, d / 'EXECUTE_JOB_USAGE.json']
    for name, h in m['prefix'].items():
        require(filehash(d / name) == h, 'Changed SPEECH checkpoint')
        files.append(d / name)
    return m, files


def inputs():
    files = [Path(__file__), Path(tobit.__file__), reg.DESIGN / 'SPEECH_3_RECOVERY.md']
    if (reg.RAW / UNIT / 'FAILED.json').exists():
        files.extend(provenance()[1])
    return files


def checked_panel(path, i, manifest):
    require(path.name == f'cell-{i:04d}.json' and
            filehash(path) == manifest['prefix'][path.name], 'Wrong panel file')
    rec = read(path)
    require(rec['token'] == manifest['token'] and rec['i'] == i and
            digest(rec['result']) == rec['checksum'], 'Invalid panel identity')
    return rec['result']


def predict(x, pack, train, initial):
    try:
        return tobit.fit_predict(x, pack, train, initial)
    except ValueError as exc:
        if str(exc) != 'Tobit optimization':
            raise
    return retry(x, pack, train, initial)


def retry(x, pack, train, initial):
    rows = np.repeat(train, np.diff(pack[0]))

    def objective(p):
        value, score, sd = tobit.integrate(p, x, pack, 7)
        g = np.r_[x.T @ (score * rows), sd[train].sum()]
        return -value[train].mean(), -g / train.sum()

    # Reproduce the failed line search to recover its last training iterate.
    options = dict(ftol=1e-10, gtol=2e-6, maxiter=150, maxls=35)
    config = dict(method='L-BFGS-B', bounds=[(None, None)] * x.shape[1] + [(-4., 1.)],
                  options=options)
    first = minimize(objective, initial, jac=True, **config)
    require(not first.success and 'ABNORMAL' in str(first.message).upper() and
            np.isfinite(first.x).all() and np.isfinite(first.fun) and
            np.isfinite(first.jac).all(), 'Unreproduced or nonfinite line-search failure')
    # Central differences include the motion of the adaptive quadrature nodes.
    fit = minimize(lambda p: objective(p)[0], first.x, jac='3-point', **config)
    value, gradient = objective(fit.x)
    require(fit.success and np.isfinite(fit.x).all() and np.isfinite(value) and
            value <= first.fun and np.isfinite(fit.jac).all() and
            np.max(np.abs(fit.jac)) < .001 and np.max(np.abs(gradient)) < .001,
            'Unresolved Tobit optimization')
    scores = tobit.integrate(fit.x, x, pack, 7)[0][~train]
    require(np.isfinite(scores).all(), 'Nonfinite prediction')
    return scores, fit.x


def run(u, d, token, replay, op):
    require(u == UNIT, 'Wrong recovery unit')
    if d.name == u:
        return bank.run(u, d, token, replay, op)
    prior, _ = provenance()
    old = reg.RAW / UNIT

    class Resume:
        def __getattr__(self, key):
            return getattr(op, key)

        def panel(self, i, n):
            if i >= 97:
                return op.panel(i, n)
            saved = checked_panel(old / f'cell-{i:04d}.json', i, prior)
            if i < 0:
                # Fresh timing probes have to reproduce the old answers exactly.
                require(op.panel(i, n) == saved, 'Timing probe drift')
            return saved

    meta = dict(original=prior['failed'], manifest=MANIFEST, reused=97, first_new=97,
                probes_repeated=3, token=token)
    if not replay:
        freeze(d / 'RECOVERY.json', meta)
    require(read(d / 'RECOVERY.json') == meta, 'Mismatched recovery record')
    result = bank.run(u, d, token, replay, Resume())
    for i in range(-3, 97):
        name = f'cell-{i:04d}.json'
        require(read(d / name)['result'] == checked_panel(old / name, i, prior),
                'Recovered checkpoint disagreement')
    return result
