"""One extra, parent-dependent control using the original F22 admission and child checks.
DESIGN CHECK (2026-12-22)
Lessons read: LESSONS sections 3 through 5 and CONTROLS section 1.
Gates, null/alternative/direction: under the null and under the alternative
the same identity checks apply. The failure direction can be either sign
when a different control or threshold is used.
Verdict bands per arm, exhaustive: reject broken pins, wait for a slot,
account for failure, otherwise check every checkpoint before completion.
"""
import argparse
import sys
import time
import math

from tools import week15_f22 as f
from runners.stage14.common import atomic, freeze, filehash, now, read
from runners.drive.cards.week15_f22_noise import UNIT, NOTE
from runners.drive.cards.week15 import require
from runners.stage9.process_identity import native_identity

q = f.q


def include():
    # The original module and seven reviews are frozen. Only this entry point
    # and its return add the single, explicitly named sensitivity check.
    spec = ('noise','PREEMPT-cal',3,60)
    require(f.UNITS.setdefault(UNIT,spec) == spec, 'Study conflict')


def execute(d, item):
    with f.claim(item,d):
        reason = None
        try:
            cmd = [sys.executable,'-B','-m','tools.week15_f22_control','--child',d.name]
            with q.K.measured_child(d,'execute',cmd) as proc:
                native = native_identity(proc.pid)
                freeze(d/'CHILD.json',dict(native=native,at=now()))
                while proc.poll() is None:
                    f.floor()
                    require(not q.stopped() and not (f.STATE/'STOP').exists(),'Operator stop')
                    cpu = q.K.job_cpu(proc)
                    if cpu > 600 and not (d/'FORECAST.json').exists():
                        freeze(d/'FORECAST.json',dict(at=now(),cpu=cpu,forecast=60))
                    atomic(d/'PROGRESS.json',dict(native=native,at=now(),cpu_seconds=cpu))
                    time.sleep(1)
                require(proc.poll() == 0,'Measured child exit '+str(proc.poll()))
            f.floor()
            require(sum(p.stat().st_size for p in d.iterdir() if p.is_file()) < 2**30, 'Output size')
            checks = read(d/'CHECKS.json')
            require(checks['replayed'] and len(checks['files']) == 20 and
                    all(filehash(d/k) == h for k,h in checks['files'].items()), 'Control checkpoints')
            f.digest(read(d/'RESULT.json'))
        except Exception as exc:
            reason = str(exc)
        cpu = read(d/'EXECUTE_JOB_USAGE.json')['cpu_seconds']
        require(math.isfinite(cpu) and cpu >= 0, 'Unaccounted attempt')
        freeze(d/'COST.json',dict(cpu_seconds=cpu,at=now(),usage_sha256=filehash(d/'EXECUTE_JOB_USAGE.json'),
                                   reservation_sha256=filehash(d/'RESERVATION.json')))
        terminal = dict(unit=UNIT,at=now(),review=item['hash'],cost_sha256=filehash(d/'COST.json'))
        if reason is not None:
            freeze(d/'FAILED.json',dict(**terminal,reason=reason))
            return 'failed'
        freeze(d/'COMPLETE.json',dict(**terminal,verified=True,result_sha256=filehash(d/'RESULT.json'),
                                      checks_sha256=filehash(d/'CHECKS.json')))
        return 'complete'


def main():
    parser = argparse.ArgumentParser()
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument('--verify',action='store_true')
    mode.add_argument('--arm-reviewed',metavar='REVIEW_HASH')
    mode.add_argument('--child',choices=(UNIT, UNIT+'-repair1'))
    args = parser.parse_args()
    include()
    if args.child:
        return f.child(UNIT,f.RAW/args.child)
    q.apply_profile()
    item = f.review(UNIT)
    review = f.validate(item)
    if args.verify:
        print(item['hash'],review['fixture'])
        return
    require(item['hash'] == args.arm_reviewed,'Different control review')
    d = f.RAW/item['attempt']
    with q.K.admission_lock(q.R.OLD_SLOTS):
        require(not q.stopped() and not (f.STATE/'STOP').exists() and not d.exists(),'Admission unavailable')
        b = f.STATE/'blocks'/str(time.time_ns())
        freeze(b/'PLAN.json',dict(at=now(),items=[item],planned=q.width(),design=filehash(f.REG),
                                   supplement=filehash(NOTE),parent=f.HEAD))
        d.mkdir(parents=True,exist_ok=False)
        freeze(d/'RESERVATION.json',dict(unit=UNIT,campaign='W15-F22',block=b.name,review=item,
                                         at=now(),stage='queue',threads=1,cap=None,deadline=None))
        q.watch_paths(b,[dict(attempt='F22/'+item['attempt'])])
    owner = native_identity()
    def update(state):
        atomic(b/'STATUS.json',dict(native=owner,at=now(),states={UNIT:state}))
    update('admitted')
    try:
        state = execute(d,item)
    except Exception as exc:
        freeze(b/(UNIT+'-hold.json'),dict(reason=str(exc),at=now()))
        update('held')
        raise
    update(state)
    freeze(b/'BLOCK_DONE.json',dict(block=b.name,states={UNIT:state},at=now(),plan=filehash(b/'PLAN.json')))
    print(state,flush=True)


if __name__ == '__main__':
    try:
        main()
    finally:
        if '--child' not in sys.argv:
            freeze(f.STATE/'overhead'/f'{time.time_ns()}.json',
                   dict(at=now(),cpu_seconds=time.process_time(),kind='supervision or verification'))
