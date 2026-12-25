"""One-use continuation from authenticated W17 R1 baseline worlds to sensitivity.
DESIGN CHECK (2026-12-25)
Lessons read: LESSONS sections 2 to 5 and CONTROLS sections 1 and 6.
Gates, null/alternative/direction: an incomplete parent biases the sensitivity
estimate in either direction. Missing or changed evidence never grants access.
Verdict bands per arm, exhaustive: hold on any mismatch, stop or failed attempt.
Admit exactly the reviewed synthetic worlds once after the complete predecessor.
"""
import os
import sys
import time
from pathlib import Path
from runners.drive.cards.week15 import require,digest
from runners.drive.cards import week17 as w
from runners.stage14.common import REPO,atomic,freeze,now,read,filehash
from runners.stage9.process_identity import is_same_live_process,native_identity
from tools import week17_advance as parent, week17_r1_slots as supervisor

op=supervisor.register('r1_sensitivity')
HOME=w.STATE/'r1'/'plans'


def protocol():
    paths=[Path(__file__),Path(supervisor.__file__),Path(op.__file__),Path(op.precision.__file__),
        Path(op.laws.__file__),Path(op.laws.paired.__file__),Path(op.laws.c.__file__),
        Path(op.laws.m.__file__),Path(op.laws.temporal.__file__),Path(parent.__file__),op.DOC,
        w.DESIGN/'R1_PRECISION.md',REPO/'tests/test_week17_r1_laws.py',
        REPO/'tests/test_week17_r1_sensitivity.py',REPO/'tests/test_week17_r1_precision.py',
        REPO/'tests/test_week17_r1_after.py']
    return parent.pinned(paths)


def predecessor(key):
    require(len(key)==64 and all(c in '0123456789abcdef' for c in key),'Unknown predecessor')
    path=parent.HOME/key
    first=read(path/'PLAN.json')
    require(digest(first)==key and not (path/'HOLD.json').exists(),'Invalid predecessor')
    parent.validate(first)
    return path


def prepare(key):
    root=predecessor(key)
    prior=read(root/'WAITING.json')
    require(prior['key']==key and is_same_live_process(prior['native']),'Missing supervisor')
    require(not op.EVIDENCE.exists() and not any((w.RAW/u).exists() for u in op.UNITS),'Already started')
    require(len(op.UNITS)==407 and len(set(op.UNITS))==407,'Wrong roster')
    return dict(key=key,native=prior['native'],sources=protocol(),jobs=op.UNITS,
                fixtures=digest([op.fixture(u) for u in op.UNITS]))


def transition(held,done,alive):
    if held:return 'hold'
    if done:return 'verify'
    return 'wait' if alive else 'hold'


def guarded(plan):
    require(protocol()==plan['sources'] and plan['jobs']==op.UNITS and
            digest([op.fixture(u) for u in op.UNITS])==plan['fixtures'],'Changed sensitivity')
    return predecessor(plan['key'])


def start(path):
    plan=read(path/'PLAN.json')
    require(digest(plan)==path.name and path.parent==HOME,'Wrong plan')
    with supervisor.q.K.admission_lock(supervisor.q.R.OLD_SLOTS):
        require(not (path/'WAITING.json').exists(),'Duplicate owner')
        freeze(path/'WAITING.json',dict(at=now(),key=path.name,native=native_identity()))
    try:
        first=guarded(plan)
        require(read(first/'WAITING.json')['native']==plan['native'],'Changed controller')
        while True:
            parent.invariant()
            # Read the terminal markers after checking identity to cover a simultaneous exit.
            alive=is_same_live_process(plan['native'])
            state=transition((first/'HOLD.json').exists(),(first/'DONE.json').exists(),alive)
            require(state!='hold','Predecessor held or lost')
            if state=='verify':
                break
            atomic(path/'PULSE.json',dict(at=now(),phase='waiting for deep bank receipts'))
            time.sleep(60)
        guarded(plan)
        require(not op.EVIDENCE.exists() and not any((w.RAW/u).exists() for u in op.UNITS),'Already started')
        supervisor.check_base(plan['key'])
        guarded(plan)
        items=supervisor.review(op,op.UNITS)
        guarded(plan)
        freeze(path/'APPROVED.json',dict(at=now(),proof=filehash(op.EVIDENCE),items=items,key=digest(items)))
        block=supervisor.start(op,op.UNITS,digest(items))
        freeze(path/'DONE.json',dict(at=now(),block=block.name,receipt=filehash(block/'BLOCK_DONE.json')))
    except BaseException as exc:
        freeze(path/'HOLD.json',dict(at=now(),error=type(exc).__name__,message=str(exc)[:160]))
        raise
    finally:
        freeze(w.STATE/'overhead'/(str(time.time_ns())+'.json'),
            dict(at=now(),kind='R1 precision review and sensitivity coordinator',cpu_seconds=time.process_time()))


if __name__=='__main__':
    supervisor.q.apply_profile()
    os.environ.update(OMP_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1',MKL_NUM_THREADS='1',
                      NUMEXPR_NUM_THREADS='1',CUDA_VISIBLE_DEVICES='')
    require(len(sys.argv)==2 and len(sys.argv[1])==64 and all(c in '0123456789abcdef' for c in sys.argv[1]),'Key')
    start(HOME/sys.argv[1])
