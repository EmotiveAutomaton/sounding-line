"""Stage 15 Week 22, OS–OX. Stage 1. Local candidates only.
DESIGN CHECK (2027-01-01)
Lessons read: LESSONS §§2–5, CONTROLS §6.
Gates, null/alternative/direction:
Under the null leakage inflates apparent detection in either direction.
Under the alternative missing support attenuates true effects towards zero.
Demand low false calls and high recovery separately before using a test.
Verdict bands per arm, exhaustive:
Withhold incomplete coverage, more than 10 calls per null or 18 combined,
or fewer than 185 mid-dose detections. Controls never grant release.
"""

"""Single successor owner on W. Park on a native exit, take no numerical slot until R1 exits."""
import os
for name in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS','NUMEXPR_NUM_THREADS',
             'VECLIB_MAXIMUM_THREADS','ARROW_NUM_THREADS','BLIS_NUM_THREADS'):
    os.environ[name]='1'
os.environ['CUDA_VISIBLE_DEVICES']=''
import sys,subprocess
from pathlib import Path
import psutil
from runners.stage14.common import REPO,read,now,freeze,filehash as sha
from runners.stage9.process_identity import is_same_live_process,native_identity

MOD='runners.drive.cards.week22_'
BASE=REPO/'results/phase_2_4_stage_15/WEEK22/private'
HERE=BASE/'serial02'
PARENT='r1-resume1'
FIRST=BASE/'workstation'/PARENT
TRIGGER='dd5b609a93b3895a661cc66a59beb90032e8cd090f88699b9b8488e1e883793a'
FLOW=(('r2-atlas','recovery_tier','atlas'),('r3-grid','recovery_tier','grid'),
      ('check-bri','check','bri'),('check-sun','check','sun'),
      ('check-c1','confirm_recovery','c1'),('check-urai','confirm_recovery','urai'),
      ('check-ravdess-positive','confirm_recovery','ravdess-positive'),
      ('check-ravdess-rest','confirm_recovery','ravdess-rest'),
      ('check-crema-spoken','confirm_recovery','crema-spoken'),
      ('check-c3b-spoken','confirm_recovery','c3b-spoken'),('check22','confirm_recovery','holm'))

def require(x,why):
    if not x:raise ValueError(why)

def locks():
    require(sha(FIRST/'REVIEW.json')==TRIGGER,'Unexpected R1 review')
    owner=read(FIRST/'OWNER.json')
    require(owner['review']==TRIGGER==read(FIRST/'NATIVE.json')['review'],'Parent mismatch')
    require(not any((FIRST.parent/('r1-lane-'+str(i))/'OWNER.json').exists()for i in (1,2,3)),
            'Additional R1 participant requires a fresh barrier')
    require(read(BASE/'serial01/FAILED.json')['phase']=='parent' and
            not is_same_live_process(read(BASE/'serial01/OWNER.json')['native']),'Old listener')
    return owner['native']

def snapshot(run):
    run.validate()
    pins={Path(__file__).resolve().relative_to(REPO).as_posix():sha(Path(__file__))}
    for module in ('recovery_tier','check','confirm_recovery'):
        pins.update(run.pins(run.package(module)))
    return dict(pins=pins,flow=list(map(list,FLOW)),parent=locks(),registry=run.HASH,
                threads=1,parallel=1,host='W',gpu=False,spend=0,starts_with=PARENT)

def subscribe():
    sys.path.insert(0,str(REPO/'tools'))
    import codex_watch as watcher
    from codex_common import atomic_json
    path=watcher.STATE/'watch.json'
    digest=sha(path)
    cfg=read(path)
    require(cfg['block_mode'] and cfg['single_pending_wake'] and cfg['owner_idle_requires_work'],'Owner')
    def rel(p):return p.relative_to(REPO).as_posix()
    # Only the end of this serial block or a failure requires the operator.
    paths={rel(HERE/'BLOCK_DONE.json'),rel(HERE/'FAILED.json')}
    cfg['paths']=sorted(set(cfg['paths'])|paths)
    cfg['urgent_paths']=sorted(set(cfg.get('urgent_paths',[]))|paths)
    require(sha(path)==digest,'Race')
    atomic_json(path,cfg)
    require(paths<=set(read(path)['paths']) and paths<=set(read(path)['urgent_paths']),'Registration')

def arm():
    from . import week22_recovery_dispatch as run
    require(not HERE.exists(),'Already armed')
    plan=snapshot(run)
    old=read(BASE/'serial01/PLAN.json')
    require([(a,c) for a,_,c in old['flow']]==[(a,c) for a,_,c in FLOW],'Changed sequence')
    require(sha(BASE/'serial01/PLAN.json')==run.evidence.PLAN,'Prior barrier')
    require(is_same_live_process(plan['parent']) and is_same_live_process(read(FIRST/'NATIVE.json')['native']),'Parent')
    require(not any(run.names(t).exists()for t,_,_ in FLOW),'No duplicate jobs')
    require(run.q.width()==5 and sum(read(p).get('family')=='W22' for p in run.q.R.lease_paths())==1,'Width')
    for m in ('recovery_tier','check','confirm_recovery'):
        require(run.package(m).fixture() is True,'Fixture')
    HERE.mkdir(exist_ok=False)
    freeze(HERE/'PLAN.json',plan)
    subscribe()
    with (HERE/'launch.log').open('xb')as fp:
        p=subprocess.Popen([sys.executable,'-B','-m',MOD+'after_repair','wait',sha(HERE/'PLAN.json')],
            cwd=REPO,creationflags=subprocess.CREATE_NO_WINDOW|subprocess.CREATE_NEW_PROCESS_GROUP,
            stdin=subprocess.DEVNULL,stdout=fp,stderr=subprocess.STDOUT)
    print('parked exit listener launcher',p.pid,sha(HERE/'PLAN.json'),flush=True)

def wait(digest):
    target='parent'
    freeze(HERE/'OWNER.json',dict(at=now(),native=native_identity(),plan=digest))
    try:
        require(sha(HERE/'PLAN.json')==digest,'Plan drift')
        plan=read(HERE/'PLAN.json')
        require(plan['parent']==locks() and is_same_live_process(plan['parent']),'Stale identity')
        parent=psutil.Process(plan['parent']['pid'])
        require(is_same_live_process(plan['parent']),'Reused parent')
        freeze(HERE/'WAITING.json',dict(at=now(),plan=digest,waiting_on=plan['parent']))
        code=parent.wait()
        require(code==0 and not is_same_live_process(plan['parent']),'Abnormal exit')
        from . import week22_recovery_dispatch as run,week22_companion as cp
        require(sha(HERE/'PLAN.json')==digest and plan==snapshot(run),'Changed review')
        stamp=cp.dependency(PARENT)
        require(not is_same_live_process(read(FIRST/'NATIVE.json')['native']),'Child still present')
        freeze(HERE/'EXIT.json',dict(at=now(),code=code,parent=stamp))
        receipts={}
        failures=[]
        for target,m,key in FLOW:
            require(plan==snapshot(run) and sha(HERE/'PLAN.json')==digest,'Scope changed')
            require(not any(read(p).get('family')=='W22'for p in run.q.R.lease_paths()),'Existing job')
            if target=='check22' and failures:break
            try:
                run.prepare(target,m,[key])
                d=run.names(target)
                # Same supervisor throughout. One measured numerical child at
                # a time. Reacquire the monitored lease and check callbacks.
                run.serve(target,sha(d/'REVIEW.json'))
                receipts[target]=cp.dependency(target)
                freeze(HERE/(target+'.json'),dict(at=now(),terminal=receipts[target]))
            except Exception as err:
                if m=='recovery_tier':raise
                failures.append(target)
                freeze(HERE/(target+'-hold.json'),dict(at=now(),reason=type(err).__name__))
        require(not failures and len(receipts)==len(FLOW),'Unverified checks '+','.join(failures))
        freeze(HERE/'BLOCK_DONE.json',dict(at=now(),parent=stamp,plan=digest,receipts=receipts,release=False))
    except BaseException as err:
        freeze(HERE/'FAILED.json',dict(at=now(),phase=target,reason=type(err).__name__,release=False))
        raise

if __name__=='__main__':
    if sys.argv[1:]==['arm']:arm()
    elif sys.argv[1]=='wait' and len(sys.argv)==3:wait(sys.argv[2])
    else:raise ValueError('Expected arm or passive wait')
