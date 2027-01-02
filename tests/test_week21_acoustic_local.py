"""Scratch rehearsal of the NR workstation handoff. No archive or live writes."""
import json
from types import SimpleNamespace
import pytest
from runners.drive.cards import week21_acoustic_local as worker


def test_exclusive_claims(tmp_path):
    (tmp_path/'ranges').mkdir()
    jobs = worker.JOBS
    answers = {}
    for index in range(len(jobs)):
        for n in (2, 0, 1):
            d = worker.claim(tmp_path, n, index)
            if d:
                assert index not in answers
                answers[index] = n
    assert len(answers)==90 and [answers[i] for i in range(3)] == [0,1,2]
    assert answers[3] == 2
    assert [i for k,a,b in jobs for i in range(a,b)] == list(range(200,2000))


def test_real_slice_with_known_answers(tmp_path):
    (tmp_path/'ranges').mkdir()
    output = tmp_path/'verified'
    d = worker.claim(tmp_path, 0, 0)
    calls = []
    parent = dict(counts=[10,8,170,185,195,164,185,200], eligible=True,
                  leakage=.05, worlds='constructed')
    def panel(k,i,j,dose,pulse):
        pulse(1,2)
        calls.append((k,i,j,dose))
        return dict(call=int(j>=2), stable=10., void=.4, corner=.2, tail=.1,
                    leakage=0., deblur=.1)
    engine = SimpleNamespace(__file__=worker.engine.__file__, DOSES=worker.engine.DOSES,
                             panel=panel, persist=worker.engine.persist)
    job = worker.JOBS[0]
    def run(path):
        return worker.calculate(path,job,parent,dict(tag='fixture'),output,lambda _:None,engine)
    assert run(d) == worker.sha(d/'SLICE.json')
    row = worker.read(d/'SLICE.json')['result']
    assert row['counts']==[0,0]+[20]*6 and len(set(calls))==160
    assert len(list(output.glob('*.json')))==160
    assert {i for _,i,_,_ in calls}==set(range(200,220))
    with pytest.raises(ValueError,match='Duplicate'):
        run(d)
    other = tmp_path/'retry'
    other.mkdir()
    with pytest.raises(ValueError,match='Unowned checkpoint'):
        run(other)
    p = output/'panel0200.0.json'
    p.write_text(json.dumps(dict(worker.read(p),source='a2')))
    with pytest.raises(ValueError,match='identity'):
        worker.DEPTH.collect('c3', output, 200,220,[0]*8,0.)
    assert len(calls)==160


def test_allocation_is_exclusive(tmp_path, monkeypatch):
    p = tmp_path/'ALLOCATION.json'
    monkeypatch.setattr(worker, 'ALLOC', p)
    monkeypatch.setattr(worker.nr,'WORK',tmp_path)
    p.write_text(json.dumps(worker.allocation()))
    worker.verify_allocation()
    other = tmp_path/'TICKET.json'
    other.write_text(json.dumps(dict(jobs=['crema'],prefixes={'crema':{}})))
    worker.verify_allocation()
    for jobs, prefixes in [(['c3'],{}), ([],{'c3':{}})]:
        other.write_text(json.dumps(dict(jobs=jobs,prefixes=prefixes)))
        with pytest.raises(ValueError,match='Overlapping'):
            worker.verify_allocation()
    p.write_text('{}')
    with pytest.raises(ValueError,match='allocation'):
        worker.verify_allocation()


def test_full_slots_protect_callbacks():
    room = worker.op.room
    assert room(2,['W21']*2,8,5)
    assert not room(3,['W21']*3,8,5)
    assert not room(2,['W21']*2+['peer']*4,8,5)
    assert room(4,['W21']*2+['W20']*2,8,5)
