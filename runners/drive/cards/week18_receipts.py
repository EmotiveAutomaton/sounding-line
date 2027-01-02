"""Check workstation structural receipts without reading any outcome or changing a worker.

DESIGN CHECK (2026-12-26)
Lessons read: LESSONS §§2–5 and CONTROLS §6.
Gates, null/alternative/direction: under the null, duplication can inflate precision.
Under the alternative, conflating an aggregate and a list can erase disagreement.
The failure direction is false support from repeated copies or lost genuine variation.
Reject changed files in either world and hold unmatched contributors.
Verdict bands per arm, exhaustive: missing provenance or failed support holds
that branch. Failed control bars scoring. Success still needs independent replay.

"""
from datetime import datetime
from math import isfinite
from pathlib import Path
from runners.drive.cards import week18_promotion_queue as x
from runners.drive.cards import week18_promotion_recovery as recovery

w = x.w
read, sha, need = w.read, w.filehash, w.require


def operational_exit(terminal, folder, review, launch, card):
    """Require the admitted process tree, unmodified job receipts and a zero exit."""
    start = read(folder / 'START.json')
    worker = read(folder / 'PROFILE.json')
    end = read(terminal)
    structure = read(folder / 'STRUCTURE.json')
    job = read(folder / 'EXECUTE_JOB_USAGE.json')
    key = sha(review)
    owner = read(launch / 'LAUNCH.json')
    need(not (folder / 'FAILED.json').exists() and not (terminal.parent / 'FAILED.json').exists(),
         'Conflicting failure')
    need(start['card'] == card and Path(start['attempt_root']) == folder
         and start['family'] == 'W18' and start['review'] == key and start['native'] == owner['native']
         and start['threads'] == worker['threads'] == 1 and worker['gpu'] is False, 'Wrong worker')
    if launch == recovery.REC:
        need(owner['review'] == sha(launch / 'REVIEW.json')
             and read(launch / 'REVIEW.json')['review'] == key, 'Wrong recovery')
    else:
        need(owner['review'] == key, 'Wrong launch')
    need(end['usage'] == sha(folder / 'EXECUTE_JOB_USAGE.json')
         and end['structure'] == sha(folder / 'STRUCTURE.json')
         and end.get('review', key) == structure.get('review', key) == key
         and structure.get('unit', card) == card and structure['release'] is False
         and structure['human_fold'] is False and end.get('human', end.get('release')) is False,
         'Unbound or released record')
    cpu = job['cpu_seconds']
    need(job['exit_code'] == 0 and job['includes_all_descendants_and_exited_processes'] is True
         and isfinite(cpu) and cpu == job['measured_cpu_seconds'] > 0, 'Incomplete job accounting')
    need(datetime.fromisoformat(owner['at']) <= datetime.fromisoformat(start['at'])
         <= datetime.fromisoformat(worker['at']) <= datetime.fromisoformat(job['at'])
         <= datetime.fromisoformat(end['at']), 'Invalid order')
    need(all(n['pid'] > 0 and n['created_ticks'] > 0 and n['executable']
             for n in (start['native'], worker['native']))
         and start['native']['created_ticks'] < worker['native']['created_ticks'], 'Invalid identity')
    return dict(card=card, terminal=sha(terminal), cpu_seconds=cpu, usage=end['usage'],
                structure=end['structure'], start=sha(folder / 'START.json'), profile=sha(folder / 'PROFILE.json'),
                review=key, owner=start['native'], worker=worker['native'], slot=start['slot'])


def clock_inventory():
    """Validate the structural records without making any participant pairs."""
    from runners.drive.cards import week18_clock_queue as clock
    cd, folder = clock.D, clock.JOB
    clock.validate(sha(cd / 'REVIEW.json'))
    clock.verify_parent()
    data = read(folder / 'STRUCTURE.json')
    need(set(data) == {'months', 'paired', 'release', 'human_fold'} and
         all(data[k] is False for k in ('paired', 'release', 'human_fold')), 'Clock scope')
    months = data['months']
    need(set(months) == set(clock.c.MONTHS) == set(clock.c.sources()), 'Clock month coverage')
    source = read(cd / 'REVIEW.json')['sources']
    eligible = {'fight','flag','voluntary','scramble'}
    classes = eligible | {'overlap','contradictory','unsupported_end','intermediate','mate_low',
                          'missing_loser_clock','header','no_utc','no_time_control','nondecisive','unparsed'}
    paths = {}
    for month, entry in months.items():
        p = folder / (month + '.json')
        need(entry == read(p) and entry['source'] == source[month]['sha256']
             and set(entry) == {'source','games','groups','prior_evaluation'}, 'Clock month mismatch')
        groups, prior = entry['groups'], entry['prior_evaluation']
        need(type(entry['games']) is int and entry['games'] > 0 and set(groups) <= classes
             and all(type(n) is int and n>0 for n in groups.values())
             and entry['games'] == sum(groups.values()), 'Clock exclusions do not partition')
        need(set(prior) <= set(groups) and
             all(type(n) is int and 0<n<=groups[k] for k,n in prior.items()), 'Clock support mismatch')
        paths[month] = sha(p)
    last = read(folder / 'SCAN.json')
    need(last['month']==clock.c.MONTHS[-1] and
         last['games']==months[last['month']]['games']//10000*10000, 'Clock heartbeat')
    return paths


def clock_scan_overlap(alert, terminal, owner):
    """The watcher dates a scan before enumerating files. Require both original events."""
    if alert != w.STORE/'clock/SUPERVISOR_FAILED.json' or terminal != alert.parent/'EXIT.json':
        return False
    saved = read(alert.parent / 'SCAN_EVIDENCE.json')
    x,y = saved['notifications']
    status = terminal.parent / 'STATUS.json'
    files = saved['files']
    for p in (terminal, status, alert):
        need(files[p.name] == dict(sha256=sha(p), mtime_ns=p.stat().st_mtime_ns), 'Clock file changed')
    for e,p in ((x,terminal),(y,alert)):
        need(e['path']==p.relative_to(w.REPO).as_posix() and e['digest']==sha(p), 'Watch binding')
    end = read(terminal)
    exit_at = datetime.fromisoformat(end['at']).timestamp()
    final = read(status)
    need(final['phase']=='structural audit' and final['native']==owner['native']
         and end['release'] is False and 'status' not in end
         and end['structure']==sha(terminal.parent/'attempt01/STRUCTURE.json')
         and end['usage']==sha(terminal.parent/'attempt01/EXECUTE_JOB_USAGE.json'),
         'Clock exit not bound')
    return (x['queue_id'] and x['queue_id']==y['queue_id'] and x['id']!=y['id']
            and x['created']==y['created']==read(alert)['at']
            and x['created'] < exit_at <= terminal.stat().st_mtime <= status.stat().st_mtime
            < alert.stat().st_mtime < min(x['delivered_at'],y['delivered_at'])
            and exit_at <= datetime.fromisoformat(final['at']).timestamp()<alert.stat().st_mtime)


def reconcile(alert, terminal):
    """A statusless receipt can resolve an alert only after validating its contents."""
    record = read(alert)
    owner = read(alert.parent / 'LAUNCH.json')
    need(record['status'] == 'MONITOR_FAILED' and record['scientific_verdict'] is False
         and record['reason'] == 'process disappeared without terminal output'
         and record['observed_native'] is None and record['expected_native'] == owner['native']
         and terminal.relative_to(w.REPO).as_posix() in record['terminal_paths']
         and (datetime.fromisoformat(read(terminal)['at']).timestamp() <= record['at']
              or clock_scan_overlap(alert, terminal, owner))
         and not w.is_same_live_process(owner['native']), 'Unexpected supervisor alert')
    need(sum((w.REPO / p).exists() for p in record['terminal_paths']) == 1, 'Ambiguous exit')
    return dict(terminal=sha(alert), linked=sha(terminal), native=owner['native'],
                disposition='Monitor rejected an existing statusless terminal. '
                + ('Real controller exception preserved and recovered separately.'
                   if terminal.name == 'FAILED.json' else 'Verified structural exit. No restart.'))


def collect():
    ws = w.STORE
    entries = {}
    rv = read(ws / 'REVIEW.json')
    need(rv['pins'] == w.pins() and rv['fixture'] == w.fixture(), 'Changed core pins')
    need(read(x.BATCH)['state'] == {u:'structural audit' for u in w.b.ORDER}
         and read(x.BATCH)['human'] is False and not (ws / 'FAILED.json').exists(), 'Bad batch')
    for u in w.b.ORDER:
        d = ws / u
        f = d / 'EXIT.json'
        entries[f] = operational_exit(f, d, ws / 'REVIEW.json', ws, 'W18-' + u + '-bind')
        need(set(read(d / 'STRUCTURE.json')['sources']) == set(rv['sources'][u]), 'Coverage')
    entries[x.BATCH] = dict(terminal=sha(x.BATCH), children=[entries[ws/u/'EXIT.json']['terminal']
                             for u in w.b.ORDER], disposition='Eight structural exits only')
    ext = {'A1':'ROOMS-2-A1', 'prior-ply':'ROOMS-2-prior-ply', 'forced-response':'MODEL-3-3fjez'}
    if (ws / 'clock/EXIT.json').exists():
        ext['clock'] = 'ROOMS-2-clock'
    for u, name in ext.items():
        d = ws / u
        f = d / 'EXIT.json'
        entries[f] = operational_exit(f, d / 'attempt01', d / 'REVIEW.json', d, 'W18-' + name + '-bind')
        if u == 'clock':
            entries[f]['monthly_digests'] = clock_inventory()
    july = x.july_source()
    ply = read(ws / 'prior-ply/attempt01/STRUCTURE.json')
    need(ply['source'] == july and ply['decoded'] == read(ws / 'prior-ply/REVIEW.json')['decoded']
         and ply['rows'] == 89288421 and ply['zero_based'] and ply['white_sign'], 'Prior ply')
    fr = read(ws / 'forced-response/attempt01/STRUCTURE.json')
    need(fr['experiment1_structural_only'] and fr['shape']['Experiment2']['schedule_verified'],
         'Forced schedule')
    fix = read(recovery.REC / 'REVIEW.json')
    done = read(recovery.REC / 'BIND_BATCH.json')
    err = x.D / 'FAILED.json'
    need(read(err)['reason'] == 'AccountingReadError' and sha(err) == fix['failure']
         and fix['trace'] == sha(x.D / 'launch.err') and fix['core'] == sha(x.BATCH)
         and fix['code'] == sha(Path(recovery.__file__)) and done['status'] == 'COMPLETE'
         and done['review'] == sha(recovery.REC / 'REVIEW.json')
         and done['exits'] == {u:recovery.accepted(u) for u in x.p.GROUPS}
         and all(done['exits'][u] == h for u,h in fix['existing'].items())
         and set(fix['existing']) == set(x.p.GROUPS) - {x.ROOM}
         and read(x.D / x.ROOM / 'A1.json') == july, 'Unreconciled promotion recovery')
    for u in x.p.GROUPS:
        folder = x.D / u
        f = folder / 'EXIT.json'
        launch = recovery.REC if u == x.ROOM else x.D
        entries[f] = operational_exit(f, folder, x.D / 'REVIEW.json', launch, 'W18-' + u + '-bind')
    entries[err] = dict(terminal=sha(err), recovery=sha(recovery.REC / 'BIND_BATCH.json'),
                        disposition='Lease disappeared during memory accounting before claim. '
                                    'Rechecked all sources and admitted only the missing multiparty audit.')
    for p in ws.rglob('SUPERVISOR_FAILED.json'):
        f = err if p.parent == x.D else x.BATCH if p.parent == ws else p.parent / 'EXIT.json'
        need(f in entries, 'Unresolved terminal')
        entries[p] = reconcile(p, f)
    return entries
