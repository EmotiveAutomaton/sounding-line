"""Synthetic Week 16 receipt tests. No live jobs, watcher calls or archive access."""
import hashlib
import json

import pytest

from tools import week16_receipts as check


def write(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data), encoding='utf8')
    return check.filehash(path)


@pytest.fixture
def attempt(tmp_path, monkeypatch):
    raw = tmp_path / 'raw'
    state = tmp_path / 'state'
    monkeypatch.setattr(check, 'REPO', tmp_path)
    monkeypatch.setattr(check.w, 'STATE', state)
    monkeypatch.setattr(check.w, 'RAW', raw)
    unit = 'W16-BIND'
    d = raw / unit
    folder = state / 'blocks' / '42'
    review = dict(unit=unit, attempt=unit)
    pin = write(state / 'reviews' / 'unit.json', review)
    item = dict(**review, review='unit.json', hash=pin)
    plan = write(folder / 'PLAN.json', dict(items=[item]))
    states = {unit: 'complete'}
    write(folder / 'STATUS.json', dict(states=states))
    block = folder / 'BLOCK_DONE.json'
    write(block, dict(states=states, block='42', plan=plan))
    res = write(d / 'RESERVATION.json', dict(block='42', unit=unit, review=item))
    usage = write(d / 'EXECUTE_JOB_USAGE.json', dict(cpu_seconds=3))
    cost = write(d / 'COST.json', dict(cpu_seconds=3, usage_sha256=usage, reservation_sha256=res))
    terminal = d / 'COMPLETE.json'
    write(terminal, dict(unit=unit, review=pin, cost_sha256=cost))
    monkeypatch.setattr(check.w, 'completed', lambda k: d)
    return [dict(path=p.relative_to(tmp_path).as_posix(), digest=check.filehash(p))
            for p in (block, terminal)]


def test_cost_link_and_terminal_identity(attempt):
    block, terminal = attempt
    assert list(check.attempts_for(block)) == list(check.attempts_for(terminal)) == [
        ('W16-BIND', 'BIND', 3, 'complete')]
    write(check.w.RAW / 'W16-BIND' / 'EXECUTE_JOB_USAGE.json', dict(cpu_seconds=4))
    with pytest.raises(ValueError, match='charge'):
        list(check.attempts_for(block))


def test_incomplete_status_and_event_tampering(attempt):
    block, terminal = attempt
    with pytest.raises(ValueError, match='Watcher digest'):
        list(check.attempts_for(dict(terminal, digest='stale')))
    write(check.w.STATE / 'blocks/42/STATUS.json', dict(states={'W16-BIND': 'running'}))
    with pytest.raises(ValueError, match='Incomplete block'):
        list(check.attempts_for(block))


def test_repair_needs_reciprocal_receipt(tmp_path, monkeypatch):
    monkeypatch.setattr(check, 'REPO', tmp_path)
    monkeypatch.setattr(check.w, 'PUB', tmp_path)
    monkeypatch.setattr(check.rr, 'OUT', tmp_path)
    name = 'REPAIR-bind'
    table = tmp_path / 'W16-REPAIR-bind.csv'
    table.write_bytes(b'checked\n')
    row = dict(terminal_sha256='retry', review='review', cpu_seconds=1)
    monkeypatch.setattr(check.filing, 'verified', lambda u: row if u == name else
                        dict(terminal_sha256='counterpart'))
    write(tmp_path / (name + '.json'), dict(row, table_sha256=check.filehash(table)))
    with pytest.raises(ValueError, match='reciprocal-pair correction'):
        check.check_report(name, dict(record=name + '.json'), dict(local=[name], reports=[name]), '', '')


def test_publication_requires_all_exact_bytes(tmp_path, monkeypatch):
    monkeypatch.setattr(check, 'REPO', tmp_path)
    report, table = tmp_path / 'report.md', tmp_path / 'table.csv'
    report.write_bytes(b'checked')
    table.write_bytes(b'counts')
    def entry(f):
        data = f.read_bytes()
        oid = hashlib.sha1(b'blob %d\0' % len(data) + data).hexdigest()
        return f'100644 blob {oid}\t{f.name}\0'
    tree = entry(report)
    monkeypatch.setattr(check, 'git', lambda *args: tree)
    with pytest.raises(ValueError, match='missing'):
        check.verify_tree('a' * 40, [report, table])
    tree += entry(table)
    check.verify_tree('a' * 40, [report, table])
    table.write_bytes(b'changed')
    with pytest.raises(ValueError, match='differs'):
        check.verify_tree('a' * 40, [report, table])
