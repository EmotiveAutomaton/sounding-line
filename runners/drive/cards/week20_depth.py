"""Week 20 R1 • Dimension-only acoustic continuation from a verified parent.

DESIGN CHECK (2026-12-29)
Lessons read: LESSONS §§2–5 and CONTROLS §6.
Gates, null/alternative/direction:
Under the null, spurious selection stays below the individual and joint
maxima. Under the alternative, sparse and switching recovery must each
increase or stay level and reach 92.5 percent at the middle dose. Excess
null calls or leakage bias toward a positive claim. Loss of a planted world
or loss of recovery can conceal a real contrast.
Verdict bands per arm, exhaustive:
At 200, 1000, 2000 use the inclusive 5 percent and 9 percent of panel-count
limits for each and combined nulls. Require leakage strictly below .10 at
each depth. A miss holds the dependent comparison. Missing worlds or
changed inputs stop execution. No failed parent, no human data and no
resampling of the first 200 panels.
"""
import hashlib
import json
import math
from pathlib import Path

PARENT = '683256310ba96fda535b746a375c1303cd44d06228f2b97984ec40105f4130da'
ENGINE = 'dc4c75cdd375a7e37495d865a8fc2aa43a0d8b111e97788c917261d98bc56a01'
SENSOR = 'd99701f4234d432c3b48dfca20d4eaa6208035a9b71e4cc54685e2dab07c692d'
SOURCES = ('c3', 'c3b', 'ravdess', 'crema', 'a2')
DEPTHS = (200, 1000, 2000)
ROOT = Path(__file__).resolve().parent


def need(ok, why):
    if not ok:
        raise ValueError(why)


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read(path):
    return json.loads(path.read_bytes())


def decide(counts, leakage, n):
    need(n in DEPTHS and len(counts) == 8 and all(
        type(v) is int and 0 <= v <= n for v in counts), 'Depth or count')
    need(math.isfinite(leakage) and 0 <= leakage <= 1.00000001, 'Leakage')
    ok = leakage < .10 and 20 * max(counts[:2]) <= n and 100 * sum(counts[:2]) <= 9*n
    for i in (2, 5):
        a, b, c = counts[i:i+3]
        ok = ok and a <= b <= c and 40*b >= 37*n
    return dict(counts=counts.copy(), leakage=leakage, eligible=bool(ok))


def world(row, key, i, arm):
    need((row['code'], row['source'], row['index'], row['arm']) ==
         (ENGINE, key, i, arm), 'Checkpoint identity')
    v = row['stats']
    need(type(v['call']) is int and v['call'] in (0, 1) and
         all(math.isfinite(v[k]) for k in ('stable','void','corner','tail','leakage'))
         and 0 <= v['stable'] <= 20 and 0 <= v['corner'] <= 1.00000001
         and 0 < v['tail'] <= 1 and 0 <= v['leakage'] <= 1.00000001
         and (arm == 0 or v['leakage'] == 0)
         and (v['deblur'] is None if key == 'a2' else math.isfinite(v['deblur'])),
         'Invalid control world')
    return v


def collect(key, folder, lo, hi, totals, leak, generate=None):
    evidence = hashlib.sha256()
    need(key in SOURCES and 0 <= lo < hi <= 2000, 'Range')
    for i in range(lo, hi):
        for arm in range(8):
            p = folder / f'panel{i:04d}.{arm}.json'
            if not p.exists() and generate is not None:
                need(i >= 200, 'Immutable prefix')
                generate(p, i, arm)
            need(p.is_file() and not p.is_symlink() and p.stat().st_size <= 8192, 'File')
            raw = p.read_bytes()
            evidence.update(hashlib.sha256(raw).digest())
            v = world(json.loads(raw), key, i, arm)
            totals[arm] += v['call']
            leak = max(leak, v['leakage'])
    return evidence.hexdigest(), leak


def prefix(key, folder):
    need(key in SOURCES and not (folder/'FAILED.json').exists(), 'Parent failed')
    start = read(folder.parent/'START.json')
    exit0 = read(folder/'EXIT.json')
    result = read(folder/'RESULT.json')
    need(start['ticket'] == PARENT and key in start['jobs'] and exit0['exit'] == 0
         and exit0['result'] == digest(folder/'RESULT.json')
         and result['source'] == key and result['panels'] == 200
         and result['human_fold'] is result['release'] is False
         and result['eligible'] is True, 'Unqualified source')
    counts = [0]*8
    root, leak = collect(key, folder, 0, 200, counts, 0.)
    check = decide(counts, leak, 200)
    need(check['eligible'] and counts == result['counts'] and leak == result['leakage'],
         'Prefix disagrees')
    return dict(worlds=root, result=exit0['result'], exit=digest(folder/'EXIT.json'), **check)


def calculate(key, parent, tail, report, engine):
    totals = parent['counts'].copy()
    leak = parent['leakage']
    depths = {'200': decide(totals, leak, 200)}
    need(depths['200']['eligible'], 'Held source')
    roots = {'200': parent['worlds']}
    plan = [(0,0.), (1,0.)] + [(j,d) for j in (2,3) for d in engine.DOSES]

    def generate(path, i, arm):
        j, dose = plan[arm]
        def pulse(f, m):
            report(dict(completed=i, arm=arm, fold=f, method=m))
        value = engine.panel(key,i,j,dose,pulse)
        engine.persist(path, dict(source=key, index=i, arm=arm, code=ENGINE, stats=value))

    for lo, hi in zip(DEPTHS, DEPTHS[1:]):
        roots[str(hi)], leak = collect(key,tail,lo,hi,totals,leak,generate)
        depths[str(hi)] = decide(totals,leak,hi)
        report(dict(completed=hi))
    return dict(source=key, depths=depths, roots=roots, parent=parent,
                panels=2000, eligible=all(v['eligible'] for v in depths.values()),
                release=False, human_fold=False)


def fixture():
    for n in DEPTHS:
        k = n//200
        v = [i*k for i in (10,8,165,185,199,150,185,200)]
        need(decide(v,.0999,n)['eligible'] and not decide(v,.1,n)['eligible'], 'Leak edge')
        for index, delta in ((1,1), (3,-1), (6,-1), (2,21*k)):
            x = v.copy()
            x[index] += delta
            need(not decide(x,0.,n)['eligible'], 'False admission')
    return True


def check_ticket(ticket_sha):
    p = ROOT/'TICKET.json'
    need(digest(p) == ticket_sha, 'Wrong ticket')
    t = read(p)
    need(t['attempt'] == ROOT.name and t['attempt'] == 'geometry-r1'
         and t['batch'] == 'geometry-depth' and t['parent'] == PARENT
         and t['threads'] == 1 and t['gear'] == 2 and t['panels'] == 2000
         and t['gpu'] is t['outcomes'] is False and t['jobs']
         and t['jobs'] == [k for k in SOURCES if k in t['prefixes']]
         and set(t['jobs']) == set(t['prefixes']), 'Scope')
    need(t['files'] == {'week20_geometry.py': ENGINE, 'week20_spark.py': SENSOR,
                        'week20_depth.py': digest(ROOT/'week20_depth.py')}, 'Whitelist')
    for name, pin in t['files'].items():
        need(digest(ROOT/name) == pin, 'Source drift')
    return t


def verify_parent(key, t):
    base = ROOT.parent/'geometry02'
    need(digest(base/'TICKET.json') == PARENT and digest(base/'week20_geometry.py') == ENGINE,
         'Primary code')
    need(prefix(key,base/'control'/key) == t['prefixes'][key], 'Changed parent')


def supervise(host, t, ticket_sha):
    import fcntl
    import os
    import subprocess
    import sys
    import time

    root = host.OUT
    active, exits = {}, {}
    pending = list(t['jobs'])

    def harvest(block=False):
        for key, proc in list(active.items()):
            pid, status, cost = os.wait4(proc.pid, 0 if block else os.WNOHANG)
            if not pid:
                continue
            proc.returncode = os.waitstatus_to_exitcode(status)
            del active[key]
            result = root/key/'RESULT.json'
            finish = dict(exit=proc.returncode, at=time.time(), peak_kib=cost.ru_maxrss,
                          cpu_seconds=cost.ru_utime + cost.ru_stime,
                          result=digest(result) if result.is_file() else None)
            exits[key] = finish
            host.put(root/key/('FAILED.json' if proc.returncode else 'EXIT.json'), finish)

    with host.LOCK.open('a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        need((ROOT.parent/'geometry02/control/BLOCK_DONE.json').is_file(), 'Parent still open')
        root.mkdir(exist_ok=False)
        host.put(root/'START.json',dict(ticket=ticket_sha, jobs=t['jobs'],
                                        owner=host.identity(os.getpid()), at=time.time()))
        try:
            while pending or active:
                harvest()
                sensor = host.sensor()
                while (pending and len(active) < 5 and sensor['avail'] > 16
                       and sensor['load'] < .88*len(os.sched_getaffinity(0))):
                    key = pending.pop(0)
                    d = root/key
                    d.mkdir()
                    with (d/'worker.log').open('xb') as log:
                        proc = subprocess.Popen([sys.executable,'-I','-B',__file__,
                                                 'child',ticket_sha,key],
                                                stdout=log, stderr=subprocess.STDOUT)
                    active[key] = proc
                    host.put(d/'START.json',dict(at=time.time(),native=host.identity(proc.pid)))
                    sensor = host.sensor()
                host.put(root/'STATE.json',dict(telemetry=sensor, pending=pending, finished=exits,
                                                 live={k:host.identity(p.pid) for k,p in active.items()}))
                if pending or active:
                    time.sleep(5)
            check_ticket(ticket_sha)
            need(set(exits) == set(t['jobs']) and all(
                row['exit'] == 0 and row['result'] for row in exits.values()), 'Child exit')
            host.put(root/'BLOCK_DONE.json',dict(ticket=ticket_sha, exits=exits,
                                                release=False, at=time.time()))
        except BaseException as error:
            for proc in active.values():
                # These are only this supervisor's unreaped children.
                try:
                    os.kill(proc.pid, 15)
                except ProcessLookupError:
                    pass
            harvest(block=True)
            host.put(root/'FAILED.json',dict(reason=type(error).__name__, at=time.time(),
                                            exits=exits, release=False))
            raise


def main():
    import os
    import sys
    import time
    mode, ticket_sha, *args = sys.argv[1:]
    t = check_ticket(ticket_sha)
    sys.path.insert(0,str(ROOT))
    import week20_spark as host
    import week20_geometry as engine
    need(host.HERE == ROOT and fixture() and engine.fixture()
         and host.identity(os.getpid())['threads'] == 1, 'Known answers')
    if mode == 'check' and not args:
        for key in t['jobs']:
            verify_parent(key,t)
        print(ticket_sha,host.identity(os.getpid()),host.sensor())
    elif mode == 'serve' and not args:
        supervise(host,t,ticket_sha)
    elif mode == 'child' and len(args) == 1 and args[0] in t['jobs']:
        key = args[0]
        d = host.OUT/key
        def report(step):
            live = host.identity(os.getpid())
            need(live['threads'] == 1, 'Thread width')
            host.put(d/'PROGRESS.json',dict(at=time.time(), worker=live, **step))
        verify_parent(key,t)
        report(dict(completed=200))
        result = calculate(key,t['prefixes'][key],d,report,engine)
        check_ticket(ticket_sha)
        verify_parent(key,t)
        host.put(d/'RESULT.json', result)
    else:
        raise ValueError('Operation')


if __name__ == '__main__':
    main()
