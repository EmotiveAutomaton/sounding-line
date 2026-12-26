"""
DESIGN CHECK (2026-12-26)
Lessons read: LESSONS sections 2 to 5 and CONTROLS sections 1 and 6.
Gates, null/alternative/direction: residual state or dominance can create false
positive contrasts under a null. Sparse pairs or excessive noise can hide a
plant under the alternative. Count all attempts and test both directions.
Verdict bands per arm, exhaustive: hold on identity or replay error, withhold
unsafe cells, qualify only on both nulls, dose order, balance, and recovery.
Keep earlier decisions and both multiplicity families fixed.
"""
import os
from concurrent.futures import ThreadPoolExecutor
import sys
import time

from runners.drive.cards.week17_esm_cal import UNIT, CHECK
from tools.week17_block import (
    RAW, REG, STATE, HEAD, UNITS, atomic, child, claim, digest, filehash, floor,
    freeze, math, native_identity, now, q, read, reg, require, review, validate, watch_paths,
)

UNITS[UNIT] = ('esm', [], 1.5, 300)
UNITS[CHECK] = ('esm_check', [], 1.5, 300)


def dispatch(item):
    u = item['unit']
    d = RAW/item['attempt']
    with claim(item,d):
        reason = None
        try:
            cmd = [sys.executable,'-B','-m','tools.week17_esm','--child',u,d.name]
            with q.K.measured_child(d,'execute',cmd) as p:
                me = native_identity(p.pid)
                freeze(d/'CHILD.json',dict(native=me,at=now()))
                while p.poll() is None:
                    floor()
                    require(not q.stopped() and not (STATE/'STOP').exists(),'Operator stop')
                    cpu = q.K.job_cpu(p)
                    if cpu>10*UNITS[u][3] and not (d/'FORECAST.json').exists():
                        freeze(d/'FORECAST.json',dict(at=now(),cpu=cpu,forecast=UNITS[u][3]))
                    atomic(d/'PROGRESS.json',dict(native=me,at=now(),cpu_seconds=cpu))
                    time.sleep(1)
                require(p.poll()==0,'Measured child exit '+str(p.poll()))
            floor()
            require(sum(p.stat().st_size for p in d.iterdir() if p.is_file())<2**30,'Output size')
            checks = read(d/'CHECKS.json')
            require(checks['replayed'] and checks['files'] and all(filehash(d/k)==h for k,h in checks['files'].items()),
                    'Invalid checkpoints')
            digest(read(d/'RESULT.json'))
        except Exception as exc:
            reason = str(exc)
        usage = read(d/'EXECUTE_JOB_USAGE.json')
        cost = usage['cpu_seconds']
        require(math.isfinite(cost) and cost>=0,'Missing accounting')
        freeze(d/'COST.json',dict(cpu_seconds=cost,at=now(),usage_sha256=filehash(d/'EXECUTE_JOB_USAGE.json'),
                                   reservation_sha256=filehash(d/'RESERVATION.json')))
        terminal = dict(unit=u,at=now(),review=item['hash'],cost_sha256=filehash(d/'COST.json'))
        if reason is not None:
            freeze(d/'FAILED.json',dict(**terminal,reason=reason))
            return 'failed'
        freeze(d/'COMPLETE.json',dict(**terminal,verified=True,result_sha256=filehash(d/'RESULT.json'),
                                      checks_sha256=filehash(d/'CHECKS.json')))
        return 'complete'


def arm(names):
    require(len(set(names))==len(names) and names,'Select unique units')
    q.apply_profile()
    os.environ.update(OPENBLAS_NUM_THREADS='1',MKL_NUM_THREADS='1',NUMEXPR_NUM_THREADS='1',
                      OMP_NUM_THREADS='1',CUDA_VISIBLE_DEVICES='')
    require(q.width() in (1,5),'Unexpected workstation gear')
    observed=reg.poll()
    require(len({u[4:] in reg.BINDS for u in names})==1,'Separate stage boundaries')
    items = [review(u) for u in names]
    with q.K.admission_lock(q.R.OLD_SLOTS):
        require(not q.stopped() and not (STATE/'STOP').exists(),'Operator stop')
        require(not any((RAW/i['attempt']).exists() for i in items),'Attempt already exists')
        b = STATE/'blocks'/str(time.time_ns())
        freeze(b/'PLAN.json',dict(at=now(),items=items,planned=q.width(),handoff=observed,design=filehash(REG),parent=HEAD))
        for it in items:
            d = RAW/it['attempt']
            d.mkdir(parents=True,exist_ok=False)
            freeze(d/'RESERVATION.json',dict(unit=it['unit'],campaign='W17',block=b.name,review=it,
                    at=now(),stage='queue',threads=1,cap=None,deadline=None))
        watch_paths(b,items)
    owner = native_identity()
    print('Admitted',b.name,owner['pid'],flush=True)
    states = dict.fromkeys(names,'ready')
    def update():
        atomic(b/'STATUS.json',dict(native=owner,at=now(),states=states))
    update()
    with ThreadPoolExecutor(max_workers=q.width()) as pool:
        futures = {pool.submit(dispatch,it):it for it in items}
        while futures:
            for future,it in list(futures.items()):
                u = it['unit']
                if future.done():
                    try:
                        states[u] = future.result()
                    except Exception as exc:
                        states[u] = 'held'
                        freeze(b/(u+'-hold.json'),dict(reason=str(exc),at=now()))
                    del futures[future]
                elif (RAW/it['attempt']/'START.json').exists():
                    states[u] = 'running'
            update()
            if futures:
                time.sleep(2)
    freeze(b/'BLOCK_DONE.json',dict(block=b.name,states=states,at=now(),plan=filehash(b/'PLAN.json')))
    print(states,flush=True)


if __name__ == '__main__':
    if sys.argv[1:2] == ['--child']:
        require(sys.argv[2] in (UNIT, CHECK), 'Wrong unit')
        child(sys.argv[2], RAW / sys.argv[3])
    else:
        try:
            require(sys.argv[1:] == ['--arm-reviewed'], 'Use --arm-reviewed')
            for name in (UNIT, CHECK):
                arm([name])
                require(any((p / 'COMPLETE.json').exists() for p in RAW.glob(name + '*')), 'Check terminal')
        finally:
            freeze(STATE / 'overhead' / (str(time.time_ns()) + '.json'),
                   dict(at=now(), cpu_seconds=time.process_time(), kind='ESM supervision'))
