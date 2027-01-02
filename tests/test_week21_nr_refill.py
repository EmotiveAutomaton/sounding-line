"""Rehearse staggered exits on the NR-W1 controller, without real jobs or hosts.

The controller, job queue, admission decision, reducer dependencies and
claim directories are real. The OS, elapsed time, receipts and workload
are synthetic. Native admission and all scientific checks are separate.
"""
from collections import Counter
import os
from types import SimpleNamespace
import sys

import pytest

from runners.drive.cards import week21_acoustic_split_queue as scheduler
from runners.drive.cards import week21_shards as shards


@pytest.mark.parametrize('sources', [('ravdess',), ('ravdess','crema','c3b')])
@pytest.mark.parametrize('hold', [None, 'memory', 'load'])
def test_fill_freed_positions(tmp_path, monkeypatch, sources, hold):
    """Two workers finish early. A brief load/memory hold can delay refill."""
    tick = 0
    active, seen, samples = {}, set(), []
    exits = Counter()
    terminal = []
    ticket = dict(jobs=list(sources))
    seal = scheduler.plan('fixture', 'review')
    expected = set(shards.slices(sources)) | {(k,2000,2000) for k in sources}

    def launch(argv, **_):
        k, lo, hi = argv[6], int(argv[7]), int(argv[8])
        job = (k,lo,hi)
        assert job in expected and job not in seen
        assert len(active) < 5
        if lo==hi:
            assert exits[k]==90
        seen.add(job)
        pid = 1000+len(seen)
        # The initial two finish at tick 1. Keep the other three alive
        # through tick 5. Thereafter give all slices unequal durations.
        duration = (1 if pid<=1002 else 6) if pid<=1005 else 1+pid%4
        active[pid] = (job,tick+duration)
        return SimpleNamespace(pid=pid, returncode=None)

    def wait(pid, flags):
        job, due = active[pid]
        if due>tick and flags:
            return 0,0,None
        del active[pid]
        if job[1]!=job[2]:
            exits[job[0]] += 1
        return pid,0,None

    def sensor():
        return dict(avail=16 if tick==1 and hold=='memory' else 32,
                    load=10 if tick==1 and hold=='load' else 1)

    def advance(_):
        nonlocal tick
        tick += 1
        assert tick<500, 'Controller stalled'

    def put(path, record):
        if path.name=='STATE.json':
            pids = {p['pid'] for p in record['live'].values()}
            assert pids==set(active)
            if record['pending'] and not (hold and tick==1):
                assert len(pids)==5, 'An admissible range waited next to an idle worker'
            samples.append(pids)
        if path.name=='BLOCK_DONE.json':
            terminal.append(record)

    host = SimpleNamespace(OUT=tmp_path/'control',LOCK=tmp_path/'worker.lock',
                           sensor=sensor, put=put,
                           identity=lambda pid:dict(pid=pid,start_ticks=pid+1,threads=1))
    platform = SimpleNamespace(getpid=os.getpid, pipe=os.pipe, close=os.close, write=os.write,
                               wait4=wait, waitstatus_to_exitcode=int, WNOHANG=1,
                               sched_getaffinity=lambda _:range(10))
    monkeypatch.setitem(sys.modules,'fcntl',SimpleNamespace(LOCK_NB=2,LOCK_EX=1,flock=lambda *_:None))
    monkeypatch.setattr(scheduler,'os',platform)
    monkeypatch.setattr(scheduler,'time',SimpleNamespace(time=lambda:tick,sleep=advance))
    monkeypatch.setattr(scheduler,'subprocess',SimpleNamespace(Popen=launch,STDOUT=-2,DEVNULL=-3))
    monkeypatch.setattr(scheduler,'finish',lambda *_:dict(exit=0))
    monkeypatch.setattr(scheduler,'verify',lambda _:seal)
    monkeypatch.setattr(scheduler,'parents',lambda *_:None)
    depth = SimpleNamespace(check_ticket=lambda _:ticket)
    scheduler.serve(host,depth,shards,ticket,seal,'fixture-plan')

    original = {1001,1002,1003,1004,1005}
    survivors = {1003,1004,1005}
    assert samples[0]==original
    if hold:
        assert samples[1]==survivors
    assert samples[2 if hold else 1]==survivors|{1006,1007}
    assert seen==expected and not active
    assert len(terminal)==1 and set(terminal[0]['exits'])==set(sources)
