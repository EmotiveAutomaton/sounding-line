"""Local-only fixtures for the actual W wait and the existing single-owner watcher."""
import json
import os
from pathlib import Path
import subprocess
import sys
import time

import pytest

from tools import week20_nr_handoff as h


def terminal(*jobs):
    status = {k: 'control held' for k in h.bridge.SOURCES}
    status.update({k: 'acoustic complete' for k in ('c3', *jobs)})
    return dict(terminal='BLOCK_DONE.json', native_owner='W', review=h.REVIEW,
                status=status, release=False)


@pytest.mark.parametrize('jobs', [(), ('crema',), h.POSSIBLE])
def test_verified_complement(tmp_path, monkeypatch, jobs):
    monkeypatch.setattr(h, 'BRIDGE', tmp_path)
    monkeypatch.setattr(h, 'OUT', tmp_path)
    monkeypatch.setattr(h, 'watcher', lambda: 'owner')
    monkeypatch.setattr(h, 'pins', lambda: 'pins')
    monkeypatch.setattr(h.w, 'names', lambda k: tmp_path/k)
    monkeypatch.setattr(h.split.old, 'remote_block', lambda *a: 'original')
    monkeypatch.setattr(h.split.old, 'receipt', lambda k: (None, k))
    monkeypatch.setattr(h.split.nr, 'WORK', tmp_path/'geometry-r1')
    monkeypatch.setattr(h.split.nr, 'CONTROL', tmp_path/'geometry-r1-nr')
    h.split.nr.WORK.mkdir()
    armed = dict(thread='owner', bridge='W', pins='pins')
    data = terminal(*jobs)
    for name, value in [('ARMED', armed), ('DONE', data), ('HEALTH', data)]:
        (tmp_path/(name+'.json')).write_text(json.dumps(value))
    t = dict(jobs=list(jobs), prefixes={k:{} for k in jobs}, files={'synthetic.py':'pin'})
    monkeypatch.setattr(h.split, 'proposal', lambda: t)
    # Use the original W-only ticket writer and the actual checked plan.
    result = h.prepare(armed)
    assert result['jobs'] == list(jobs) and not result['launched']
    assert bool(result['files']) == bool(jobs)
    path = tmp_path / h.TERMINALS[0 if jobs else 1]
    path.write_text(json.dumps(result))
    assert h.verify() == result
    if jobs:
        with pytest.raises(ValueError, match='Prior Spark attempt'):
            h.prepare(armed)
    data['status']['crema'] = 'running'
    (tmp_path/'DONE.json').write_text(json.dumps(data))
    with pytest.raises(ValueError):
        h.verify()


@pytest.mark.parametrize('field,value', [('terminal', None), ('terminal', 'FAILED.json'),
                                         ('native_owner', 'reused'), ('review', 'changed'),
                                         ('release', True)])
def test_bad_return(field, value):
    with pytest.raises(ValueError):
        h.check_final(dict(terminal(), **{field:value}), 'W')


@pytest.mark.parametrize('source,state', [('c3', 'control held'), ('a2', 'acoustic complete'),
                                          ('crema', 'readback active'), ('ravdess', 'failed on W'),
                                          ('c3b', 'local review required')])
def test_incomplete_or_overlapping(source, state):
    x = terminal()
    x['status'][source] = state
    with pytest.raises(ValueError):
        h.check_final(x, 'W')


@pytest.mark.skipif(os.name != 'nt', reason='Windows process handle')
@pytest.mark.parametrize('code', [0, 1])
def test_native_join(code):
    import _winapi
    with subprocess.Popen([sys.executable, '-I', '-B', '-c',
                           f'input(); raise SystemExit({code})'], stdin=subprocess.PIPE,
                          creationflags=subprocess.CREATE_NO_WINDOW) as child:
        try:
            native = h.w.native_identity(child.pid)
            with pytest.raises(ValueError):
                h.open_owner(dict(native, created_ticks=0))
            handle = h.open_owner(native)
        finally:
            child.stdin.write(b'go\n')
            child.stdin.flush()
        try:
            if code:
                with pytest.raises(ValueError):
                    h.join(handle)
            else:
                h.join(handle)
        finally:
            _winapi.CloseHandle(handle)


@pytest.mark.parametrize('event', [*h.TERMINALS, 'SUPERVISOR_FAILED.json'])
def test_watched_handoff(tmp_path, monkeypatch, event):
    monkeypatch.syspath_prepend(str(h.w.REPO / 'tools'))
    import codex_watch as cw
    monkeypatch.setattr(h.w, 'REPO', tmp_path)
    config = dict(block_mode=True, single_pending_wake=True, owner_idle_requires_work=True,
                  queue_transport='native-api', owner_idle_seconds=21600, paths=['other'],
                  urgent_paths=['other'], process_watches=[], codex='fake')
    root = tmp_path/'attempt'
    root.mkdir()
    native = {'pid':111}
    cfg = h.settings(config, root, native)
    assert cfg == h.settings(cfg, root, native) and 'other' in cfg['urgent_paths']
    with pytest.raises(ValueError):
        h.settings(cfg, root, {'pid':222})
    monkeypatch.setattr(cw, 'native_identity', lambda pid: native)
    state = tmp_path/'state'
    now = time.time()
    with cw.database(state) as db:
        cw.put(db, 'owner', 'owner')
        cw.put(db, 'owner_phase', 'active')
        cw.put(db, 'owner_seen', now)
        # An older delivered study is awaiting publication. Keep it unacknowledged.
        old = cw.add_event(db, 'prior.json', 'old', now - 300)
        db.execute("UPDATE events SET state='queued',queue_id='past' WHERE id=?", (old,))
        db.execute("INSERT INTO deliveries VALUES (?,?,?)", (old,now - 100,'owner'))
        cw.put(db, 'native_queue_reconciliation', dict(at=now, present=[], unrecognized_wakes=[]))
    args = dict(state=state, repo=tmp_path, now=now)
    assert not cw.scan(cfg, **args)
    if event == 'SUPERVISOR_FAILED.json':
        monkeypatch.setattr(cw, 'native_identity', lambda pid: None)
    else:
        (root/event).write_text('{}')
    assert len(cw.scan(cfg, **args)) == 1
    messages = []
    args['native_sender'] = lambda *a: messages.append(a[4]) or 'one'
    assert cw._deliver(cfg, **args) == 'owner-active'
    with cw.database(state) as db:
        cw.put(db, 'owner_phase', 'idle')
    assert cw._deliver(cfg, **args) == 'queued'
    assert cw._deliver(cfg, **args) == 'awaiting-acknowledgement'
    assert len(messages) == 1 and event in messages[0]
    assert len(cw.status(state)['events']) == 2
