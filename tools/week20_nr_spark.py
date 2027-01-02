"""Owner-invoked NR-W1 admission after the automatic W callback.

Use check only after independent review of the seven approved files and
deployment authority. Start requires a second explicit invocation against
the reviewed preflight. Nothing here is called by the waiting process.
"""
import base64
import json
import subprocess
import sys
import time

from tools import week20_nr_payload as payload

gate = payload.gate
need, sha, read, w = gate.need, gate.sha, gate.read, gate.w
READY = gate.OUT/'SPARK_ADMISSION.json'
PREFLIGHT = gate.OUT/'NATIVE_CHECK.json'
RUN = gate.OUT/'dispatch01'
END = ('BLOCK_DONE.json', 'FAILED.json', 'MONITOR_FAILED.json')
SENSOR = gate.split.DEPTH.SENSOR


# In-memory SSH control, with a fixed host, executable, two destinations and
# seven names. Only reviewed synthetic package bytes cross from W. All
# status reads are bounded. No checkout sync, remote edits or automatic retry.
REMOTE = r"""
import base64, fcntl, hashlib, importlib.util, json, os, subprocess, sys, time
from pathlib import Path
def need(ok, msg):
    if not ok: raise RuntimeError(msg)
def sha(p):
    need(p.is_file() and not p.is_symlink(), 'File scope')
    return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):
    need(not p.is_symlink() and p.stat().st_size <= 65536, 'Receipt')
    return json.loads(p.read_bytes())
def checked_dir(d):
    need(d.is_dir() and d.resolve() == d, 'Directory')
def same(a, b):
    return (a['pid'], a['start_ticks'], a['threads']) == (b['pid'], b['start_ticks'], 1)
def inspect():
    for terminal in ('FAILED.json', 'HOLD.json'):
        if (out/terminal).exists():
            return dict(failure=terminal, receipt=read(out/terminal))
    start = read(out/'START.json')
    need(start['ticket']==ticket and start['plan']==pin and start['jobs']==jobs
         and same(start['owner'], native), 'Supervisor')
    end = out/'BLOCK_DONE.json'
    state = read(out/'STATE.json')
    exits = {k:read(out/k/'EXIT.json') for k in jobs if (out/k/'EXIT.json').exists()}
    if end.exists():
        final = read(end)
        need(final['ticket']==ticket and final['plan']==pin and final['release'] is False
             and set(exits)==set(jobs) and exits==final['exits'], 'Scope')
        return dict(start=start, exits=exits, done=final)
    ident = host.identity(native['pid'])
    need(same(ident,native) and len(state['live'])<=5 and
         0 <= time.time()-state['telemetry']['at'] < 180, 'Supervisor or sensor')
    fd = Path('/proc',str(native['pid']),'fd')
    need(any(p.resolve()==host.LOCK for p in fd.iterdir()), 'Lock handle')
    active = {}
    for tag, who in state['live'].items():
        pid = who['pid']
        try:
            stat = Path('/proc',str(pid),'stat').read_text().rsplit(')',1)[1].split()
            if stat[0]=='Z': continue
            actual = host.identity(pid)
        except FileNotFoundError:
            continue  # between harvest and the next state
        need(int(stat[1])==native['pid'] and same(actual,who), 'Worker identity or threads')
        active[tag]=actual
    return dict(start=start, exits=exits, state=state, workers=active, supervisor=ident)

def run():
    need(mode in ('check','start','observe'), 'Operation')
    checked_dir(home)
    checked_dir(parent)
    checked_dir(parent/'control')
    need(not (parent/'control/FAILED.json').exists()
         and sha(parent/'control/BLOCK_DONE.json')==original
         and sha(parent/'week20_spark.py')==sensor, 'Wrong parent')
    if mode=='observe':
        return inspect()
    need(not out.exists() and not log.exists() and not host.LOCK.is_symlink(), 'Prior launch')
    names={'geometry-r1':{'TICKET.json','week20_spark.py','week20_depth.py','week20_geometry.py'},
           'geometry-r1-nr':{'PLAN.json','week21_acoustic_queue.py','week21_shards.py'}}
    need({k:set(v) for k,v in pins.items()}==names, 'File list')
    with host.LOCK.open('r+') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        def resources():
            obs=host.sensor()
            need(obs['avail']>16 and obs['load']<.88*len(os.sched_getaffinity(0)), 'Busy host')
            return obs
        resources()
        present=[(home/name).exists() for name in names]
        if not any(present):
            need(mode=='check', 'No preflight')
            for key, paths in names.items():
                folder=home/key
                folder.mkdir(mode=0o700)
                for name in paths:
                    buf=base64.b64decode(blobs[key][name],validate=True)
                    need(hashlib.sha256(buf).hexdigest()==pins[key][name], 'Transport')
                    with (folder/name).open('xb') as f: f.write(buf)
        for key, paths in names.items():
            folder=home/key
            checked_dir(folder)
            need(set(p.name for p in folder.iterdir())==paths and
                 all(sha(folder/name)==pins[key][name] for name in paths), 'Package drift')
        checks=[]
        for folder, code, digest in ((base,'week20_depth.py',ticket),(nr,'week21_acoustic_queue.py',pin)):
            result=subprocess.check_output([sys.executable,'-I','-B',code,'check',digest],
                                           cwd=folder,stdin=subprocess.DEVNULL,text=True)
            need(result.startswith(digest+' '), 'Native check')
            checks.append(result.strip())
        receipt=dict(files=pins,checks=checks,limits=resources(),jobs=jobs)
    if mode=='start':
        with log.open('xb') as stream:
            proc=subprocess.Popen([sys.executable,'-I','-B','week21_acoustic_queue.py','serve',pin],
                                  cwd=nr, start_new_session=True, stdin=subprocess.DEVNULL,
                                  stdout=stream,stderr=subprocess.STDOUT)
            receipt['native']=host.identity(proc.pid)
    return receipt

os.umask(0o077)
mode,pins,jobs,original,sensor,blobs,native=request
home=Path.home()/'sounding-line-week20'
parent,base,nr=(home/k for k in ('geometry02','geometry-r1','geometry-r1-nr'))
out=base/'control'
log=home/'geometry-r1-nr.log'
ticket,pin=pins['geometry-r1']['TICKET.json'],pins['geometry-r1-nr']['PLAN.json']
checked_dir(parent)
need(sha(parent/'week20_spark.py')==sensor,'Host code')
spec=importlib.util.spec_from_file_location('host',parent/'week20_spark.py')
host=importlib.util.module_from_spec(spec)
spec.loader.exec_module(host)
print(json.dumps(run(),allow_nan=False))
"""


def contact(mode, proof, blobs=None, native=None):
    args = [mode, proof['files'], proof['jobs'], proof['original'], SENSOR, blobs, native]
    source = 'import json\nrequest=json.loads(' + repr(json.dumps(args)) + ')\n' + REMOTE
    proc = subprocess.run(gate.bridge.SSH, input=source, capture_output=True, check=True,
                          text=True, timeout=180, creationflags=subprocess.CREATE_NO_WINDOW)
    return json.loads(proc.stdout)


def check_proof():
    need(READY.is_file() and not RUN.exists(), 'Need fresh W disposition')
    proof = gate.verify()
    payload.bundle(proof)
    return proof


def checked(result, proof):
    need(result['files'] == proof['files'] and result['jobs'] == proof['jobs']
         and len(result['checks']) == 2 and result['limits']['avail'] > 16
         and result['limits']['disk'] > 20, 'Native admission')
    return result


def check(pin):
    need(sha(READY) == pin and not PREFLIGHT.exists(), 'Wrong or repeated admission')
    proof = check_proof()
    blobs = {k:{name:base64.b64encode(buf).decode('ascii') for name,buf in files.items()}
             for k,files in payload.bundle(proof).items()}
    receipt = checked(contact('check',proof,blobs), proof)
    need('native' not in receipt, 'Unexpected launch')
    w.freeze(PREFLIGHT, dict(at=w.now(), ready=pin, operator=sha(__file__),
                             bundle=sha(payload.__file__), native_check=receipt))
    print(sha(PREFLIGHT))


def register(native, jobs):
    before = sha(gate.CFG)
    cfg = read(gate.CFG)
    need(cfg['single_pending_wake'] and cfg['block_mode'] and cfg['queue_transport']=='native-api',
         'Watcher policy')
    watch = dict(native=native, terminal_paths=[gate.relative(RUN/name) for name in END],
                 failure_output=gate.relative(RUN/'SUPERVISOR_FAILED.json'))
    alerts = {watch['failure_output'], *watch['terminal_paths'], gate.relative(RUN/'HOLD.json')}
    milestones = {gate.relative(RUN/k/'EXIT.json') for k in jobs}
    cfg['paths'] = sorted(set(cfg['paths']) | alerts | milestones)
    cfg['urgent_paths'] = sorted(set(cfg['urgent_paths']) | alerts)
    cfg['process_watches'].append(watch)
    need(before == sha(gate.CFG), 'Concurrent watcher edit')
    gate.atomic_json(gate.CFG,cfg)
    need(read(gate.CFG) == cfg, 'Monitor registration')


def monitor(proof, native):
    failures = 0
    while True:
        try:
            obs = contact('observe',proof,native=native)
        except (OSError, ValueError, subprocess.SubprocessError) as exc:
            failures += 1
            w.atomic(RUN/'TRANSPORT.json',dict(at=w.now(), retries=failures,error=type(exc).__name__))
            if failures >= 3:
                raise
            time.sleep(30)
            continue
        failures = 0
        if 'failure' in obs:
            need(obs['failure'] in ('HOLD.json','FAILED.json'), 'Unknown failure')
            w.freeze(RUN/obs['failure'],obs['receipt'])
            if obs['failure']=='FAILED.json':
                return
        else:
            need(set(obs['exits']) <= set(proof['jobs']), 'Unexpected source')
            for key, receipt in obs['exits'].items():
                w.freeze(RUN/key/'EXIT.json',receipt)
            w.atomic(RUN/'HEALTH.json',dict(at=w.now(), observation=obs))
            if 'done' in obs:
                need(not (RUN/'HOLD.json').exists() and set(obs['exits']) == set(proof['jobs']),
                     'Conflicting or partial terminal')
                w.freeze(RUN/'BLOCK_DONE.json',obs['done'])
                return
        time.sleep(90)


def start(pin):
    need(sha(PREFLIGHT) == pin, 'Preflight pin')
    proof = check_proof()
    check_record = read(PREFLIGHT)
    need(check_record['ready'] == sha(READY) and check_record['operator'] == sha(__file__)
         and check_record['bundle'] == sha(payload.__file__), 'Admission drift')
    checked(check_record['native_check'],proof)
    RUN.mkdir(exist_ok=False)
    try:
        me = w.native_identity()
        register(me,proof['jobs'])
        w.freeze(RUN/'OWNER.json',dict(at=w.now(),native=me,check=pin,thread=gate.watcher()))
        # Refuse uncertainty. A lost SSH response is not a reason to start twice.
        receipt = checked(contact('start',proof),proof)
        w.freeze(RUN/'LAUNCH.json',receipt)
        monitor(proof,receipt['native'])
    except BaseException as exc:
        w.freeze(RUN/'MONITOR_FAILED.json',dict(at=w.now(),error=type(exc).__name__,release=False))
        raise


if __name__ == '__main__':
    need(len(sys.argv)==3 and sys.argv[1] in ('check','start') and w.os.name=='nt', 'Operation')
    (check if sys.argv[1]=='check' else start)(sys.argv[2])
