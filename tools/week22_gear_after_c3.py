"""One-shot workstation Gear 1 transition following the existing C3 owners.

No scientific work, worker mutation, new timer, automatic publication or
Spark control. Use python -m tools.week22_gear_after_c3 launch once on W.
To supersede a pending request, place CANCEL beside ARMED.json under the
admission lock. A cancelled or failed request cannot alter the profile.
"""
import os
import subprocess
import sys
import time
from contextlib import ExitStack
from pathlib import Path

from tools import week15_block as q, week20_nr_handoff as bridge
from runners.stage14.common import REPO, freeze, filehash as sha, now, read
from runners.stage9.process_identity import native_identity, is_same_live_process

BASE = REPO/'results/phase_2_4_stage_15'
C3 = BASE/'WEEK21/private'
OUT = BASE/'WEEK22/private/gear-after-c3'
JOBS = ('nr-c3-0','nr-c3-1','nr-c3-2')
PLAN = '8359dc04083d7c7f9808394321372b344c19e6e29bbb36b0188a97b333f29c1c'
TARGET = dict(gear=1, jobs=1, affinity_mask=(1<<16)|(1<<17), gpu=False, priority='BelowNormal')


def need(test, reason):
    if not test:
        raise ValueError(reason)


def mark(name):
    return (OUT/name).relative_to(REPO).as_posix()


def settings(cfg, identity):
    need(cfg['block_mode'] and cfg['single_pending_wake'] and cfg['owner_idle_requires_work'],
         'Watcher policy')
    item = dict(native=identity, terminal_paths=[mark(n+'.json') for n in ('DONE','FAILED','CANCELLED')],
                failure_output=mark('SUPERVISOR_FAILED.json'))
    need(all(j['failure_output'] != item['failure_output'] for j in cfg['process_watches']), 'Duplicate listener')
    failures = {mark('FAILED.json'), item['failure_output']}
    # Existing C3 produces already cover normal completion.
    return dict(cfg, paths=sorted(set(cfg['paths'])|failures),
                urgent_paths=sorted(set(cfg['urgent_paths'])|failures),
                process_watches=[*cfg['process_watches'],item])


def source(tag):
    d = C3/'workstation'/tag
    records = {n:read(d/(n+'.json')) for n in ('REVIEW','START','NATIVE','OWNER')}
    spec, start, native, owner = records.values()
    review = sha(d/'REVIEW.json')
    need(start['review']==native['review']==owner['review']==review==read(C3/'r1-c3/REVIEWS.json')[tag]
         and native['owner']==owner['native']==start['native'] and start['card']=='W21-'+tag
         and spec['module']=='acoustic_local' and spec['tag']==tag
         and spec['parameters']['plan']==PLAN==sha(C3/'r1-c3/PLAN.json')
         and not spec['gpu'] and spec['threads']==1, 'Wrong allocation')
    return dict(owner=native['owner'], leaf=native['native'], parent=native['parent'],
                slot=start['slot'], review=review, native=sha(d/'NATIVE.json'))


def check_closed(request):
    starts = set()
    receipts = {}
    for tag, row in request['jobs'].items():
        d = C3/'workstation'/tag
        need(source(tag)==row and not (d/'FAILED.json').exists()
             and not (d/'SUPERVISOR_FAILED.json').exists(), 'Changed run')
        end = read(d/'BLOCK_DONE.json')
        r = read(d/'RESULT.json')
        usage = read(d/'EXECUTE_JOB_USAGE.json')
        need(end['review']==row['review'] and end['tag']==tag and end['usage']==sha(d/'EXECUTE_JOB_USAGE.json')
             and end['result']==sha(d/'RESULT.json') and usage['exit_code']==0
             and r['plan']==PLAN and r['source']=='c3' and not r['release'] and not r['human_fold'],
             'Missing clean completion')
        for key, digest in r['ranges'].items():
            need(key not in starts and key in {str(i) for i in range(200,2000,20)}, 'Unexpected range')
            folder = C3/'r1-c3/ranges'/key
            need(sha(folder/'SLICE.json')==digest and read(folder/'SLICE.json')['start']==sha(folder/'START.json')
                 and read(folder/'START.json')['tag']==tag, 'Wrong slice')
            starts.add(key)
        receipts[tag] = sha(d/'BLOCK_DONE.json')
    need(len(starts)==90 and set(receipts)==set(JOBS),'Incomplete set')
    return receipts


def transition(request, digest, terminals):
    while True:
        with q.K.admission_lock(q.R.OLD_SLOTS):
            if (OUT/'CANCEL').exists():
                freeze(OUT/'CANCELLED.json',dict(at=now(),request=digest))
                return
            need(sha(OUT/'ARMED.json')==digest and request['code']==sha(Path(__file__))
                 and request['target']==TARGET and read(OUT/'ARMED.json')==request, 'Request drift')
            if not q.local_count(q.R.lease_paths()):
                need(q.width()==5 and not q.CTRL.exists(),'Profile changed independently')
                freeze(q.CTRL,dict(at=now(), **TARGET))
                need(q.width()==1 and all(read(q.CTRL)[k]==v for k,v in TARGET.items()),'Readback')
                freeze(OUT/'DONE.json',dict(at=now(),request=digest,terminals=terminals,
                                          profile=sha(q.CTRL),jobs=1))
                return
        # Let any final live local callback finish under its own admission.
        time.sleep(5)


def arm():
    import _winapi
    import psutil
    from tools.codex_common import atomic_json
    OUT.mkdir(exist_ok=False)
    try:
        with ExitStack() as stack:
            handles = []
            me = native_identity()
            with q.K.admission_lock(q.R.OLD_SLOTS):
                need(not q.CTRL.exists() and q.width()==5 and
                     {16,17} <= set(psutil.Process().cpu_affinity()), 'Starting profile')
                slots = {p.name:read(p) for p in q.R.lease_paths()}
                jobs = {tag:source(tag) for tag in JOBS}
                for tag,row in jobs.items():
                    need(slots[row['slot']]['native']==row['owner'] and
                         slots[row['slot']]['card']=='W21-'+tag and
                         is_same_live_process(row['parent']) and is_same_live_process(row['leaf']),
                         'Unverified tree')
                    handle = bridge.open_owner(row['owner'])
                    stack.callback(_winapi.CloseHandle, handle)
                    handles.append(handle)
                cfg = read(bridge.CFG)
                update = settings(cfg,me)
                record = dict(at=now(),native=me,jobs=jobs,target=TARGET,code=sha(Path(__file__)))
                need(read(bridge.CFG)==cfg,'Concurrent update')
                atomic_json(bridge.CFG,update)
                need(read(bridge.CFG)==update,'Watch readback')
                freeze(OUT/'ARMED.json',record)
                digest=sha(OUT/'ARMED.json')
            remaining = list(handles)
            while remaining:
                i = _winapi.WaitForMultipleObjects(remaining,False,_winapi.INFINITE)-_winapi.WAIT_OBJECT_0
                need(0<=i<len(remaining) and _winapi.GetExitCodeProcess(remaining.pop(i))==0,
                     'Unclean supervisor exit')
            transition(record,digest,check_closed(record))
    except Exception as err:
        freeze(OUT/'FAILED.json',dict(at=now(),reason=type(err).__name__))
        raise


def verify():
    data=read(OUT/'ARMED.json')
    need(data['code']==sha(Path(__file__)) and data['target']==TARGET and
         data['jobs']=={tag:source(tag) for tag in JOBS},'Changed request')
    if (OUT/'DONE.json').exists():
        end=read(OUT/'DONE.json')
        need(end['terminals']==check_closed(data) and end['request']==sha(OUT/'ARMED.json')
             and end['profile']==sha(q.CTRL) and q.width()==1,'Changed completion')
        return 'Applied'
    cfg=read(bridge.CFG)
    need(any(x['native']==data['native'] and x['failure_output']==mark('SUPERVISOR_FAILED.json')
             for x in cfg['process_watches']) and is_same_live_process(data['native'])
         and not (OUT/'CANCEL').exists() and not list(OUT.glob('*FAILED.json')) and q.width()==5,
         'No live listener')
    return 'Armed'


if __name__=='__main__':
    op,=sys.argv[1:]
    need(os.name=='nt','Workstation only')
    if op=='launch':
        need(not OUT.exists(),'Already requested')
        with (OUT.parent/'gear-after-c3.log').open('xb') as log:
            p=subprocess.Popen([sys.executable,'-B','-m','tools.week22_gear_after_c3','arm'],
                cwd=REPO,stdin=subprocess.DEVNULL,stdout=log,stderr=subprocess.STDOUT,
                creationflags=subprocess.CREATE_NO_WINDOW|subprocess.CREATE_NEW_PROCESS_GROUP)
        for _ in range(120):
            if (OUT/'ARMED.json').is_file():
                break
            need(p.poll() is None,'Listener failed')
            time.sleep(.1)
        print(verify())
    elif op=='arm':
        arm()
    elif op=='verify':
        print(verify())
    else:
        raise ValueError(op)
