"""Week 17 public history audit with the standard comparison dispatcher.

DESIGN CHECK (2026-12-25)
Lessons read: LESSONS sections 2 to 5 and CONTROLS sections 1 and 6.
Gates, null/alternative/direction: partial counts can bias disclosure decisions
in either direction. Require reviewed inputs, fixtures, fresh leases and costs.
Verdict bands per arm, exhaustive: retain failures, otherwise verify replay
before considering historical support. No effect estimated or released."""
# Set the profile before numerical libraries import in the native child.
# Windows launchers can normalize an empty CUDA setting in transit.
import os
if __name__ == '__main__':
    os.environ.update(OMP_NUM_THREADS='1', OPENBLAS_NUM_THREADS='1', MKL_NUM_THREADS='1',
                      NUMEXPR_NUM_THREADS='1', CUDA_VISIBLE_DEVICES='')

from concurrent.futures import ThreadPoolExecutor
from runners.drive.cards.week15 import digest
import argparse
import math
from pathlib import Path
import sys
import time
from runners.drive.cards import week17 as w, week17_gate as gate
from runners.drive.cards.week15 import require
from runners.stage14.common import atomic, filehash, freeze, now, read
from runners.stage9.process_identity import native_identity
from tools import week17_block as b

q = b.q

import importlib


def register(module):
    require(module == 'public_history',
            'Unknown companion adapter')
    op = importlib.import_module('runners.drive.cards.week17_'+module)
    for u in op.UNITS:
        b.UNITS[u]=(module,op.PARENTS,op.MEMORY,op.FORECAST)
    return op


def cpu_only():
    # A historical reader can set its own environment at import. Restore
    # the current contract after importing it, before entering the worker.
    os.environ.update(OMP_NUM_THREADS='1', OPENBLAS_NUM_THREADS='1', MKL_NUM_THREADS='1',
                      NUMEXPR_NUM_THREADS='1', CUDA_VISIBLE_DEVICES='')
    q.apply_profile()
    require(os.environ['CUDA_VISIBLE_DEVICES'] == '' and os.environ['OMP_NUM_THREADS'] == '1',
            'Native profile mismatch')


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
    with b.claim(item,d):
        issue=None
        try:
            cmd=[sys.executable,'-B','-m','tools.week17_public_history','--child',b.UNITS[UNIT][0],d.name]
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
    print('Admitted',folder.name,states,flush=True)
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


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    opt=parser.add_mutually_exclusive_group(required=True)
    opt.add_argument('--child',nargs=2)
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
        cpu_only()
        b.child(u,d)
    else:
        try:
            q.apply_profile()
            os.environ.update(OMP_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1',MKL_NUM_THREADS='1',
                              NUMEXPR_NUM_THREADS='1',CUDA_VISIBLE_DEVICES='')
            module=args.run or args.verify or args.after[0]
            op=register(module)
            cpu_only()
            names=args.only or op.UNITS
            if args.verify:
                print(digest(review(op,names)))
            elif args.after:
                start(op,names,args.after[1])
            else:
                admit(module,names)
        finally:
            freeze(w.STATE/'overhead'/(str(time.time_ns())+'.json'),
                   dict(at=now(),kind='Stage four fixture, review and supervision',cpu_seconds=time.process_time()))
