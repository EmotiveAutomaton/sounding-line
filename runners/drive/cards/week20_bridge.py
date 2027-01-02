"""W20 operational receipt transport. W only, one pre-reviewed Spark attempt.
DESIGN CHECK (2026-12-29)
Lessons read: LESSONS §§2–5, CONTROLS §6.
Gates, null/alternative/direction:
Under the null the two receipts agree. Under the alternative stale identity,
changed bytes or partial coverage can reverse admission in either direction.
Verdict bands per arm, exhaustive:
Reject invalid transport, retain a failed or excluded arm, dispatch a valid
arm through the existing supervisor. No scored verdict or release here.
"""
from . import week20_run as w  # establishes single-thread, offline environment
from .week20_run import REPO, LOCAL, need, read, sha, atomic, now
from . import week20_readback as proof
from .week20_source import completed

import base64
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import time
from uuid import uuid4

BATCH = 'geometry02'
B = proof.SPARK / BATCH
MIRROR = B / 'control'
SOURCES = ('c3', 'c3b', 'ravdess', 'crema', 'a2')
# Attested from the six native receipts on B at startup, before any exit.
STARTS = {
    'START.json': '7ef4b28196d5e386312854ce67292e2cc60b9e91cfb0a7324eb8aca6d11d1cc2',
    'a2/START.json': 'c193255e566e5fa286346748eac354fa689e807b11b26dce567450d049434f0f',
    'c3b/START.json': '106600b8eb0752abaccb20e5a9e43093663c846b55fb93ab8ccdc25dd2065bcd',
    'c3/START.json': '8ce72ccc13ae5cfe6fe2b4da0cedf8c8f44c309f9937fa6b04fd253b374270d9',
    'crema/START.json': '05f65dfcb8f7318879a74ebbf0cfac113cfa73301fa1e915086f413567da4a8f',
    'ravdess/START.json': '77d3666827a8d881ff803ddb981d7480078e14b01aa4d23029ceb1abdf1418f4',
}
MANDATORY = set(STARTS) | {'STATE.json'} | {s+'/PROGRESS.json' for s in SOURCES}
MARKS = {'BLOCK_DONE.json', 'FAILED.json'} | {
    s+'/'+name+'.json' for s in SOURCES for name in ('FAILED', 'EXIT')}
SSH = ['ssh', '-T', '-o', 'BatchMode=yes', '-o', 'ConnectTimeout=15',
       '-o', 'StrictHostKeyChecking=yes', 'spark', 'python3 -I -B -']
# A read-only query over the existing secure channel. No installation, shell
# interpolation, arbitrary remote path, study records or remote writes.
QUERY = """
import hashlib, json, base64, time
from pathlib import Path
d = Path.home()/'sounding-line-week20/geometry02/control'
assert d.is_dir() and not d.is_symlink() and not d.parent.is_symlink()
def pack(name):
    p = d/name
    assert not p.is_symlink() and not p.parent.is_symlink() and p.stat().st_size <= 65536
    data = p.read_bytes()
    return [hashlib.sha256(data).hexdigest(), base64.b64encode(data).decode('ascii')]
files = {n:pack(n) for n in required}
files.update({n:pack(n) for n in optional if (d/n).is_file()})
native = {}
if optional:
    for name in required:
        if not name.endswith('START.json'): continue
        r = json.loads(base64.b64decode(files[name][1]))
        pid = int(r.get('native',r.get('owner'))['pid'])
        try:
            st = Path('/proc',str(pid),'stat').read_text().rsplit(')',1)[1].split()
        except FileNotFoundError:
            continue
        native[name] = [int(st[19]),int(st[1]),int(st[17]),int(st[11])+int(st[12])]
print(json.dumps([time.time(),native,files]))
"""


def digest(buf):
    return hashlib.sha256(buf).hexdigest()


def decode(files, required, optional):
    need(required <= files.keys() <= required | optional, 'Receipt allowlist')
    result = {}
    for name, (expected, payload) in files.items():
        raw = base64.b64decode(payload, validate=True)
        need(len(raw) <= 65536 and digest(raw) == expected == STARTS.get(name, expected),
             'Receipt digest or native launch')
        need(type(json.loads(raw)) is dict, 'Receipt format')
        result[name] = raw
    return result


def fetch(source=None):
    if source is None:
        required, optional = MANDATORY, MARKS
    else:
        need(source in SOURCES, 'Source')
        required = worlds(source) | {source+'/RESULT.json', source+'/EXIT.json'}
        optional = set()
    script = f'required={sorted(required)!r}\noptional={sorted(optional)!r}\n' + QUERY
    run = subprocess.run(SSH, input=script, capture_output=True, text=True,
                         timeout=120, check=True, creationflags=subprocess.CREATE_NO_WINDOW)
    stamp, native, files = json.loads(run.stdout)
    return stamp, native, decode(files, required, optional)


def worlds(source):
    return {f'{source}/panel{i:04d}.{j}.json' for i in range(200) for j in range(8)}


def write(name, data):
    p = MIRROR/name
    need(not p.is_symlink() and not p.parent.is_symlink() and not MIRROR.is_symlink(), 'Link')
    if p.exists() and p.name not in ('STATE.json', 'PROGRESS.json'):
        need(sha(p) == digest(data), 'Immutable mirror changed')
        return
    p.parent.mkdir(exist_ok=True, parents=True)
    tmp = p.with_suffix('.'+uuid4().hex+'.tmp')
    tmp.write_bytes(data)
    os.replace(tmp, p)
    need(sha(p) == digest(data), 'Readback')


def check_bundle(k, receipt, bundle):
    x, r = k+'/EXIT.json', k+'/RESULT.json'
    need(worlds(k) | {x,r} == bundle.keys() and receipt == bundle[x], 'Incomplete return')
    done, result = json.loads(receipt), json.loads(bundle[r])
    need(done['exit'] == 0 and done['result'] == digest(bundle[r]) and result['source'] == k
         and result['panels'] == 200 and result['human_fold'] is False and result['release'] is False,
         'Wrong terminal')
    code = read(B/'TICKET.json')['files']['week20_geometry.py']
    for name in worlds(k):
        row = json.loads(bundle[name])
        need(row['code'] == code and row['source'] == k and
             name == f"{k}/panel{row['index']:04d}.{row['arm']}.json", 'World identity')


def snapshot():
    stamp, native, files = fetch()
    start, state = (json.loads(files[t+'.json']) for t in ('START','STATE'))
    owner = start['owner']
    need(start['ticket'] == proof.DIGESTS[BATCH] and start['jobs'] == list(SOURCES)
         and owner['pid'] == read(B/'B_LAUNCH.json')['pid'], 'Batch launch')
    batch = {'BLOCK_DONE.json','FAILED.json'} & files.keys()
    need(len(batch) <= 1, 'Conflicting terminal')
    if not batch:
        need(native['START.json'][0] == owner['start_ticks']
             and 0 <= stamp-state['telemetry']['at'] < 120, 'Supervisor or sensor')
    if 'BLOCK_DONE.json' in batch:
        end = json.loads(files['BLOCK_DONE.json'])
        need(end['ticket'] == start['ticket'] and end['release'] is False and
             end['exits'] == {k:json.loads(files[k+'/EXIT.json']) for k in SOURCES},
             'Batch scope')
    for name in sorted(MANDATORY):
        write(name, files[name])
    status = {}
    for k in SOURCES:
        sn, x, fail = k+'/START.json', k+'/EXIT.json', k+'/FAILED.json'
        p = json.loads(files[k+'/PROGRESS.json'])
        worker = json.loads(files[sn])['native']
        need(all(worker[a] == p['worker'][a] for a in ('pid','start_ticks','threads'))
             and worker['threads'] == 1 and not (fail in files and x in files), 'Worker identity')
        if fail in files:
            write(fail, files[fail])
            status[k] = 'failed on B'
        elif x in files:
            if not (MIRROR/x).exists():
                _, _, bundle = fetch(k)
                check_bundle(k, files[x], bundle)
                for name in sorted(bundle.keys()-{x}):
                    write(name, bundle[name])
            write(x, files[x])  # always last, never publish a partial mirror
            status[k] = 'received'
        elif 'FAILED.json' in batch:
            status[k] = 'batch interrupted'
        else:
            need(native[sn][:3] == [worker['start_ticks'],owner['pid'],1], 'Missing native child')
            status[k] = 'running'
    for name in batch:
        write(name, files[name])
    return dict(at=now(), observed=stamp, status=status, native=native,
                terminal=next(iter(batch),None), release=False)


def pins():
    w.validate()
    need(proof.ticket(BATCH)['jobs'] == list(SOURCES), 'Roster drift')
    paths = [Path(__file__), B/'TICKET.json', B/'B_LAUNCH.json', B/'B_PREFLIGHT.json',
             w.STAGE/'WAVE_INPUT_AUDIT.json', w.STAGE/'MASK_REHEARSAL.json']
    return {m:w.pins(w.package(m)) for m in ('readback','acoustic')} | {
        'local':{p.resolve().relative_to(REPO).as_posix():sha(p) for p in paths}}


def dispatch(k, module, expected):
    need(k in SOURCES and module in ('readback','acoustic'), 'Unexpected action')
    tag = module+'-'+k
    args = [BATCH,k] if module == 'readback' else [k]
    d = w.names(tag)
    if not d.exists():
        need(pins() == expected, 'Review drift')
        need(1 <= w.q.width() <= 5, 'Gear')
        w.prepare(tag,module,args)
        need(read(d/'REVIEW.json')['pins'] == expected[module], 'Changed preparation')
        w.launch(tag)
        return 'submitted'
    rec = read(d/'REVIEW.json')
    need(rec['pins'] == expected[module] and rec['args'] == args and rec['module'] == module
         and rec['tag'] == tag and rec['release'] is False, 'Existing attempt mismatch')
    if (d/'FAILED.json').exists():
        return 'failed on W'
    if (d/'BLOCK_DONE.json').exists():
        need(completed(tag)['source'] == k, 'Terminal source')
        return 'complete'
    need(w.is_same_live_process(read(d/'OWNER.json')['native']), 'Orphaned local attempt')
    return 'active or reserved'


def advance(k, expected):
    state = dispatch(k,'readback',expected)
    if state != 'complete':
        return 'readback '+state
    checked = completed('readback-'+k)
    if not (w.names('acoustic-'+k)/'REVIEW.json').exists():
        need(checked == proof.recount_source(BATCH,k), 'Recount drift')
    if checked['eligible'] is False:
        return 'control held'
    need(checked['eligible'] is True, 'Missing gate')
    return 'acoustic '+dispatch(k,'acoustic',expected)


def watch(d):
    sys.path.insert(0,str(REPO/'tools'))
    from codex_common import atomic_json
    cfgfile = w.STATE/'watch.json'
    cfg = read(cfgfile)
    need(cfg['block_mode'] and cfg['single_pending_wake'] and cfg['owner_idle_requires_work']
         and cfg['owner_idle_seconds'] == 21600, 'Owner wake policy')
    def rel(p):
        return p.relative_to(REPO).as_posix()
    terminals = [rel(d/name) for name in ('DONE.json','FAILED.json')]
    own = dict(native=w.native_identity(),failure_output=rel(d/'SUPERVISOR_FAILED.json'),
               terminal_paths=terminals)
    cfg['process_watches'].append(own)
    # Only failures, the batch end and verified workstation blocks require action.
    urgent = {own['failure_output'],terminals[1]}
    urgent.update(rel(MIRROR/n) for n in MARKS if not n.endswith('/EXIT.json'))
    for k in SOURCES:
        urgent.add(rel(d/(k+'-FAILED.json')))
        for module in ('readback','acoustic'):
            for name in ('BLOCK_DONE.json','FAILED.json'):
                urgent.add(rel(w.names(module+'-'+k)/name))
    paths = urgent | {rel(MIRROR/n) for n in MARKS}
    cfg['paths'] = sorted(set(cfg['paths'])|paths)
    cfg['urgent_paths'] = sorted(set(cfg['urgent_paths'])|urgent)
    atomic_json(cfgfile,cfg)
    back = read(cfgfile)
    need(paths <= set(back['paths']) and urgent <= set(back['urgent_paths']) and
         own in back['process_watches'], 'Missing watcher registration')
    return own


def fixture():
    payload = b'{"v":1}\n'
    f = {'STATE.json':[digest(payload),base64.b64encode(payload).decode('ascii')]}
    need(decode(f,set(f),set()) == {'STATE.json':payload}, 'Byte round trip')
    k = 'c3'
    r, x = k+'/RESULT.json', k+'/EXIT.json'
    data = json.dumps(dict(source=k,panels=200,human_fold=False,release=False)).encode()
    end = json.dumps(dict(exit=0,result=digest(data))).encode()
    code = read(B/'TICKET.json')['files']['week20_geometry.py']
    packet = {f'{k}/panel{i:04d}.{j}.json':json.dumps(dict(
        index=i,arm=j,source=k,code=code)).encode() for i in range(200) for j in range(8)}
    packet.update({r:data,x:end})
    check_bundle(k,end,packet)
    bad_exit = json.dumps(dict(exit=1,result=digest(data))).encode()
    for trial in (lambda:decode(f,{'STATE.json','bad'},set()),
                  lambda:decode(f,set(),set()),
                  lambda:decode({'START.json':f['STATE.json']},{'START.json'},set()),
                  lambda:check_bundle(k,end,packet | {r:data+b' '}),
                  lambda:check_bundle(k,bad_exit,packet | {x:bad_exit}),
                  lambda:check_bundle(k,end,dict(list(packet.items())[1:])),
                  lambda:check_bundle(k,end,packet | {k+'/panel0000.0.json':packet[k+'/panel0000.1.json']})):
        try:
            trial()
        except ValueError:
            continue
        raise ValueError('Fault not detected')
    return proof.fixture() and w.package('acoustic').fixture()


def serve(d, review):
    import msvcrt
    with (B/'HANDOFF.lock').open('a+b') as lock:
        msvcrt.locking(lock.fileno(),msvcrt.LK_NBLCK,1)
        need(sha(d/'REVIEW.json') == review, 'Review pin')
        expected = read(d/'REVIEW.json')['pins']
        need(expected == pins(), 'Validation')
        own = watch(d)
        w.freeze(d/'OWNER.json',dict(at=now(),native=own['native'],review=review))
        attempts = 0
        settled = {}
        while True:
            try:
                snap = snapshot()
            except (subprocess.SubprocessError, OSError, ValueError, KeyError) as exc:
                attempts += 1
                atomic(d/'LAST_ERROR.json',dict(at=now(),error=type(exc).__name__,attempts=attempts))
                if attempts >= 3:
                    raise
                time.sleep(60)
                continue
            attempts = 0
            for k,state in snap['status'].items():
                if state != 'received' or k in settled:
                    continue
                try:
                    decision = advance(k,expected)
                except Exception as exc:
                    import traceback
                    traceback.print_exc()
                    decision = 'local review required'
                    w.freeze(d/(k+'-FAILED.json'),dict(at=now(),source=k,error=type(exc).__name__))
                snap['status'][k] = decision
                if decision in ('control held','acoustic complete','local review required') or decision.endswith('failed on W'):
                    settled[k] = decision
            snap['status'].update(settled)
            snap.update(native_owner=own['native'],review=review)
            atomic(d/'HEALTH.json',snap)
            if snap['terminal'] and all(k in settled or value in ('failed on B','batch interrupted')
                                        for k,value in snap['status'].items()):
                w.freeze(d/'DONE.json',snap)
                return
            time.sleep(90)


def main():
    action,tag,*tail = sys.argv[1:]
    need(re.fullmatch(r'handoff[0-9]{2}',tag), 'Handoff name')
    d = B/tag
    if action == 'start' and not tail:
        for old in B.glob('handoff*/OWNER.json'):
            need(not w.is_same_live_process(read(old)['native']), 'Active handoff')
        review = pins()
        need(fixture() and review == pins(), 'Known answers')
        d.mkdir(exist_ok=False)
        w.freeze(d/'REVIEW.json',dict(at=now(),pins=review,fixture=True,starts=STARTS,release=False))
        with (d/'service.log').open('xb') as log:
            proc = subprocess.Popen([sys.executable,'-B','-m',w.MOD+'bridge','serve',tag,sha(d/'REVIEW.json')],
                stdin=subprocess.DEVNULL,cwd=REPO,stdout=log,stderr=subprocess.STDOUT,
                creationflags=subprocess.CREATE_NO_WINDOW|subprocess.CREATE_NEW_PROCESS_GROUP)
        print(tag,proc.pid)
    elif action == 'serve' and len(tail) == 1:
        try:
            serve(d,tail[0])
        except BaseException as exc:
            w.freeze(d/'FAILED.json',dict(at=now(),error=type(exc).__name__,release=False))
            raise
    else:
        raise ValueError('Action')


if __name__ == '__main__':
    main()
