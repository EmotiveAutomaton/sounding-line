"""Admit independently reviewed units only after authenticated parents, including repairs."""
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

from runners.drive.cards import week17_joint_records as proof

HELD = ('PERSON-2','PERSON-5','PERSON-6','NONFUNG-2','WASH-2')
GROUPS = {'joint':['SOCIAL-1','CHECK17-SOCIAL-1'], 'correction':[w.HOLM],
          'controls':list(HELD)}
for k in GROUPS['joint']:
    mod = 'check_social_1' if k.startswith('CHECK') else 'social_1'
    b.UNITS['W17-'+k] = (mod,w.parents(k),4,4000)
b.UNITS['W17-'+w.HOLM] = ('family_review',w.PAIRS,2,60)
for k in HELD:
    b.UNITS['W17-'+k] = ('companion_control',w.parents(k)+[k+'-cal'],2,60)


def review(group):
    names=['W17-'+k for k in GROUPS[group]]
    require(q.width()==5 and not q.stopped() and not (w.STATE/'STOP').exists(),'Gear or stop')
    for parent in sorted({p for u in names for p in b.UNITS[u][1]}):
        gate.authenticated(parent)
    if group=='joint':
        require(gate.barrier()['SOCIAL-1']['passed'], 'SOCIAL-1 calibration')
    if group=='correction':
        op=b.operator(names[0])
        op.adjudicate(op.verified_pairs())
    if group=='controls':
        for key in HELD:
            b.operator('W17-'+key).refusal(key)
    items=[b.review(name) for name in names]
    for item in items:
        rev=b.validate(item)
        require(rev['pins'][str(Path(__file__).resolve())]==filehash(Path(__file__)), 'Unpinned launcher')
    return items


def measured(item):
    UNIT=item["unit"]
    d=w.RAW/item['attempt']
    with b.claim(item,d):
        issue=None
        try:
            cmd=[sys.executable,'-B','-m','tools.week17_wave','--child',d.name]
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


def start(group,key):
    items=review(group)
    require(key==digest(items),'Changed admission')
    handoff=w.poll()
    folder=w.STATE/'blocks'/str(time.time_ns())
    owner=native_identity()
    with q.K.admission_lock(q.R.OLD_SLOTS):
        require(q.width()==5 and not q.stopped() and not (w.STATE/'STOP').exists(),'Gear or stop')
        require(all(not (w.RAW/item['attempt']).exists() for item in items), 'Duplicate')
        freeze(folder/'PLAN.json',dict(at=now(),owner=owner,items=items,planned=5,approval=key,
               handoff=handoff,parent=[filehash(w.completed(k)/'COMPLETE.json') for k in sorted({p for i in items for p in b.UNITS[i['unit']][1]})]))
        b.watch_paths(folder,items)
        for item in items:
            d=w.RAW/item['attempt']
            d.mkdir(exist_ok=False)
            freeze(d/'RESERVATION.json',dict(unit=item['unit'],campaign='W17',block=folder.name,
                   review=item,at=now(),stage='queue',threads=1,cap=None,deadline=None))
    states=dict.fromkeys([x['unit'] for x in items],'ready')
    def status():
        atomic(folder/'STATUS.json',dict(at=now(),native=owner,states=states))
    status()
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



    print('Verified terminal batch',group,folder.name,len(items),flush=True)
    return folder


def proceed(group):
    items = review(group)
    stamp = digest(items)
    print('Reviewed', group, stamp, now(), flush=True)
    return start(group, stamp)


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    part=parser.add_mutually_exclusive_group(required=True)
    part.add_argument('--child')
    part.add_argument('--precheck',choices=GROUPS)
    part.add_argument('--after',nargs=2)
    arg=parser.parse_args()
    if arg.child:
        require(Path(arg.child).name==arg.child,'Attempt')
        d=w.RAW/arg.child
        u=read(d/'RESERVATION.json')['unit']
        require(any(u=='W17-'+k for v in GROUPS.values() for k in v),'Unknown child')
        b.child(u,d)
    else:
        try:
            q.apply_profile()
            os.environ.update(OMP_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1',MKL_NUM_THREADS='1',
                              NUMEXPR_NUM_THREADS='1',CUDA_VISIBLE_DEVICES='')
            if arg.precheck:
                print(digest(review(arg.precheck)))
            else:
                start(*arg.after)
        finally:
            freeze(w.STATE/'overhead'/(str(time.time_ns())+'.json'),
                   dict(at=now(),kind='Protected and companion admission',cpu_seconds=time.process_time()))
