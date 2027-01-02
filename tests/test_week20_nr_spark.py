"""Offline tests. No SSH, live claims, native Spark directories or production worlds."""
import base64
import hashlib
import json
from pathlib import Path
from types import SimpleNamespace
import sys

import pytest

from tools import week20_nr_spark as op


def digest(data):
    return hashlib.sha256(data).hexdigest()


@pytest.fixture
def sandbox(tmp_path,monkeypatch):
    # Run the same transport logic in a test directory. Replace native
    # operations only. Do not import any remote program or use an actual lock.
    home = tmp_path/'sounding-line-week20'
    parent = home/'geometry02'
    (parent/'control').mkdir(parents=True)
    (parent/'control/BLOCK_DONE.json').write_bytes(b'{}')
    (tmp_path/'worker.lock').touch()
    sensor = b"""
from pathlib import Path
LOCK = Path(__file__).parents[2]/'worker.lock'
def sensor(): return dict(avail=18,disk=25,load=0)
def identity(pid): return dict(pid=pid,start_ticks=42,threads=1)
"""
    (parent/'week20_spark.py').write_bytes(sensor)
    files = {
        op.payload.BASE:{n:b'fixture' for n in ('TICKET.json','week20_spark.py','week20_depth.py',
                                                'week20_geometry.py')},
        op.payload.NR:{n:b'fixture' for n in ('PLAN.json','week21_acoustic_queue.py','week21_shards.py')}}
    pins = op.payload.hashes(files)
    blobs = {k:{name:base64.b64encode(data).decode('ascii') for name,data in rows.items()}
             for k,rows in files.items()}
    calls = []
    def check(argv, **kw):
        assert argv[1:3]==['-I','-B'] and argv[4]=='check'
        calls.append((kw['cwd'].name,argv[3],argv[4]))
        return argv[5]+' OK'
    def start(argv, **kw):
        assert kw['start_new_session'] and kw['cwd'].name==op.payload.NR
        assert argv[1:5]==['-I','-B','week21_acoustic_queue.py','serve']
        calls.append((kw['cwd'].name,argv[3],argv[4]))
        return SimpleNamespace(pid=44)
    lock = SimpleNamespace(LOCK_EX=1,LOCK_NB=2,flock=lambda f,opt:None)
    monkeypatch.setitem(sys.modules,'fcntl',lock)
    monkeypatch.setattr(op.subprocess,'check_output',check)
    monkeypatch.setattr(op.subprocess,'Popen',start)
    monkeypatch.setattr(op.w.os,'sched_getaffinity',lambda pid:range(8),raising=False)
    monkeypatch.setattr(op.w.os,'umask',lambda n:None)
    monkeypatch.setattr(sys,'dont_write_bytecode',True)
    monkeypatch.setattr(Path,'home',classmethod(lambda cls:tmp_path))
    def run(mode, receipt=None):
        answers = []
        req = [mode,pins,['crema'],digest(b'{}'),digest(sensor),
               blobs if mode=='check' else None,receipt]
        exec(compile(op.REMOTE,'<fake B>','exec'),{'request':req,'print':answers.append})
        return json.loads(answers[0])
    return run, calls, lock, home, pins


def test_host_boundary(sandbox):
    run, calls, lock, home, pins = sandbox
    with pytest.raises(RuntimeError):
        run('start')
    assert not calls
    assert run('check')['files']==pins
    assert [c[-1] for c in calls] == ['check','check']
    native = run('start')['native']
    assert native['pid']==44
    assert [c[-1] for c in calls] == ['check','check','check','check','serve']
    with pytest.raises(RuntimeError):
        run('start')
    root = home/op.payload.BASE/'control'
    (root/'crema').mkdir(parents=True)
    first = dict(jobs=['crema'], ticket=pins[op.payload.BASE]['TICKET.json'],
                 plan=pins[op.payload.NR]['PLAN.json'], owner=native)
    op.w.freeze(root/'START.json',first)
    op.w.freeze(root/'STATE.json',{})
    op.w.freeze(root/'crema/EXIT.json',{'exit':0})
    op.w.freeze(root/'BLOCK_DONE.json',dict(first,exits={'crema':{'exit':0}},release=False))
    assert run('observe',native)['done']['release'] is False
    op.w.freeze(root/'HOLD.json',{})
    assert run('observe',native)['failure']=='HOLD.json'
    op.w.freeze(root/'FAILED.json',{})
    assert run('observe',native)['failure']=='FAILED.json'


def test_locked_host(sandbox):
    run, calls, lock, home, pins = sandbox
    def busy(fd,flags):
        raise BlockingIOError
    lock.flock = busy
    with pytest.raises(BlockingIOError):
        run('check')
    assert not calls and not (home/op.payload.BASE).exists()


def test_host_drift(sandbox):
    run, calls, lock, home, pins = sandbox
    run('check')
    (home/op.payload.NR/'PLAN.json').write_bytes(b'changed')
    with pytest.raises(RuntimeError):
        run('start')
    assert all(c[-1]!='serve' for c in calls)


def test_no_remote_without_gate(monkeypatch,tmp_path):
    monkeypatch.setattr(op,'READY',tmp_path/'SPARK_ADMISSION.json')
    monkeypatch.setattr(op,'PREFLIGHT',tmp_path/'NATIVE_CHECK.json')
    monkeypatch.setattr(op,'RUN',tmp_path/'dispatch')
    monkeypatch.setattr(op,'contact',lambda *a,**kw:pytest.fail('early contact'))
    for fn in (op.check,op.start):
        with pytest.raises((FileNotFoundError,ValueError)):
            fn('premature')
    assert not op.RUN.exists()


def test_watch_precedes_start(tmp_path,monkeypatch):
    monkeypatch.setattr(op,'READY',tmp_path/'SPARK_ADMISSION.json')
    monkeypatch.setattr(op,'PREFLIGHT',tmp_path/'NATIVE_CHECK.json')
    monkeypatch.setattr(op,'RUN',tmp_path/'dispatch')
    monkeypatch.setattr(op.gate,'CFG',tmp_path/'watch.json')
    monkeypatch.setattr(op.gate,'watcher',lambda:'owner')
    monkeypatch.setattr(op.gate,'relative',lambda p:p.relative_to(tmp_path).as_posix())
    monkeypatch.setattr(op.w,'native_identity',lambda:{'pid':19})
    op.w.freeze(op.gate.CFG,dict(single_pending_wake=True,block_mode=True,queue_transport='native-api',
                               paths=[],urgent_paths=[],process_watches=[]))
    proof = dict(jobs=['crema'],files={})
    op.w.freeze(op.READY,proof)
    monkeypatch.setattr(op.gate,'verify',lambda:proof)
    monkeypatch.setattr(op.payload,'bundle',lambda x:{})
    actions = []
    def contact(mode,*a,**kw):
        actions.append(mode)
        rec = dict(proof,checks=['base','split'],limits={'avail':20,'disk':32})
        if mode=='check':
            return rec
        cfg = op.read(op.gate.CFG)
        assert 'dispatch/crema/EXIT.json' in cfg['paths']
        assert 'dispatch/HOLD.json' in cfg['urgent_paths']
        assert 'dispatch/BLOCK_DONE.json' in cfg['urgent_paths']
        assert cfg['process_watches'][0]['native']['pid']==19
        if mode=='start':
            return dict(rec,native={'pid':45})
        return dict(done={'release':False},exits={'crema':{'exit':0}})
    monkeypatch.setattr(op,'contact',contact)
    op.check(op.sha(op.READY))
    pin=op.sha(op.PREFLIGHT)
    with pytest.raises(ValueError):
        op.start('stale')
    op.start(pin)
    with pytest.raises(ValueError):
        op.start(pin)
    assert actions==['check','start','observe']
    assert op.read(op.RUN/'BLOCK_DONE.json')=={'release':False}
