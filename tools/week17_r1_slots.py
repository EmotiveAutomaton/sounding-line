"""Week 17 R1 continued synthetic controls. Uses the native Week 17 lease and child.
DESIGN CHECK (2026-12-25)
Lessons read: LESSONS sections 2 to 5 and CONTROLS sections 1 and 6.
Gates, null/alternative/direction: under null or alternative any missing
world or changed upstream release can bias the grid in either direction.
Verdict bands per arm, exhaustive: hold on drift, failed control or missing
receipt, admit complete validated plans, retain each error for review.
"""
from concurrent.futures import ThreadPoolExecutor
from runners.drive.cards.week15 import digest
import argparse
import math
import os
from pathlib import Path
import sys
import time
from runners.drive.cards import week17 as w, week17_gate as gate
from runners.drive.cards.week15 import require
from runners.stage14.common import atomic, filehash, freeze, now, read
from runners.stage9.process_identity import native_identity
from tools import week17_block as b

q = b.q

from runners.drive.cards import week17_r1_sensitivity as op


def register(module):
    require(module=='r1_sensitivity','Only the R1 grid')
    for u in op.UNITS:
        b.UNITS[u]=(module,op.PARENTS,op.MEMORY,op.FORECAST)
    return op


def review(op,names):
    require(names and len(set(names))==len(names) and set(names)<=set(op.UNITS),'Unit list')
    require(q.width()==5 and not q.stopped() and not (w.STATE/'STOP').exists(),'Reinspect gear')
    require(w.HOLM in op.PARENTS,'Missing multiplicity check')
    for code in op.PARENTS:
        gate.authenticated(code)
    op.ready()
    items=[b.review(u) for u in names]
    for item in items:
        rev=b.validate(item)
        require(rev['pins'][str(Path(__file__).resolve())]==filehash(Path(__file__)), 'Unpinned supervisor')
    return items


def measured(item):
    """Retry only a transient accounting read before the first slot claim."""
    d = w.RAW/item['attempt']
    for delay in (1, 2, 4, None):
        try:
            return _once(item)
        except Exception as exc:
            if delay is None or 'Accounting read unavailable after' not in str(exc):
                raise
            with q.K.admission_lock(q.R.OLD_SLOTS):
                require({p.name for p in d.iterdir()} == {'RESERVATION.json'}, 'Attempt already started')
                require(not any(read(p).get('attempt_root')==str(d) for p in q.R.lease_paths()),'Active lease')
                require(read(d/'RESERVATION.json')['review']==item, 'Changed reservation')
                freeze(w.STATE/'inspections'/('slot-read-'+str(time.time_ns())+'.json'),
                       dict(at=now(),unit=item['unit'],review=item['hash'],before_start=True,
                            reason='Concurrent slot accounting read unavailable',retry_delay=delay))
            time.sleep(delay)


def _once(item):
    UNIT=item["unit"]
    d=w.RAW/item['attempt']
    require(q.width()==5 and not q.stopped() and not (w.STATE/'STOP').exists(),'Reinspect gear')
    with b.claim(item,d):
        require(q.width()==5,'Gear changed before start')
        issue=None
        try:
            cmd=[sys.executable,'-B','-m','tools.week17_r1_slots','--child',b.UNITS[UNIT][0],d.name]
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
            require(read(d/'RESULT.json')['unit']==UNIT,'Audit result')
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


def start(op,names,key):
    items=review(op,names)
    require(key==digest(items),'Changed admission')
    handoff=w.poll()
    folder=w.STATE/'blocks'/str(time.time_ns())
    owner=native_identity()
    with q.K.admission_lock(q.R.OLD_SLOTS):
        require(q.width()==5 and not q.stopped() and not (w.STATE/'STOP').exists(),'Gear or stop')
        require(all(not (w.RAW/item['attempt']).exists() for item in items), 'Duplicate')
        freeze(folder/'PLAN.json',dict(at=now(),owner=owner,items=items,planned=5,approval=key,
               handoff=handoff,parent=[filehash(w.completed(k)/'COMPLETE.json') for k in op.PARENTS]))
        b.watch_paths(folder,items)
        for item in items:
            d=w.RAW/item['attempt']
            d.mkdir(exist_ok=False)
            freeze(d/'RESERVATION.json',dict(unit=item['unit'],campaign='W17',block=folder.name,
                   review=item,at=now(),stage='queue',threads=1,cap=None,deadline=None))
    states=dict.fromkeys(names,'ready')
    def status():
        atomic(folder/'STATUS.json',dict(at=now(),native=owner,states=states))
    status()
    print('Admitted',folder.name,len(states),flush=True)
    with ThreadPoolExecutor(max_workers=5) as pool:
        future={pool.submit(measured,item):item for item in items}
        while future:
            for job,item in list(future.items()):
                name=item['unit']
                if job.done():
                    try:
                        states[name]=job.result()
                    except Exception as err:
                        freeze(folder/(name+'-hold.json'),dict(at=now(),reason=str(err)))
                        states[name]='held'
                    del future[job]
                elif (w.RAW/item['attempt']/'START.json').exists():
                    states[name]='running'
            status()
            if future:
                time.sleep(2)
    freeze(folder/'BLOCK_DONE.json',dict(at=now(),block=folder.name,states=states,plan=filehash(folder/'PLAN.json')))
    require(set(states.values())=={'complete'},'Inspect individual receipts')


    return folder


def admit(module,names=None):
    op=register(module)
    names=op.UNITS if names is None else names
    items=review(op,names)
    key=digest(items)
    print('Pinned',module,key,flush=True)
    return start(op,names,key)



def check_base(key):
    """Produce a local read-only summary of the preceding 97 worlds."""
    from tools import week17_advance as parent
    require(len(key)==64 and all(c in '0123456789abcdef' for c in key),'Invalid plan key')
    path=parent.HOME/key
    plan=read(path/'PLAN.json')
    require(digest(plan)==key and not (path/'HOLD.json').exists(),'Predecessor hold or drift')
    parent.validate(plan)
    release=read(path/'DONE.json')
    require(str(release['block']).isdigit(),'Unknown block')
    root=w.STATE/'blocks'/str(release['block'])
    require(filehash(root/'BLOCK_DONE.json')==release['receipt'],'Incomplete predecessor')
    live=read(root/'PLAN.json')
    bank=read(path/'BANKS.json')
    require(bank['items']==live['items'] and bank['digest']==live['approval']==digest(live['items']),
            'Continuation approval mismatch')
    require([i['unit'] for i in live['items']]==op.base.UNITS,'Wrong calibration roster')
    attempts={i['unit']:i['attempt'] for i in live['items']}
    result=op.precision.review_grid(attempts)
    table={u:dict(attempt=row['attempt'],sha=row['terminal']) for u,row in
           zip(op.base.UNITS,result['worlds'],strict=True)}
    parent.validate(plan)
    op.EVIDENCE.parent.mkdir(parents=True,exist_ok=True)
    freeze(op.EVIDENCE,dict(key=key,intake=plan['intake'],terminal=table,result=result,
           review=filehash(Path(op.precision.__file__)),code=filehash(Path(op.__file__))))
    op.ready()


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    opt=parser.add_mutually_exclusive_group(required=True)
    opt.add_argument('--child',nargs=2)
    opt.add_argument('--check-base')
    opt.add_argument('--verify')
    opt.add_argument('--after',nargs=2)
    opt.add_argument('--run')
    parser.add_argument('--only',nargs='+')
    args=parser.parse_args()
    if args.child:
        module,attempt=args.child
        op=register(module)
        require(Path(attempt).name==attempt,'Invalid attempt')
        d=w.RAW/attempt
        u=read(d/'RESERVATION.json')['unit']
        require(u in op.UNITS,'Unregistered worker')
        b.child(u,d)
    else:
        try:
            q.apply_profile()
            os.environ.update(OMP_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1',MKL_NUM_THREADS='1',
                              NUMEXPR_NUM_THREADS='1',CUDA_VISIBLE_DEVICES='')
            if args.check_base:
                check_base(args.check_base)
                print('Reviewed continuation inventory',len(op.base.UNITS))
                sys.exit(0)
            module=args.run or args.verify or args.after[0]
            op=register(module)
            names=args.only or op.UNITS
            if args.verify:
                print(digest(review(op,names)))
            elif args.after:
                start(op,names,args.after[1])
            else:
                admit(module,names)
        finally:
            freeze(w.STATE/'overhead'/(str(time.time_ns())+'.json'),
                   dict(at=now(),kind='R1 sensitivity fixture, review and supervision',cpu_seconds=time.process_time()))
