"""Isolated dispatch of registered R3 ballot repairs and dependent joins.
DESIGN CHECK (2026-12-28)

Lessons read in LESSONS sections 2 to 5 and CONTROLS sections 1 and 6.
The five accepted DERIVE-2 vote jobs used the retained-mark questionnaire
with ten control banks. The original reserve grid used the earlier full-row
reader. It treated a missing mark as a structural hold. Preserve each
disagreement and charge in the original block. Recover only those five
units under numbered reservations with the exact operator authenticated
by the accepted parent. Keep the original R3 code, other units, source
files, thresholds, assignments and release holds unchanged.

Gates, null/alternative/direction: the null is an identical retained population,
control fingerprints, group support and numerical answer across implementations.
Under the alternative an omitted mark or a change in scope moves support or
intervals in either direction. The gate prevents false agreement by exclusion.
Check both source operator pins, identity, support, folds, seeds, all 25
independent probability calls and the full sealed result including both
cluster intervals. Retain the original numerical tolerance. Only the run
token and its redundant digest may differ.

Verdict bands per arm, exhaustive: wrong identity, missing charges or changed
inputs stop admission. A mismatch blocks the joint review. A full replay
admits only the registered join. No new estimates, hypotheses or release.
"""
import argparse
from concurrent.futures import ThreadPoolExecutor, wait, FIRST_COMPLETED
import math
import os
from pathlib import Path
import sys
import time

for key in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS',
            'BLIS_NUM_THREADS','ARROW_NUM_THREADS'):
    os.environ[key]='1'
os.environ.update(CUDA_VISIBLE_DEVICES='',HF_HUB_OFFLINE='1',TRANSFORMERS_OFFLINE='1')

from runners.drive.cards import week17 as w,week17_r3 as r
from runners.drive.cards.week15 import digest,require
from runners.stage14.common import atomic,freeze,now,read,filehash,REPO
from runners.stage9.process_identity import native_identity,is_same_live_process
from tools import week17_block as b

q=b.q
from tools import week17_r3 as original
from runners.drive.cards import week17_vote_recovery as ballot

KEY='e0ea584ac65722edc40953217d0293626c7179f9ae4b64c1759627bbc06d1049'
ROOT=w.STATE/'r3-recovery'
JOBS=ballot.UNITS


def configure():
    original.configure()
    require(len(JOBS)==5 and set(map(r.FITS.get,JOBS))==set(ballot.fixed.GRID),'Recovery scope')
    for u in JOBS:
        b.UNITS[u]=('vote_recovery',*r.config(u))


def verify():
    original.safe()
    original.check(KEY)
    failed=r.CHAIN/KEY/'FAILED.json'
    ctl=read(failed)
    require(ctl['plan']==KEY and ctl['kind']=='ValueError' and
            not is_same_live_process(ctl['native']),'Original not terminal')
    for u in JOBS:
        d=w.RAW/u
        rec=read(d/'FAILED.json')
        charge=read(d/'COST.json')
        require(rec['unit']==u and rec['reason']=='Native child exit 1' and
                rec['cost_sha256']==filehash(d/'COST.json') and
                charge['usage_sha256']==filehash(d/'EXECUTE_JOB_USAGE.json') and
                charge['reservation_sha256']==filehash(d/'RESERVATION.json') and
                read(d/'EXECUTE_JOB_USAGE.json')['exit_code']==1 and
                (d/'execute.stderr.log').read_text(errors='replace').strip().endswith(
                    'ValueError: Second numerical replay disagrees'),'Unexpected failure')
    return dict(parent=KEY,controller=filehash(failed),jobs=JOBS,
                fixtures={u:ballot.fixture(u) for u in JOBS},
                source={u:digest(b.pins(u)) for u in JOBS},
                joins=[r.SITE_JOIN,r.R3],threads=1,gear=2,cap=None,deadline=None)


def prepare():
    spec=verify()
    key=digest(spec)
    f=ROOT/(key+'.json')
    if not f.exists():
        freeze(f,spec)
    require(read(f)==spec,'Registration mismatch')
    print(key,flush=True)


def measured(item, module='tools.week17_recover'):
    UNIT=item["unit"]
    d=w.RAW/item['attempt']
    with b.claim(item,d):
        issue=None
        try:
            cmd=[sys.executable,'-B','-m',module,'--child',d.name]
            with q.K.measured_child(d,'execute',cmd) as child:
                ident=native_identity(child.pid)
                freeze(d/'CHILD.json',dict(native=ident,at=now()))
                while child.poll() is None:
                    b.floor()
                    require(not q.stopped() and not (w.STATE/'STOP').exists(),'Operator stop')
                    cpu=q.K.job_cpu(child)
                    if cpu>10*b.UNITS[UNIT][3] and not (d/'FORECAST.json').exists():
                        freeze(d/'FORECAST.json',dict(at=now(),cpu=cpu,forecast=b.UNITS[UNIT][3]))
                    atomic(d/'PROGRESS.json',dict(native=ident,at=now(),cpu_seconds=cpu))
                    time.sleep(1)
                require(child.poll()==0,'Native child exit '+str(child.poll()))
            b.floor()
            checks=read(d/'CHECKS.json')
            require(checks['replayed'] and checks['files'] and checks['files']=={p.name:filehash(p) for p in d.glob('cell-*.json')},
                    'Replay')
            require(sum(p.stat().st_size for p in d.iterdir() if p.is_file())<2**30,'Output size')
            b.validate(item)
            require(read(d/'RESULT.json')['rows']==[dict(checked=True,release=False)],'Audit result')
        except Exception as exc:
            issue=str(exc)
        cpu=read(d/'EXECUTE_JOB_USAGE.json')['cpu_seconds']
        require(math.isfinite(cpu) and cpu>=0,'Missing charge')
        freeze(d/'COST.json',dict(cpu_seconds=cpu,at=now(),usage_sha256=filehash(d/'EXECUTE_JOB_USAGE.json'),
                                  reservation_sha256=filehash(d/'RESERVATION.json')))
        term=dict(unit=UNIT,at=now(),review=item['hash'],cost_sha256=filehash(d/'COST.json'))
        if issue is not None:
            freeze(d/'FAILED.json',dict(term,reason=issue))
            return 'failed'
        freeze(d/'COMPLETE.json',dict(term,verified=True,result_sha256=filehash(d/'RESULT.json'),
                                      checks_sha256=filehash(d/'CHECKS.json')))
        return 'complete'


def dispatch(folder,items,module='tools.week17_recover'):
    owner=native_identity()
    states={item['unit']:'ready' for item in items}
    def status():
        atomic(folder/'STATUS.json',dict(at=now(),native=owner,states=states))
    status()
    print('Admitted',folder.name,len(items),flush=True)
    with ThreadPoolExecutor(max_workers=5) as pool:
        jobs={pool.submit(measured,i,module):i for i in items}
        while jobs:
            done,_=wait(jobs,timeout=3,return_when=FIRST_COMPLETED)
            for task in done:
                name=jobs.pop(task)['unit']
                try:
                    states[name]=task.result()
                except Exception as exc:
                    freeze(folder/(name+'-hold.json'),dict(at=now(),kind=type(exc).__name__))
                    states[name]='held'
            for i in jobs.values():
                if (w.RAW/i['attempt']/'START.json').exists():
                    states[i['unit']]='running'
            status()
    freeze(folder/'BLOCK_DONE.json',dict(at=now(),block=folder.name,states=states,
                                         plan=filehash(folder/'PLAN.json')))
    require(set(states.values())=={'complete'},'Inspect failed or held children')


def control(home):
    home.mkdir(exist_ok=True)
    me=native_identity()
    sys.path.insert(0,str(REPO/'tools'))
    import codex_watch as watch
    from codex_common import atomic_json
    with q.K.admission_lock(q.R.OLD_SLOTS):
        original.safe()
        for f in home.parent.glob('*/STATUS.json'):
            require(not is_same_live_process(read(f)['native']),'Duplicate controller')
        mark=(home/'FAILED.json').relative_to(REPO).as_posix()
        require(not (home/'FAILED.json').exists() and not (home/'DONE.json').exists(),'Closed controller')
        path=watch.STATE/'watch.json'
        cfg=read(path)
        require(cfg['block_mode'] and cfg['single_pending_wake'],'Delivery guard')
        for k in ('paths','urgent_paths'):
            cfg[k]=sorted(set(cfg.get(k,[]))|{mark})
        atomic_json(path,cfg)
        require(mark in read(path)['urgent_paths'],'Delivery registration')
        atomic(home/'STATUS.json',dict(at=now(),native=me,phase='review'))
    return me


def serve(key):
    require(len(key)==64 and digest(verify())==key==digest(read(ROOT/(key+'.json'))),'Changed review')
    home=ROOT/key
    me=control(home)
    try:
        original.verify_handoff()
        names=[]
        for u in r.WORK:
            if u in JOBS and not list(w.RAW.glob(u+'-repair*/COMPLETE.json')):
                names.append(u)
            else:
                r.finished(u)
        if names:
            atomic(home/'STATUS.json',dict(at=now(),native=me,phase='ballots'))
            dispatch(*original.admit(names,KEY))
        for u in r.WORK:
            r.finished(u)
        for u in (r.SITE_JOIN,r.R3):
            original.check(KEY)
            atomic(home/'STATUS.json',dict(at=now(),native=me,phase=u))
            original.runwave([u],KEY)
            r.finished(u)
        freeze(home/'DONE.json',dict(at=now(),native=me,plan=key,
               terminal=filehash(r.finished(r.R3)/'COMPLETE.json')))
        atomic(home/'STATUS.json',dict(at=now(),native=me,phase='await R3 filing'))
    except BaseException as exc:
        freeze(home/'FAILED.json',dict(at=now(),native=me,kind=type(exc).__name__,plan=key))
        raise


def main():
    parser=argparse.ArgumentParser()
    mode=parser.add_mutually_exclusive_group(required=True)
    mode.add_argument('--prepare',action='store_true')
    mode.add_argument('--serve')
    mode.add_argument('--child')
    args=parser.parse_args()
    q.apply_profile()
    configure()
    if args.child:
        name,=[u for u in JOBS if args.child in (u,u+'-repair1',u+'-repair2')]
        b.child(name,w.RAW/args.child)
        return
    try:
        prepare() if args.prepare else serve(args.serve)
    finally:
        freeze(w.STATE/'overhead'/(str(time.time_ns())+'.json'),
               dict(at=now(),kind='R3 ballot reconciliation and joins',cpu_seconds=time.process_time()))


if __name__=='__main__':
    main()
