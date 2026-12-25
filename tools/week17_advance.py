"""One-use W17 handoff from the last companion to intake, then deep banks.
DESIGN CHECK (2026-12-25)
Lessons read: LESSONS sections 2 to 5 and CONTROLS sections 1 and 6.
Gates, null/alternative/direction: under the null changed control sources bias
false calls in either direction. Under the alternative, omitted weak panels can
inflate apparent recovery. Refuse any change between preparation and admission.
Verdict bands per arm, exhaustive: preserve failed attempts, record a hold on
drift, and verify every successful transition. No scientific release or retry.
"""
from pathlib import Path
import sys,time,os
from runners.drive.cards import week17 as w,week17_gate as gate
from runners.drive.cards.week15 import require,digest
from runners.stage14.common import REPO,now,read,filehash,freeze,atomic
from runners.stage9.process_identity import is_same_live_process,native_identity
from tools import week17_final_slots as fin,week17_observed_slots as obs

AUDIO=fin.register('intake_pair')
BANK=obs.register('reserve_bank')
HOME=w.STATE/'successors'
CALL='DERIVE-candor'
UNLOCKS=('DERIVE-emogator','DERIVE-cremad')
DOC=w.DESIGN/'ADVANCE.md'
TEST=REPO/'tests/test_week17_advance.py'


def pinned(files):
    return {str(p.resolve()):filehash(p) for p in sorted(set(files))}


def invariant():
    require(fin.q.width()==5 and not fin.q.stopped() and not (w.STATE/'STOP').exists(),'Gear or hold')
    AUDIO.cal.home.home()
    intake=w.poll()
    require(set(intake['candidates'])=={'DERIVE-cremad'} and
            'emogator-wav-projection' in intake['slugs'],'Recheck R47')
    return intake


def static_files():
    # Do not pin generated status or bookkeeping that changes as work completes.
    paths=[Path(__file__),DOC,TEST,w.SHEET,w.PREFLIGHT,w.STATE/'T0.json',
        *[Path(m.__file__) for m in (w,gate,fin,obs,fin.b,fin.q,fin.q.K,fin.q.R,AUDIO,AUDIO.cal,
                                     BANK,BANK.addition,BANK.bank,*BANK.OPS.values())],
        BANK.DOC,REPO/'tests/test_week17_reserve_bank.py',
        w.DESIGN/'R1_ADDENDUM.md',BANK.addition.a.SHEET,BANK.addition.a.PREFLIGHT,BANK.addition.a.STATE/'AUDIT.json']
    for u in AUDIO.UNITS:
        paths.extend(AUDIO.inputs(u))
    for code in BANK.BANKS:
        paths.extend(BANK.OPS[code].inputs(BANK.origin(code)))
    for code in BANK.addition.a.BASE:
        paths.extend([BANK.addition.a.completed(code)/'COMPLETE.json',BANK.addition.a.STATE/'published'/(code+'.json')])
    return paths


def parent(name):
    d,done,ck=gate.authenticated(name)
    job=read(d/'RESERVATION.json')
    root=w.STATE/'blocks'/job['block']
    require((root/'BLOCK_DONE.json').exists(),'Worker has not released its block')
    finish=read(root/'BLOCK_DONE.json')
    require(finish['plan']==filehash(root/'PLAN.json') and finish['states'][done['unit']]=='complete'
            and job['review'] in read(root/'PLAN.json')['items'],'Parent block verification')
    return filehash(d/'COMPLETE.json')


def call_dir():
    first=w.RAW/('W17-'+CALL)
    # Follow only consecutive separately charged, failed attempts.
    for j in range(3):
        d=first if j==0 else first.with_name(first.name+'-repair'+str(j))
        if not (d/'FAILED.json').exists():
            require((d/'RESERVATION.json').is_file(),'Await native admission')
            return d
        require(not (d/'COMPLETE.json').exists() and read(d/'FAILED.json')['cost_sha256']==filehash(d/'COST.json')
                and read(d/'COST.json')['usage_sha256']==filehash(d/'EXECUTE_JOB_USAGE.json')
                and read(d/'COST.json')['reservation_sha256']==filehash(d/'RESERVATION.json'),'Unverified earlier cost')
    raise ValueError('No remaining attempt')


def target():
    d=call_dir()
    plan=read(d/'RESERVATION.json')
    key=w.STATE/'blocks'/plan['block']
    q=read(key/'PLAN.json')
    require(q['approval']==digest(q['items']) and plan['review'] in q['items'],'Call admission')
    require(plan['review']['attempt']==d.name and plan['unit']=='W17-'+CALL,'Attempt drift')
    return dict(attempt=d.name,root=str(key),plan=filehash(key/'PLAN.json'),reservation=filehash(d/'RESERVATION.json'),
                review=plan['review']['hash'],native=read(d/'CHILD.json')['native'],owner=q['owner'])


def audit():
    intake=invariant()
    base={k:filehash(gate.authenticated(k)[0]/'COMPLETE.json') for k in AUDIO.PARENTS if k!=CALL}
    require(not any((w.RAW/name).exists() for name in [*AUDIO.UNITS,*BANK.UNITS]),'Already scheduled')
    for arm in ('A4','C1'):
        AUDIO.controls(arm)
    return dict(immutable=pinned(static_files()),intake=intake,parent=base,call=target(),
         prefixes=digest(BANK.plan()),jobs=[*AUDIO.UNITS,*BANK.UNITS],
         fixtures=digest([op.fixture(u) for op in (AUDIO,BANK) for u in op.UNITS]))


def validate(plan):
    require(invariant()==plan['intake'] and pinned(static_files())==plan['immutable'],'Source or intake changed')
    for k,value in plan['parent'].items():
        require(filehash(gate.authenticated(k)[0]/'COMPLETE.json')==value,'Companion drift')


def state(failure,complete,controller,child):
    if failure:return 'hold'
    if complete:return 'ready'
    if not controller:return 'hold'
    return 'executing' if child else 'finishing'


def wait(plan,path):
    d=call_dir()
    root=Path(plan['call']['root'])
    require(target()==plan['call'],'Wrong worker')
    while True:
        invariant()
        action=state((d/'FAILED.json').exists(),(root/'BLOCK_DONE.json').exists(),
                     is_same_live_process(plan['call']['owner']),is_same_live_process(plan['call']['native']))
        require(action!='hold','Call failed or owner lost')
        if action=='ready':break
        if action=='finishing':
            require((d/'COMPLETE.json').exists() or is_same_live_process(plan['call']['owner']),'Missing exit')
        atomic(path/'PULSE.json',dict(at=now(),phase=action,source=plan['call']['review']))
        time.sleep(15)
    require(parent(CALL)==filehash(d/'COMPLETE.json') and read(d/'COMPLETE.json')['review']==plan['call']['review'],'Call evidence')


def start(path,key):
    plan=read(path/'PLAN.json')
    require(digest(plan)==key==path.name and path.parent==HOME,'Changed schedule')
    with fin.q.K.admission_lock(fin.q.R.OLD_SLOTS):
        require(not (path/'WAITING.json').exists(),'Duplicate operator')
        freeze(path/'WAITING.json',dict(native=native_identity(),at=now(),key=key))
    try:
        validate(plan)
        wait(plan,path)
        validate(plan)
        require(audit()==plan,'Pre-admission validation')
        first=fin.review(AUDIO,AUDIO.UNITS)
        freeze(path/'INTAKE.json',dict(at=now(),digest=digest(first),items=first))
        block=fin.start(AUDIO,AUDIO.UNITS,digest(first))
        check={k:parent(k) for k in UNLOCKS}
        freeze(path/'INTAKE_DONE.json',dict(at=now(),block=block.name,check=check))
        validate(plan)
        require(digest(BANK.plan())==plan['prefixes'],'Prior calibration changed')
        require(not any((w.RAW/u).exists() for u in BANK.UNITS),'Existing continuation')
        # Review once and pin every world before submitting its authenticated block.
        second=obs.review(BANK,BANK.UNITS)
        validate(plan)
        freeze(path/'BANKS.json',dict(at=now(),digest=digest(second),items=second))
        work=obs.start(BANK,BANK.UNITS,digest(second))
        freeze(path/'DONE.json',dict(at=now(),block=work.name,receipt=filehash(work/'BLOCK_DONE.json')))
    except BaseException as exc:
        freeze(path/'HOLD.json',dict(at=now(),cause=type(exc).__name__,description=str(exc)[:180]))
        raise
    finally:
        freeze(w.STATE/'overhead'/(str(time.time_ns())+'.json'),
               dict(at=now(),kind='Week 17 once-only intake and continuation control',cpu_seconds=time.process_time()))


if __name__=='__main__':
    fin.q.apply_profile()
    os.environ.update(OMP_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1',MKL_NUM_THREADS='1',NUMEXPR_NUM_THREADS='1',CUDA_VISIBLE_DEVICES='')
    require(len(sys.argv)==2 and len(sys.argv[1])==64 and all(c in '0123456789abcdef' for c in sys.argv[1]),'Schedule key')
    start(HOME/sys.argv[1],sys.argv[1])
