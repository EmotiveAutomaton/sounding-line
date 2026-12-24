"""Re-admit just the failed Week 17 diary verifier after an explicit source check.
DESIGN CHECK (2026-12-24)
Lessons read: LESSONS sections 2 to 5 and CONTROLS sections 1 and 6.
Gates, null/alternative/direction: a gap counted as zero can create a false positive
under the null or falsely depress recovery under the alternative. Keep the original
per-contrast complete-case masks and independent reconstruction.
Verdict bands per arm, exhaustive: hold on broken inputs or disagreement.
Otherwise require both complete records for the original disposition.
"""
import math
import os
from pathlib import Path
import sys
import time
from tools import week17_pairs as p
from runners.drive.cards import week17 as w, week17_gate as gate
from runners.drive.cards.week15 import require, digest
from runners.stage14.common import REPO,atomic,freeze,now,filehash,read
from runners.stage9.process_identity import native_identity,is_same_live_process

UNIT='W17-CHECK17-NONFUNG-1'
ORIGINAL=w.RAW/UNIT
b,q=p.block,p.q
b.UNITS[UNIT]=('check_nonfung_retry',w.parents('CHECK17-NONFUNG-1'),4,4000)


def execute(item):
    u = item['unit']
    d = w.RAW/item['attempt']
    with b.claim(item,d):
        issue = None
        try:
            with q.K.measured_child(d,'execute',[sys.executable,"-B","-m","tools.week17_diary_retry"]+['--child',u,d.name]) as child:
                ident = native_identity(child.pid)
                freeze(d/'CHILD.json',dict(native=ident,at=now()))
                while child.poll() is None:
                    b.floor()
                    require(not q.stopped() and not (w.STATE/'STOP').exists(),'Operator stop')
                    cpu = q.K.job_cpu(child)
                    if cpu>10*b.UNITS[u][3] and not (d/'FORECAST.json').exists():
                        freeze(d/'FORECAST.json',dict(at=now(),cpu=cpu,forecast=b.UNITS[u][3]))
                    atomic(d/'PROGRESS.json',dict(native=ident,at=now(),cpu_seconds=cpu))
                    time.sleep(1)
                require(child.poll()==0, 'Native child exit '+str(child.poll()))
            b.floor()
            checks = read(d/'CHECKS.json')
            require(checks['replayed'] and checks['files'] and
                    checks['files']=={p.name:filehash(p) for p in d.glob('cell-*.json')},'Checkpoints')
            require(sum(p.stat().st_size for p in d.iterdir() if p.is_file())<2**30,'Output size')
            b.validate(item)
            require(read(d/'RESULT.json')['sample']>0, 'Empty result')
        except Exception as e:
            issue = str(e)
        usage = read(d/'EXECUTE_JOB_USAGE.json')
        cpu = usage['cpu_seconds']
        require(math.isfinite(cpu) and cpu>=0, 'Charge')
        freeze(d/'COST.json',dict(cpu_seconds=cpu,at=now(),usage_sha256=filehash(d/'EXECUTE_JOB_USAGE.json'),
                                  reservation_sha256=filehash(d/'RESERVATION.json')))
        term = dict(unit=u,at=now(),review=item['hash'],cost_sha256=filehash(d/'COST.json'))
        if issue is not None:
            freeze(d/'FAILED.json',dict(term,reason=issue))
            return 'failed'
        freeze(d/'COMPLETE.json',dict(term,verified=True,result_sha256=filehash(d/'RESULT.json'),
                                      checks_sha256=filehash(d/'CHECKS.json')))
        return 'complete'


def review():
    old=read(ORIGINAL/'RESERVATION.json')
    folder=w.STATE/'blocks'/old['block']
    plan=read(folder/'PLAN.json')
    failed=read(ORIGINAL/'FAILED.json')
    charge=read(ORIGINAL/'COST.json')
    block=read(folder/'BLOCK_DONE.json')
    original_review=w.STATE/'reviews'/old['review']['review']
    require(failed['review']==filehash(original_review)==old['review']['hash']
            and failed['cost_sha256']==filehash(ORIGINAL/'COST.json')
            and charge['usage_sha256']==filehash(ORIGINAL/'EXECUTE_JOB_USAGE.json')
            and charge['reservation_sha256']==filehash(ORIGINAL/'RESERVATION.json')
            and block['plan']==filehash(folder/'PLAN.json') and old['review'] in plan['items']
            and block['states']=={UNIT:'failed','W17-NONFUNG-1':'complete'}
            and not is_same_live_process(read(ORIGINAL/'CHILD.json')['native'])
            and not (ORIGINAL/'RESULT.json').exists(),'Inspect old diary attempt')
    require(gate.barrier()['NONFUNG-1']['passed'],'Hold by calibration')
    primary=gate.authenticated('NONFUNG-1')[0]
    require(read(primary/'RESERVATION.json')['block']==folder.name,'Changed primary')
    item=b.review(UNIT)
    new=b.validate(item)
    require(item['attempt']==UNIT+'-repair1','Review later attempts separately')
    require(all(new['pins'].get(f)==h for f,h in read(original_review)['pins'].items()),'Changed original verifier input')
    return item


def resume(key):
    item=review()
    require(key==item['hash'],'Reverify sources')
    owner=native_identity()
    folder=w.STATE/'blocks'/str(time.time_ns())
    d=w.RAW/item['attempt']
    with q.K.admission_lock(q.R.OLD_SLOTS):
        require(q.width()==5 and not q.stopped() and not (w.STATE/'STOP').exists()
                and not d.exists(),'Gear, hold or existing attempt')
        freeze(folder/'PLAN.json',dict(at=now(),items=[item],owner=owner,planned=5,handoff=w.poll(),
               parent=filehash(ORIGINAL/'FAILED.json'),approval=key))
        b.watch_paths(folder,[item])
        d.mkdir(exist_ok=False)
        freeze(d/'RESERVATION.json',dict(unit=UNIT,campaign='W17',block=folder.name,
               review=item,at=now(),stage='queue',threads=1,cap=None,deadline=None))
    atomic(folder/'STATUS.json',dict(at=now(),native=owner,states={UNIT:'ready'}))
    state='held'
    try:
        state=execute(item)
    except Exception as exc:
        freeze(folder/'HOLD.json',dict(reason=str(exc),at=now()))
        raise
    finally:
        freeze(folder/'BLOCK_DONE.json',dict(block=folder.name,states={UNIT:state},
               at=now(),plan=filehash(folder/'PLAN.json')))
    require(state=='complete','Diary check needs review')


if __name__=='__main__':
    try:
        q.apply_profile()
        os.environ.update(OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1',MKL_NUM_THREADS='1',
                          NUMEXPR_NUM_THREADS='1',CUDA_VISIBLE_DEVICES='')
        if len(sys.argv)==4 and sys.argv[1]=='--child':
            require(sys.argv[2:]==[UNIT,UNIT+'-repair1'],'Wrong child')
            b.child(UNIT,w.RAW/sys.argv[3])
        elif sys.argv[1:] == ['--verify']:
            print(review()['hash'])
        elif len(sys.argv)==3 and sys.argv[1]=='--after':
            resume(sys.argv[2])
        else:
            raise ValueError('Require --verify or --after')
    finally:
        if '--child' not in sys.argv:
            freeze(w.STATE/'overhead'/(str(time.time_ns())+'.json'),
               dict(at=now(),kind='diary verifier recovery',cpu_seconds=time.process_time()))
