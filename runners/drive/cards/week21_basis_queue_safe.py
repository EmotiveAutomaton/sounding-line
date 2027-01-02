"""Finite W21-R1 dispatcher for two corrected synthetic banks on W.
DESIGN CHECK (2026-12-30)
Lessons read: LESSONS §§2–5 and CONTROLS §6.
Gates, null/alternative/direction:
Under the null, repeated synthetic panels inflate support. Under the
alternative dropped panels erase real signal. The failure direction is
false support from treating a duplicate pack as additional recovery.
Verdict bands per arm, exhaustive:
Every index exactly once or hold. Yield to primary work. No retry,
human scoring, remote launch, acknowledgement or publishing here.
"""
from . import week21_run as op,week21_basis_depth as job
from .week21_run import need, LOCAL, DESIGN, sha, read, freeze, now, atomic, native_identity
from pathlib import Path
import os,sys,subprocess,time

D=LOCAL.parent/'depth03b'
PREVIOUS=LOCAL.parent/'depth02'
def slots(active,other,waiting):
    return 0 if waiting else max(0,3-active-other)
def fixture():
    return (job.fixture() and slots(1,1,False)==1 and slots(2,1,False)==0
            and slots(0,0,True)==0 and slots(0,3,False)==0 and slots(0,0,False)==3)
def pins():
    return dict(code=sha(Path(__file__)),files=op.pins(job),decision=sha(DESIGN/'R1_CORRECTED.json'),
                original=sha(PREVIOUS/'PLAN.json'),
                prefix={t:sha(LOCAL/t/'BLOCK_DONE.json') for t,_ in job.SOURCES.values()},
                roster=[job.ticket(i)for i in job.STARTS])
def prepare():
    op.validate()
    need(not D.exists() and fixture(),'Repeated plan or failed fixture')
    for i in job.STARTS:
        name=job.ticket(i)
        if not (LOCAL/name).exists():op.prepare(name,'basis_depth',[str(i)])
        lib,r=op.verify(LOCAL/name)
        need(lib is job and r['args']==[str(i)] and not r['human_fold'],'Review')
    D.mkdir()
    freeze(D/'PLAN.json',dict(at=now(),pins=pins(),reviews={job.ticket(i):sha(LOCAL/job.ticket(i)/'REVIEW.json') for i in job.STARTS},
                             fixture=True,release=False))
def hold(reason):
    freeze(D/'HOLD.json',dict(at=now(),reason=reason,release=False))
def worker(d):
    return (d/'OWNER.json').exists() and not any((d/t).exists()for t in ('BLOCK_DONE.json','FAILED.json'))
def pending_primary():
    return ((D/'YIELD').exists() or
            any((d/'REVIEW.json').exists() and not d.name.startswith('depth-')
                and not any((d/t).exists() for t in ('FAILED.json','BLOCK_DONE.json','NATIVE.json'))
                for d in LOCAL.iterdir() if d.is_dir()))
def loop(plan):
    completed=set()
    launched={}
    while True:
        if op.q.width()!=5 or op.q.stopped() or (LOCAL/'STOP').exists():return hold('Gear or stop')
        if (D/'YIELD').exists():return hold('Explicit yield')
        op.validate()
        need(plan['pins']==pins(),'Code or source drift')
        if not (PREVIOUS/'DONE.json').exists():
            if any((PREVIOUS/t).exists() for t in ('FAILED.json','HOLD.json')):return hold('Original dispatch needs review')
            prior=read(PREVIOUS/'HEALTH.json')
            need(op.is_same_live_process(read(PREVIOUS/'OWNER.json')['native']) or (PREVIOUS/'DONE.json').exists(),'Original supervisor missing')
            if prior['remaining'] or any(not (LOCAL/k/'OWNER.json').exists() for k in prior['running_or_starting']):
                atomic(D/'HEALTH.json',dict(at=now(),predecessor=prior['complete'],release=False))
                time.sleep(12)
                continue
        waiting=[];live=[]
        for i in job.STARTS:
            if i in completed:continue
            name=job.ticket(i);d=LOCAL/name
            need(sha(d/'REVIEW.json')==plan['reviews'][name],'Changed review')
            if (d/'FAILED.json').exists():return hold('Technical failure '+name)
            if (d/'BLOCK_DONE.json').exists():
                lib,_=op.verify(d)
                need(lib is job and len(list(job.verify_pack(i)))==6,'Failed readback')
                completed.add(i)
            elif worker(d):
                identity=read(d/'OWNER.json')['native']
                need(op.is_same_live_process(identity) or (d/'BLOCK_DONE.json').exists(),'Missing worker '+name)
                live.append(name)
            elif name in launched:
                need(time.monotonic()-launched[name]<90,'No native registration '+name)
                live.append(name)
            else:waiting.append(name)
        if len(completed)==len(job.STARTS):
            freeze(D/'DONE.json',dict(at=now(),coverage=len(completed),pooled=job.pooled(),release=False,human_fold=False))
            return
        other=sum(worker(d) for d in LOCAL.iterdir() if d.is_dir() and not d.name.startswith('depth-stable-'))
        for name in waiting[:slots(len(live),other,pending_primary())]:
            if pending_primary() or op.q.width()!=5:break
            op.launch(name)
            launched[name]=time.monotonic()
            live.append(name)
        atomic(D/'HEALTH.json',dict(at=now(),running_or_starting=live,other=other,complete=len(completed),
                    remaining=len(job.STARTS)-len(completed)-len(live),release=False))
        time.sleep(12)
def serve(digest):
    need(sha(D/'PLAN.json')==digest and not any((D/x).exists()for x in ('DONE.json','HOLD.json','FAILED.json')),'Wrong plan')
    freeze(D/'OWNER.json',dict(at=now(),native=native_identity(),digest=digest))
    try:
        loop(read(D/'PLAN.json'))
    except BaseException as e:
        freeze(D/'FAILED.json',dict(at=now(),reason=type(e).__name__,release=False))
        raise
def launch():
    plan=read(D/'PLAN.json')
    need(plan['pins']==pins() and plan['fixture'] and not (D/'OWNER.json').exists(),'Plan or ownership')
    sys.path.insert(0,str(op.REPO/'tools'))
    import codex_watch as watch
    from codex_common import atomic_json
    p=watch.STATE/'watch.json'
    cfg=read(p)
    need(cfg['block_mode'] and cfg['single_pending_wake'] and cfg['owner_idle_requires_work'],'Watch mode')
    good=(D/'DONE.json').relative_to(op.REPO).as_posix()
    urgent={(D/s).relative_to(op.REPO).as_posix()for s in ['HOLD.json','FAILED.json']}
    cfg['paths']=sorted(set(cfg['paths'])|urgent|{good})
    cfg['urgent_paths']=sorted(set(cfg.get('urgent_paths',[]))|urgent)
    atomic_json(p,cfg)
    need(urgent|{good}<=set(read(p)['paths']),'Missing terminal paths')
    with (D/'monitor.log').open('xb') as log:
        proc=subprocess.Popen([sys.executable,'-B','-m',op.MOD+'basis_queue_safe','serve',sha(D/'PLAN.json')],
            cwd=op.REPO,stdin=subprocess.DEVNULL,stdout=log,stderr=subprocess.STDOUT,
            creationflags=subprocess.CREATE_NO_WINDOW|subprocess.CREATE_NEW_PROCESS_GROUP)
    print('supervisor',proc.pid)
if __name__=='__main__':
    need(sys.argv[1]=='serve','Mode')
    serve(sys.argv[2])
