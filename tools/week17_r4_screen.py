"""Verify two Week 17 diary memberships under the standard worker lease.
DESIGN CHECK (2026-12-28)
Lessons read: LESSONS sections 2 to 5 and CONTROLS sections 1 and 6.
Gates, null/alternative/direction: under the null, an identical repeated
roster does not split a released population. Under the alternative, a
large marginal count can still leave a small complement or intersection.
A wrong row order can incorrectly release or suppress a cell.
Verdict bands per arm, exhaustive: reject changed counts or fingerprints.
Any nonempty piece below eleven prevents release. A missing witness
leaves the decision unresolved pending exhaustive historical review.
No contrasts, member lists, subgroup counts or human estimates leave this check.
"""
import argparse
import math
import os
from pathlib import Path
import sys
import time
from runners.drive.cards import week17 as w, week17_r4_screen as op
from runners.drive.cards.week15 import require
from runners.stage14.common import atomic, filehash, freeze, now, read
from runners.stage9.process_identity import native_identity
from tools import week17_block as b

q = b.q
UNIT = op.UNIT
b.UNITS[UNIT]=('r4_screen',op.PARENTS,4,240)


def review():
    op.original()
    item=b.review(UNIT)
    new=b.validate(item)
    for k in op.PARENTS:
        src=w.completed(k)
        r=read(src/'RESERVATION.json')['review']
        parent=read(w.STATE/'reviews'/r['review'])
        for filename,sha in parent['pins'].items():
            require(filehash(Path(filename))==sha,'Original source changed')
            if filename in new['pins']:
                require(new['pins'][filename]==sha,'Replay drift')
    return item


def measured(item,folder,owner):
    d=w.RAW/item['attempt']
    with b.claim(item,d):
        issue=None
        try:
            cmd=[sys.executable,'-B','-m','tools.week17_r4_screen','--child',d.name]
            with q.K.measured_child(d,'execute',cmd) as child:
                ident=native_identity(child.pid)
                freeze(d/'CHILD.json',dict(native=ident,at=now()))
                atomic(folder/'STATUS.json',dict(at=now(),native=owner,states={UNIT:'running'}))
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
            require(checks['replayed'] and checks['files']=={'cell-support.json':filehash(d/'cell-support.json')},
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


def start(key):
    item=review()
    require(item['hash']==key,'Changed approval')
    owner=native_identity()
    folder=w.STATE/'blocks'/str(time.time_ns())
    d=w.RAW/item['attempt']
    handoff=w.poll()
    with q.K.admission_lock(q.R.OLD_SLOTS):
        require(q.width()==5 and not q.stopped() and not (w.STATE/'STOP').exists()
                and not d.exists(),'Gear, hold or existing attempt')
        freeze(folder/'PLAN.json',dict(at=now(),items=[item],owner=owner,planned=1,handoff=handoff,
               parent=[filehash(w.completed(k)/'COMPLETE.json') for k in op.PARENTS],approval=key))
        b.watch_paths(folder,[item])
        d.mkdir(exist_ok=False)
        freeze(d/'RESERVATION.json',dict(unit=UNIT,campaign='W17',block=folder.name,review=item,
               at=now(),stage='queue',threads=1,cap=None,deadline=None))
    atomic(folder/'STATUS.json',dict(at=now(),native=owner,states={UNIT:'ready'}))
    state='held'
    try:
        state=measured(item,folder,owner)
    except Exception as exc:
        freeze(folder/'HOLD.json',dict(reason=str(exc),at=now()))
        raise
    finally:
        atomic(folder/'STATUS.json',dict(at=now(),native=owner,states={UNIT:state}))
        freeze(folder/'BLOCK_DONE.json',dict(block=folder.name,states={UNIT:state},
               at=now(),plan=filehash(folder/'PLAN.json')))
    require(state=='complete','Inspect R4 membership audit')


if __name__=='__main__':
    p=argparse.ArgumentParser()
    mode=p.add_mutually_exclusive_group(required=True)
    mode.add_argument('--verify',action='store_true')
    mode.add_argument('--after')
    mode.add_argument('--child')
    args=p.parse_args()
    try:
        q.apply_profile()
        os.environ.update(OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1',MKL_NUM_THREADS='1',
                          NUMEXPR_NUM_THREADS='1',CUDA_VISIBLE_DEVICES='')
        if args.child:
            require(args.child in (UNIT,UNIT+'-repair1',UNIT+'-repair2'),'Wrong child')
            b.child(UNIT,w.RAW/args.child)
        elif args.verify:
            print(review()['hash'])
        else:
            start(args.after)
    finally:
        if not args.child:
            freeze(w.STATE/'overhead'/(str(time.time_ns())+'.json'),
                   dict(at=now(),kind='R4 membership review',cpu_seconds=time.process_time()))
