"""SPEECH calibration recovery fixtures. No source data or live queue required."""
from types import SimpleNamespace
import numpy as np
import pytest
from runners.drive.cards import week16_speech_resume as recovery
from runners.drive.cards.week15 import digest
from runners.stage14.common import filehash, freeze


def test_panel_rejects_changed_ordinal_token_and_bytes(tmp_path):
    path = tmp_path / 'cell-0000.json'
    data = {'synthetic': {'point': 0., 'call': False}}
    freeze(path, dict(i=0, token='first', result=data, checksum=digest(data)))
    record = dict(token='first', prefix={path.name: filehash(path)})
    assert recovery.checked_panel(path, 0, record) == data
    with pytest.raises(ValueError, match='identity'):
        recovery.checked_panel(path, 0, dict(record, token='other'))
    with pytest.raises(ValueError, match='panel file'):
        recovery.checked_panel(path, 1, record)
    path.write_bytes(path.read_bytes() + b'\n')
    with pytest.raises(ValueError, match='panel file'):
        recovery.checked_panel(path, 0, record)


def test_predict_keeps_the_original_fit_and_propagates_other_faults(monkeypatch):
    def forbidden(*args):
        pytest.fail('unexpected optimizer retry')
    monkeypatch.setattr(recovery, 'retry', forbidden)
    monkeypatch.setattr(recovery.tobit, 'fit_predict', lambda *args: 'first')
    assert recovery.predict(None, None, None, None) == 'first'
    def mode(*args):
        raise ValueError('Invalid conditional mode')
    monkeypatch.setattr(recovery.tobit, 'fit_predict', mode)
    with pytest.raises(ValueError, match='conditional mode'):
        recovery.predict(None, None, None, None)


@pytest.mark.parametrize('bad', ['success', 'numerical', 'analytic', 'objective', 'nonfinite'])
def test_retry_rejects_invalid_solution(monkeypatch, bad):
    x = np.ones((2, 1))
    initial = np.zeros(2)
    train = np.array([True, False])
    pack = (np.arange(3),)
    first = SimpleNamespace(success=False, message='ABNORMAL', fun=0., x=initial, jac=initial)
    second = SimpleNamespace(success=bad != 'success', x=initial,
                             jac=np.full(2, .001 if bad == 'numerical' else 0.))
    seq = iter([first, second])
    monkeypatch.setattr(recovery, 'minimize', lambda *a, **kw: next(seq))
    def evaluate(*args):
        ll = -1 if bad == 'objective' else np.nan if bad == 'nonfinite' else 0
        return np.array([ll, 1.]), np.array([.001 if bad == 'analytic' else 0., 0.]), initial
    monkeypatch.setattr(recovery.tobit, 'integrate', evaluate)
    with pytest.raises(ValueError, match='Unresolved'):
        recovery.retry(x, pack, train, initial)


def test_restored_bank_requires_complete_replay(tmp_path, monkeypatch):
    from tools import week16_return as filing
    from runners.drive.cards import week16 as reg
    monkeypatch.setattr(reg, 'RAW', tmp_path / 'raw')
    monkeypatch.setattr(reg, 'STATE', tmp_path / 'state')
    old = reg.RAW / recovery.UNIT
    d = reg.RAW / (recovery.UNIT + '-repair1')
    old.mkdir(parents=True)
    d.mkdir()
    def put(path, data):
        path.parent.mkdir(parents=True, exist_ok=True)
        freeze(path, data)
        return filehash(path)
    prefix = {}
    pins = {}
    for i in range(-3, 97):
        name = f'cell-{i:04d}.json'
        data = {'test': {'point': float(i), 'call': False}}
        prefix[name] = put(old / name, dict(i=i, token='prior', result=data, checksum=digest(data)))
        pins[str((old / name).resolve())] = prefix[name]
    meta = dict(failed=put(old / 'FAILED.json', dict(review='prior')), token='prior',
                cost=put(old / 'COST.json', dict(cpu_seconds=1)), prefix=prefix)
    manifest = reg.STATE / 'recovery' / 'SPEECH-3-cal' / 'prefix.json'
    pins[str(manifest.resolve())] = put(manifest, meta)
    monkeypatch.setattr(recovery, 'MANIFEST', pins[str(manifest.resolve())])
    monkeypatch.setattr(recovery, 'provenance', lambda: (meta, []))
    called = []
    def panel(i, n):
        called.append(i)
        return {'test': {'point': float(i), 'call': False}}
    op = SimpleNamespace(NULLS={'test': 10}, DOSES={}, SENSITIVITY=None, METHOD='Test',
                         LIMIT='Test', QUESTION='Test', prepare=lambda: 1, panel=panel)
    result = recovery.run(recovery.UNIT, d, 'next', False, op)
    assert called == [-3, -2, -1, *range(97, 200)]
    assert result['sample'] == 200 and result['rows'][0]['mean'] == 99.5
    assert result == recovery.run(recovery.UNIT, d, 'next', True, op)
    assert len(called) == 106
    put(d / 'CHECKS.json', dict(files={p.name: filehash(p) for p in d.glob('cell-*.json')}))
    filing.verify_speech_recovery(d, dict(pins=pins), 'next')
    with pytest.raises(ValueError, match='manifest'):
        filing.verify_speech_recovery(d, dict(pins=pins), 'different')
    (old / 'cell-0096.json').write_bytes(b'{}')
    with pytest.raises(ValueError, match='checkpoint changed'):
        filing.verify_speech_recovery(d, dict(pins=pins), 'next')
