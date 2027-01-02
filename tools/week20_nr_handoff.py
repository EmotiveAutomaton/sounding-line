"""One W-only continuation of the pinned geometry02 bridge. No network access.

Wait for the actual bridge process, authenticate its *final* disposition and
prepare only the remaining NR-W1 synthetic jobs. Native admission and transfer
are a separate decision for the existing owner on the resulting watcher event.
No research worker, routine timer, ACK, retry or remote action in this module.
"""
from pathlib import Path
import sys
import time

from runners.drive.cards import week20_run as w
from runners.drive.cards import week20_bridge as bridge, week20_nr_split as split
from tools.codex_common import atomic_json, database, get

need, read, sha = w.need, w.read, w.sha
BRIDGE = bridge.B / 'handoff01'
OUT = bridge.B.parent / 'nr-w1-takeover01'
CFG = w.STATE / 'watch.json'
REVIEW = '69034cef4217b162ca21f2a758223f4e4f1e83cc9ad906ce3289fad33639b033'
OWNER = 'f0e685844a12772f72e66d4642efdc50d8c0d77cbad114892d896b42e63426e8'
TERMINALS = ('SPARK_ADMISSION.json', 'NO_SPARK_WORK.json', 'FAILED.json')
ROUTE = 'results/phase_2_4_stage_15/WEEK20/RESUME.md'
POSSIBLE = ('c3b', 'ravdess', 'crema')


def relative(path):
    return path.relative_to(w.REPO).as_posix()


def pins():
    w.validate()
    split.plan_check()
    review = read(BRIDGE / 'REVIEW.json')
    need(sha(BRIDGE / 'REVIEW.json') == REVIEW and sha(BRIDGE / 'OWNER.json') == OWNER
         and review['starts'] == bridge.STARTS and review['fixture'] is True
         and review['pins'] == bridge.pins(), 'Wrong bridge or changed inputs')
    need(all(sha(bridge.MIRROR / key) == pin for key, pin in bridge.STARTS.items()),
         'Changed native start')
    files = [Path(__file__).resolve(), w.REPO / 'tests/test_week20_nr_handoff.py',
             w.REPO / 'tools/codex_common.py', split.local.ALLOC, split.nr.REVIEW,
             w.STAGE / 'NR_REFILL_CHECK.json']
    return dict(bridge=REVIEW, owner=OWNER, implementation=w.pins(split),
                gate={relative(p): sha(p) for p in files})


def settings(cfg, root, native):
    """Extend only this attempt's set of one-shot terminal and failure watches."""
    need(cfg['block_mode'] and cfg['single_pending_wake'] and cfg['owner_idle_requires_work']
         and cfg['queue_transport'] == 'native-api' and cfg['owner_idle_seconds'] == 21600,
         'Watcher policy')
    job = dict(native=native, terminal_paths=[relative(root / s) for s in TERMINALS],
               failure_output=relative(root / 'SUPERVISOR_FAILED.json'))
    watchers = cfg['process_watches']
    need(all(j['failure_output'] != job['failure_output'] or j == job for j in watchers),
         'Conflicting waiter')
    watched = set(job['terminal_paths']) | {job['failure_output']}
    return dict(cfg, paths=sorted(set(cfg['paths']) | watched),
                urgent_paths=sorted(set(cfg['urgent_paths']) | watched),
                process_watches=watchers if job in watchers else [*watchers, job])


def watcher():
    need(not (w.STATE / 'watch.cancel').exists(), 'Cancelled')
    with database() as db:
        owner = get(db, 'owner')
        info = get(db, 'watcher')
        need(owner and get(db, 'watch_error') is None
             and 0 <= time.time() - get(db, 'last_scan') < 240
             and w.native_identity(info['pid']) is not None
             and info['source_sha256'] == sha(w.REPO / 'tools/codex_watch.py'),
             'Verify watcher health')
        return owner


def check_final(done, owner):
    need(done['terminal'] == 'BLOCK_DONE.json' and done['native_owner'] == owner
         and done['review'] == REVIEW and done['release'] is False
         and set(done['status']) == set(bridge.SOURCES)
         and all(v in ('acoustic complete', 'control held') for v in done['status'].values())
         and done['status']['c3'] == 'acoustic complete'
         and done['status']['a2'] == 'control held', 'Missing or conflicting callback')
    return [k for k in POSSIBLE if done['status'][k] == 'acoustic complete']


def authenticated(armed):
    need(armed['pins'] == pins() and armed['thread'] == watcher(), 'Review or owner changed')
    need(not any(BRIDGE.glob('*FAILED.json')) and not (OUT / 'SUPERVISOR_FAILED.json').exists(),
         'Inspect failed bridge or continuation')
    done = read(BRIDGE / 'DONE.json')
    jobs = check_final(done, armed['bridge'])
    need(done == read(BRIDGE / 'HEALTH.json'), 'Final bridge observation differs')
    original = split.old.remote_block('geometry02', bridge.SOURCES)
    for key in bridge.SOURCES:
        for tag in ['readback-' + key] + (['acoustic-' + key]
                                         if done['status'][key] == 'acoustic complete' else []):
            need(not (w.names(tag) / 'SUPERVISOR_FAILED.json').exists(), 'Callback failure')
            split.old.receipt(tag)
    # Independent W reads of all five exits, original worlds, recounts and
    # qualified private primaries. Never transmit their records or projections.
    proposal = split.proposal()
    need(proposal['jobs'] == jobs and set(proposal['prefixes']) == set(jobs),
         'Bridge decisions disagree with the authenticated split')
    return proposal, original


def evidence(t, original):
    jobs = t['jobs']
    package = {}
    if jobs:
        seal = split.checked_plan(t)
        package['geometry-r1'] = dict(t['files'], **{'TICKET.json': sha(split.nr.WORK/'TICKET.json')})
        package['geometry-r1-nr'] = dict(read(split.nr.CONTROL/'PLAN.json')['files'],
                                         **{'PLAN.json': seal})
    else:
        need(not (split.nr.WORK/'TICKET.json').exists() and not split.nr.CONTROL.exists(),
             'Unexpected Spark allocation')
    return dict(jobs=jobs, files=package, original=original, armed=sha(OUT/'ARMED.json'),
                done=sha(BRIDGE/'DONE.json'), route=ROUTE, launched=False, release=False,
                human_fold=False, next_action='fresh Spark admission' if jobs else 'reconcile on W')


def prepare(armed):
    t, original = authenticated(armed)
    vacant()
    need(split.prepare_spark() == t['jobs'], 'Changed eligibility during preparation')
    return evidence(t, original)


def vacant():
    need(not (split.nr.WORK/'TICKET.json').exists() and not split.nr.CONTROL.exists()
         and not (split.nr.WORK/'control').exists(), 'Prior Spark attempt')


def verify():
    need(not any(OUT.glob('*FAILED.json')), 'Failure requires review')
    armed = read(OUT/'ARMED.json')
    t, original = authenticated(armed)
    result = evidence(t, original)
    target = TERMINALS[0 if t['jobs'] else 1]
    need([name for name in TERMINALS if (OUT/name).exists()] == [target]
         and read(OUT/target) == result, 'Changed handoff')
    return result


def open_owner(native):
    """Wait on a read-only process handle. A recycled PID cannot trigger success."""
    import _winapi
    handle = _winapi.OpenProcess(0x100000 | 0x1000, False, native['pid'])
    try:
        need(w.is_same_live_process(native), 'Bridge identity changed')
        return handle
    except BaseException:
        _winapi.CloseHandle(handle)
        raise


def join(handle):
    import _winapi
    need(_winapi.WaitForSingleObject(handle, _winapi.INFINITE) == _winapi.WAIT_OBJECT_0
         and _winapi.GetExitCodeProcess(handle) == 0, 'Abnormal bridge exit')


def arm():
    import _winapi
    from runners.stage14.common import limits
    limits()
    proof = pins()
    boss = read(BRIDGE/'OWNER.json')['native']
    health = read(BRIDGE/'HEALTH.json')
    need(health['native_owner'] == boss and health['review'] == REVIEW
         and health['terminal'] is None and 0 <= time.time() - health['observed'] < 300
         and not (BRIDGE/'DONE.json').exists() and not any(BRIDGE.glob('*FAILED.json')),
         'Check current bridge before arming')
    vacant()
    me = w.native_identity()
    record = dict(at=w.now(), native=me, thread=watcher(), bridge=boss, pins=proof,
                  route=ROUTE, launch=False, release=False)
    handle = open_owner(boss)
    try:
        OUT.mkdir(exist_ok=False)
        try:
            before = sha(CFG)
            update = settings(read(CFG), OUT, me)
            need(before == sha(CFG), 'Concurrent watcher edit')
            atomic_json(CFG, update)
            need(read(CFG) == update, 'Watcher registration')
            w.freeze(OUT/'ARMED.json', record)
            seal = sha(OUT/'ARMED.json')
            join(handle)
            need(seal == sha(OUT/'ARMED.json'), 'Arm changed')
            result = prepare(record)
            w.freeze(OUT/TERMINALS[0 if result['jobs'] else 1], result)
        except BaseException as exc:
            w.freeze(OUT/'FAILED.json', dict(at=w.now(), error=type(exc).__name__,
                                            route=ROUTE, release=False))
            raise
    finally:
        _winapi.CloseHandle(handle)


if __name__ == '__main__':
    need(w.os.name == 'nt' and sys.argv[1:] in (['arm'], ['verify']), 'W only')
    if sys.argv[1] == 'arm':
        arm()
    else:
        print(verify())
