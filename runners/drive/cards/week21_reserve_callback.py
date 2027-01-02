"""Finite W-only callback from the two W21-R1 queues to registered checks.
DESIGN CHECK (2026-12-30)
Lessons read: LESSONS §§2–5 and CONTROLS §6.
Gates, null/alternative/direction:
Under the null a duplicate or incomplete terminal can mimic a passed dependency.
Under the alternative lost delivery can hide a completed parent.
The failure direction is false support from unstamped or stale runs.
Verdict bands per arm, exhaustive:
All pinned parents, native locks, current gear and review must match.
Otherwise hold. Only one protected launch. No score, wake plan, ACK or push.
"""
from pathlib import Path
import sys,time,subprocess
from . import week21_run as op, week21_reserve_final as verify
from .week21_run import need,read,sha,now,atomic,freeze,LOCAL,native_identity,is_same_live_process

ROOT=LOCAL.parent/'after-depth01'
ACTIVE=LOCAL.parent/'depth03b'
TAG='reserve-reconciliation'
def pins():
    return dict(operation=sha(Path(__file__)),review=op.pins(verify),source=sha(ACTIVE/'PLAN.json'),
        owner=sha(ACTIVE/'OWNER.json'),earlier=sha(LOCAL.parent/'depth02/DONE.json'))
def permit():
    op.validate()
    need(op.q.width()==5 and not op.q.stopped() and not (LOCAL/'STOP').exists(),'Gear changed')
    need(not any((ACTIVE/t).exists() for t in ('HOLD.json','FAILED.json')),'Predecessor held')
    need(not (LOCAL/TAG).exists(),'Existing successor')
    return True
def prepare():
    need(permit() and not ROOT.exists() and verify.preview() and verify.fixture(),'Preparation')
    need(is_same_live_process(read(ACTIVE/'OWNER.json')['native']) or (ACTIVE/'DONE.json').exists(),'Predecessor')
    ROOT.mkdir()
    freeze(ROOT/'PLAN.json',dict(at=now(),pins=pins(),tag=TAG,fixture=True,release=False,human_fold=False))
def serve(digest):
    need(digest==sha(ROOT/'PLAN.json') and not (ROOT/'OWNER.json').exists(),'Duplicate or drift')
    original=read(ROOT/'PLAN.json')
    freeze(ROOT/'OWNER.json',dict(at=now(),native=native_identity(),digest=digest))
    try:
        while True:
            permit()
            need(original['pins']==pins(),'Changed callback')
            if (ACTIVE/'DONE.json').is_file():
                break
            need(is_same_live_process(read(ACTIVE/'OWNER.json')['native']) or
                 (ACTIVE/'DONE.json').is_file(),'Predecessor disappeared')
            state=read(ACTIVE/'HEALTH.json')
            atomic(ROOT/'HEALTH.json',dict(at=now(),complete=state.get('complete',0),waiting='depth03b',release=False))
            time.sleep(30)
        need(verify.preview() and verify.fixture() and permit() and original['pins']==pins(),'Eligibility')
        op.prepare(TAG,'reserve_final',['final'])
        lib,review=op.verify(LOCAL/TAG)
        need(lib is verify and review['pins']==original['pins']['review'] and not review['human_fold']
             and not review['gpu'] and review['threads']==1,'Envelope')
        op.launch(TAG)
        # A launcher alone is not admission. Require the actual supervisor.
        for _ in range(90):
            d=LOCAL/TAG
            need(not (d/'FAILED.json').exists(),'Admission failed')
            if (d/'OWNER.json').exists() and (is_same_live_process(read(d/'OWNER.json')['native']) or
                                              (d/'BLOCK_DONE.json').exists()):
                freeze(ROOT/'DISPATCHED.json',dict(at=now(),review=sha(d/'REVIEW.json'),
                       target=TAG,owner=sha(d/'OWNER.json'),release=False))
                return
            time.sleep(1)
        raise RuntimeError('Missing supervisor')
    except Exception as exc:
        freeze(ROOT/'HOLD.json',dict(at=now(),reason=type(exc).__name__,release=False))
        raise

def launch():
    need(permit() and pins()==read(ROOT/'PLAN.json')['pins'] and not (ROOT/'OWNER.json').exists(),'Scope')
    sys.path.insert(0,str(op.REPO/'tools'))
    import codex_watch as watch
    from codex_common import atomic_json
    p=watch.STATE/'watch.json'
    before=sha(p)
    cfg=read(p)
    need(cfg['block_mode'] and cfg['single_pending_wake'] and cfg['owner_idle_requires_work'],'Delivery')
    urgent={(ROOT/'HOLD.json').relative_to(op.REPO).as_posix(),(LOCAL/TAG/'FAILED.json').relative_to(op.REPO).as_posix()}
    marks=urgent|{(LOCAL/TAG/'BLOCK_DONE.json').relative_to(op.REPO).as_posix()}
    cfg['paths']=sorted(set(cfg['paths'])|marks)
    cfg['urgent_paths']=sorted(set(cfg['urgent_paths'])|urgent)
    need(sha(p)==before,'Changed watcher')
    atomic_json(p,cfg)
    need(marks<=set(read(p)['paths']) and urgent<=set(read(p)['urgent_paths']),'Missing terminals')
    with (ROOT/'monitor.log').open('xb') as log:
        p=subprocess.Popen([sys.executable,'-B','-m',op.MOD+'reserve_callback','serve',sha(ROOT/'PLAN.json')],
             cwd=op.REPO,stdin=subprocess.DEVNULL,stdout=log,stderr=subprocess.STDOUT,
             creationflags=subprocess.CREATE_NO_WINDOW|subprocess.CREATE_NEW_PROCESS_GROUP)
    print('Monitor launcher',p.pid)
if __name__=='__main__':
    need(sys.argv[1]=='serve' and len(sys.argv)==3,'Entry')
    serve(sys.argv[2])
