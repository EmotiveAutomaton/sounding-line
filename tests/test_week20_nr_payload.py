"""Only temporary files and counterfactual eligibility, never a real admission."""
import pytest
from tools import week20_nr_payload as p


@pytest.fixture
def prepared(tmp_path, monkeypatch):
    r, g = p.split, p.gate
    monkeypatch.setattr(g, 'OUT', tmp_path/'handoff')
    monkeypatch.setattr(g, 'BRIDGE', tmp_path/'bridge')
    monkeypatch.setattr(r.nr, 'WORK', tmp_path/p.BASE)
    monkeypatch.setattr(r.nr, 'CONTROL', tmp_path/p.NR)
    r.nr.WORK.mkdir()
    g.w.freeze(g.OUT/'ARMED.json', {})
    g.w.freeze(g.BRIDGE/'DONE.json', {})
    g.w.freeze(r.nr.WORK/'ALLOCATION.json', {'only':'workstation'})
    t = dict(jobs=['crema'], prefixes={'crema':{'eligible':True}}, files=r.nr.legacy.code())
    monkeypatch.setattr(r, 'proposal', lambda:t)
    r.prepare_spark()
    proof = g.evidence(t, 'test')
    monkeypatch.setattr(g, 'verify', lambda:proof)
    return proof


def test_payload(prepared):
    proof = p.prepare()
    assert proof == p.prepare()
    root = p.gate.OUT/'payload'
    assert not proof['launched'] and not proof['transferred']
    assert {f.relative_to(root).as_posix() for f in root.rglob('*') if f.is_file()} == {
        'geometry-r1/week20_depth.py','geometry-r1/week20_geometry.py',
        'geometry-r1/week20_spark.py','geometry-r1/TICKET.json',
        'geometry-r1-nr/PLAN.json','geometry-r1-nr/week21_acoustic_queue.py',
        'geometry-r1-nr/week21_shards.py'}
    assert (root/p.NR/'week21_acoustic_queue.py').read_bytes() == p.split.RUNNER.read_bytes()
    (root/p.BASE/'ALLOCATION.json').write_text('{}')
    with pytest.raises(ValueError, match='Package scope'):
        p.prepare()


@pytest.mark.parametrize('jobs', [[], ['c3'], ['a2'], ['crema','crema'], ['unknown']])
def test_refuse_unassigned(prepared, jobs):
    with pytest.raises(ValueError):
        p.bundle(dict(prepared, jobs=jobs))
    assert not (p.gate.OUT/'payload').exists()


def test_changed_bytes(prepared):
    p.prepare()
    file = p.gate.OUT/'payload'/p.NR/'PLAN.json'
    file.write_text('changed')
    with pytest.raises(ValueError, match='Package drift'):
        p.prepare()
    assert file.read_text() == 'changed'


def test_extra_input(prepared):
    prepared['files'][p.BASE]['ALLOCATION.json'] = 'wrong'
    with pytest.raises(ValueError, match='File set'):
        p.prepare()
    assert not (p.gate.OUT/'payload').exists()
