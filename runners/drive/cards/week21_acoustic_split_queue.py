"""NR scheduling only. See ACOUSTIC_SLICES.md for scope and recovery.

NR-W1 isolated Spark successor. Install only in the approved queue package
under week21_acoustic_queue.py. Retain the NR scheduler verbatim except
the plan identity and disjoint C3 ownership below. No workstation data.
DESIGN CHECK (2026-12-31)
Lessons read: LESSONS §§2–5 and CONTROLS §6.
Gates, null/alternative/direction:
Under the null, leakage must stay below .10 and spurious calls at or below
5 percent each and 9 percent combined. Under the alternative, monotone
recovery must reach 92.5 percent at the middle dose for both plants.
Duplicated successes bias toward admission and missing plants toward a miss.
Both constructions require the serial and sliced streams to agree exactly.
Verdict bands per arm, exhaustive:
Use the three frozen depth decisions. Require exact coverage and parity.
Any missing or changed input stops the handoff. No human data or release.
"""
from collections import deque
import hashlib
import importlib.util
import json
import math
import os
from pathlib import Path
import subprocess
import sys
import time

HERE = Path(__file__).resolve().parent
BASE = HERE.parent / 'geometry-r1'
DEPTH = '5b714330ea55375724bd6e9e9ff23b5a8dfbddaa356b0b9dd3ff2e41014989a9'
SHARDS = '5af998ccb17222c44df443f67e841c721cc990e87d4f752cfe4fb066ce422019'
LEADS = ('c3b', 'crema', 'ravdess', 'c3', 'a2')


def need(test, why):
    if not test:
        raise ValueError(why)


def digest(p):
    need(p.is_file() and not p.is_symlink(), 'Expected regular file')
    return hashlib.sha256(p.read_bytes()).hexdigest()


def read(p):
    return json.loads(p.read_bytes())


def plan(ticket, runner):
    return dict(version='NR-W1', ticket=ticket, width=20, workers=5, threads=1,
                gear=2, gpu=False, primaries_complete=True, readback_verified=True,
                primary_verified=True, release=False, human_fold=False,
                files={'week21_acoustic_queue.py': runner, 'week21_shards.py': SHARDS})


def verify(pin):
    need(HERE.name == 'geometry-r1-nr' and not BASE.is_symlink(), 'Package')
    need(set(p.name for p in HERE.iterdir()) ==
         {'PLAN.json', 'week21_shards.py', 'week21_acoustic_queue.py'}, 'Scheduler scope')
    need({p.name for p in BASE.iterdir()} - {'control'} ==
         {'week20_geometry.py', 'week20_spark.py', 'week20_depth.py', 'TICKET.json'},
         'Depth scope')
    need(digest(HERE/'PLAN.json') == pin and digest(BASE/'week20_depth.py') == DEPTH
         and digest(HERE/'week21_shards.py') == SHARDS, 'Implementation')
    expected = plan(digest(BASE/'TICKET.json'), digest(HERE/'week21_acoustic_queue.py'))
    need(json.dumps(read(HERE/'PLAN.json'), sort_keys=True) ==
         json.dumps(expected, sort_keys=True), 'Unverified plan')
    return expected


def load_module(path):
    spec = importlib.util.spec_from_file_location(path.stem, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def parents(depth, ticket):
    root = BASE.parent/'geometry02/control'
    # C3 belongs exclusively to W. Authenticate its original positive control
    # even though this installation never enumerates its continuation.
    need('c3' not in ticket['jobs'] and 'c3' not in ticket['prefixes']
         and depth.prefix('c3', root/'c3')['worlds'] ==
         '71f420aa89c7bc8f3ff50a9e7408582b651a22173c4da7ddc3af278a268250b9',
         'Wrong C3 allocation or prefix')
    end = read(root/'BLOCK_DONE.json')
    need(not (root/'FAILED.json').exists() and end['ticket'] == depth.PARENT
         and end['release'] is False and set(end['exits']) == set(depth.SOURCES),
         'Missing parent block')
    for k in depth.SOURCES:
        folder = root/k
        status = end['exits'][k]
        need(not (folder/'FAILED.json').exists() and status == read(folder/'EXIT.json')
             and status['exit'] == 0 and status['result'] == digest(folder/'RESULT.json')
             and read(folder/'RESULT.json')['eligible'] is (k == 'c3' or k in ticket['jobs']),
             'Source scope')
        if k in ticket['jobs']:
            depth.verify_parent(k, ticket)


def ranges(shards, jobs):
    keys = [k for k in LEADS if k in jobs]
    need(keys and len(keys) == len(jobs), 'Wrong source set')
    return deque(shards.slices(keys))


def folder(root, job):
    k, lo, hi = job
    return root/k if lo == hi == 2000 else root/k/'slices'/str(lo)


def same(a, b):
    return a['threads'] == b['threads'] == 1 and all(
        a[k] == b[k] > 0 for k in ('pid', 'start_ticks'))


def entries(shards, root, k, pin):
    """Reconstruct every producer and its signed range in canonical order."""
    rows, costs, stamps = [], [], {}
    owners = set()
    for job in shards.slices([k]):
        p = folder(root, job)
        start, last, end = (read(p/name) for name in
                            ('START.json', 'PROGRESS.json', 'EXIT.json'))
        result = read(p/'RESULT.json')
        native = start['native']
        owner = native['pid'], native['start_ticks']
        need(owner not in owners and start['plan'] == pin and start['job'] == list(job)
             and same(native, last['worker']) and same(native, end['native'])
             and end['exit'] == 0 and end['result'] == digest(p/'RESULT.json')
             and end['start'] == digest(p/'START.json')
             and end['progress'] == digest(p/'PROGRESS.json')
             and not (p/'FAILED.json').exists() and last['completed'] == job[2]
             and start['at'] <= last['at'] <= end['at']
             and 0 < end['cpu_seconds'] < math.inf
             and (result['source'], result['start'], result['stop']) == job,
             'Slice identity, cost or coverage')
        owners.add(owner)
        rows.append(result)
        costs.append(end['cpu_seconds'])
        stamps[str(job[1])] = digest(p/'EXIT.json')
    shards.complete(rows, [k])
    return rows, math.fsum(costs), stamps


def work(host, depth, shards, engine, ticket, seal, pin, job, lock_fd):
    import fcntl
    root = host.OUT
    batch = read(root/'START.json')
    need(os.path.samestat(os.fstat(lock_fd), host.LOCK.stat())
         and same(host.identity(os.getppid()), batch['owner'])
         and batch['plan'] == pin and batch['ticket'] == seal['ticket']
         and not (root/'FAILED.json').exists(), 'No live controller')
    fcntl.flock(lock_fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
    k, lo, hi = job
    need(k in ticket['jobs'] and (job in ranges(shards, ticket['jobs'])
         or lo == hi == 2000), 'Dispatch')
    d = folder(root, job)
    start = read(d/'START.json')
    need(start['plan'] == pin and start['job'] == list(job)
         and same(start['native'], host.identity(os.getpid()))
         and not any((d/n).exists() for n in ('RESULT.json', 'EXIT.json', 'FAILED.json')),
         'Wrong worker')

    def pulse(step):
        need(not (root/'HOLD.json').exists() and same(
            host.identity(os.getppid()), batch['owner']), 'Paused or lost controller')
        who = host.identity(os.getpid())
        need(same(start['native'], who), 'Native width')
        host.put(d/'PROGRESS.json', dict(at=time.time(), worker=who, **step))

    parent = ticket['prefixes'][k]
    depth.verify_parent(k, ticket)
    if lo == hi:
        pulse(dict(phase='reduce'))
        rows, cost, stamps = entries(shards, root, k, pin)
        result = shards.merge(depth, k, parent, root/k, rows)
        host.put(d/'SLICES.json', dict(plan=pin, cpu_seconds=cost, receipts=stamps))
    else:
        pulse(dict(completed=lo))
        sealed = dict(seal, source=k, parent=parent)
        result = shards.deep_slice(engine, depth, k, lo, hi, sealed, root/k, pulse)
    need(verify(pin) == seal and depth.check_ticket(seal['ticket']) == ticket,
         'Changed package')
    depth.verify_parent(k, ticket)
    host.put(d/'RESULT.json', result)
    pulse(dict(completed=hi))


def finish(root, job, code, usage, native):
    d = folder(root, job)
    proof = dict(at=time.time(), exit=code, native=native, peak_kib=usage.ru_maxrss,
                 cpu_seconds=usage.ru_utime + usage.ru_stime)
    if code != 0:
        return proof
    for key, name in [('result','RESULT.json'), ('start','START.json'),
                      ('progress','PROGRESS.json')]:
        proof[key] = digest(d/name)
    start, last = read(d/'START.json'), read(d/'PROGRESS.json')
    need(start['job'] == list(job) and same(start['native'], native)
         and same(last['worker'], native) and last['completed'] == job[2]
         and start['at'] <= last['at'] <= proof['at']
         and 0 < proof['cpu_seconds'] < math.inf, 'Incomplete worker')
    if job[1] == 2000:
        proof['slices'] = digest(d/'SLICES.json')
        proof['reduction_cpu'] = proof['cpu_seconds']
        proof['cpu_seconds'] += read(d/'SLICES.json')['cpu_seconds']
    return proof


def allowed(sensor, active, capacity):
    return active < 5 and sensor['avail'] > 16 and sensor['load'] < .88 * capacity


def serve(host, depth, shards, ticket, seal, pin):
    import fcntl
    root = host.OUT
    jobs = ticket['jobs']
    queue = ranges(shards, jobs)
    active, ends = {}, {}
    count = dict.fromkeys(jobs, 0)
    pending_error = []

    def launch(job, lock):
        d = folder(root, job)
        if job[1] != 2000:
            d.mkdir(exist_ok=False)
        with (d/'worker.log').open('xb') as log:
            reader, writer = os.pipe()
            try:
                proc = subprocess.Popen(
                    [sys.executable, '-I', '-B', __file__, 'child', pin, *map(str, job),
                     str(lock.fileno()), str(reader)], pass_fds=(lock.fileno(), reader),
                    stdout=log, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL)
                active[job] = proc, None
                native = host.identity(proc.pid)
                active[job] = proc, native
                need(native['threads'] == 1, 'Worker width')
                host.put(d/'START.json', dict(at=time.time(), job=list(job), native=native,
                                               plan=pin))
                os.write(writer, b'1')
            finally:
                os.close(reader)
                os.close(writer)

    def harvest(wait=False):
        for job, (proc, native) in list(active.items()):
            pid, status, cost = os.wait4(proc.pid, 0 if wait else os.WNOHANG)
            if not pid:
                continue
            proc.returncode = os.waitstatus_to_exitcode(status)
            del active[job]
            d = folder(root, job)
            try:
                proof = finish(root, job, proc.returncode, cost, native)
                need(proc.returncode == 0, 'Nonzero child exit')
                host.put(d/'EXIT.json', proof)
                k = job[0]
                if job[1] == 2000:
                    ends[k] = proof
                else:
                    count[k] += 1
                    if count[k] == 90:
                        queue.appendleft((k, 2000, 2000))
            except Exception as exc:
                pending_error.append((job, type(exc).__name__))
                host.put(d/'FAILED.json', dict(at=time.time(), native=native,
                         reason=type(exc).__name__, exit=proc.returncode,
                         cpu_seconds=cost.ru_utime + cost.ru_stime, peak_kib=cost.ru_maxrss))

    with host.LOCK.open('a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        parents(depth, ticket)
        root.mkdir(exist_ok=False)
        host.put(root/'START.json', dict(ticket=seal['ticket'], plan=pin, jobs=jobs,
                                       owner=host.identity(os.getpid()), at=time.time()))
        try:
            for key in jobs:
                (root/key/'slices').mkdir(parents=True)
            while queue or active:
                harvest()
                need(not pending_error, 'Slice failure')
                sensor = host.sensor()
                while queue and allowed(sensor, len(active), len(os.sched_getaffinity(0))):
                    launch(queue.popleft(), lock)
                    sensor = host.sensor()
                live = {}
                for job, (proc, native) in active.items():
                    who = host.identity(proc.pid)
                    need(same(who, native), 'Live owner or worker width')
                    live[f'{job[0]}-{job[1]}'] = who
                host.put(root/'STATE.json', dict(telemetry=sensor, pending=len(queue),
                         live=live, slices=count, finished=ends))
                if queue or active:
                    time.sleep(5)
            need(set(ends) == set(jobs) and all(n == 90 for n in count.values())
                 and verify(pin) == seal and depth.check_ticket(seal['ticket']) == ticket,
                 'Missing slice or receipt')
            parents(depth, ticket)
            host.sensor()
            host.put(root/'BLOCK_DONE.json', dict(ticket=seal['ticket'], plan=pin,
                     exits=ends, at=time.time(), release=False))
        except BaseException as exc:
            # Retain ownership during drain. Never signal another batch.
            host.put(root/'HOLD.json', dict(at=time.time(), reason=type(exc).__name__,
                                         failures=pending_error, release=False))
            harvest(wait=True)
            host.put(root/'FAILED.json', dict(at=time.time(), reason=type(exc).__name__,
                     failures=pending_error, exits=ends, release=False))
            raise


def main():
    mode, pin, *args = sys.argv[1:]
    need(sys.flags.isolated and sys.dont_write_bytecode and sys.platform == 'linux',
         'Require isolated Linux runtime')
    if mode == 'child':
        need(len(args) == 5, 'Worker arguments')
        pipe = int(args[-1])
        need(os.read(pipe, 1) == b'1', 'No launch receipt')
        os.close(pipe)
    else:
        need(not args and mode in ('check', 'serve'), 'Operation')
    seal = verify(pin)
    depth = load_module(BASE/'week20_depth.py')
    ticket = depth.check_ticket(seal['ticket'])
    host = load_module(BASE/'week20_spark.py')
    shards = load_module(HERE/'week21_shards.py')
    engine = load_module(BASE/'week20_geometry.py')
    need(host.HERE == BASE and depth.ROOT == BASE and host.OUT == BASE/'control'
         and depth.fixture() and shards.fixture() and engine.fixture()
         and host.identity(os.getpid())['threads'] == 1, 'Known answers or native width')
    if mode == 'check':
        need(not host.OUT.exists(), 'Attempt already present')
        parents(depth, ticket)
        print(pin, host.identity(os.getpid()), host.sensor())
    elif mode == 'serve':
        serve(host, depth, shards, ticket, seal, pin)
    else:
        work(host, depth, shards, engine, ticket, seal, pin,
             (args[0], int(args[1]), int(args[2])), int(args[3]))


if __name__ == '__main__':
    main()
