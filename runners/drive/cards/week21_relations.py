"""One-shot, W-only dependency relays. No extra polling wake.
DESIGN CHECK (2026-12-30)
Lessons read: LESSONS §§2–5 and CONTROLS §6.
Gates, null/alternative/direction:
Under the null the two calculations agree. Under the alternative, leakage
or duplication inflates support, missing speakers or a sign change can
erase real signal. Require a corruption witness for both directions.
Verdict bands per arm, exhaustive:
Pass only for exact membership and finite differences strictly below 1e-8.
All other outcomes hold the affected check. No release or admission follows.
"""
import sys,subprocess,time
from pathlib import Path
from . import week21_run as op, week21_bank as bank
from .week21_run import need,read,LOCAL,sha,freeze,atomic,now
PATHS=(('icsi-components','nt-icsi','natural','icsi'),
       ('candor-footer','candor-components','calls','candor'),
       ('candor-components','nt-candor','call_bank','candor'))
HERE=LOCAL.parent/'relay01'
PLAN=HERE/'PLAN.json'

def fingerprint():
    return dict(code=sha(Path(__file__)),edges=[list(x)for x in PATHS],
        pins={name:op.pins(op.package(name))for _,_,name,_ in PATHS},
        parents={t:sha(LOCAL/t/'REVIEW.json')for t in ['icsi-components','candor-footer']})

def decision(done,failed,live,ready):
    if failed or (not done and not live):return 'blocked'
    if not done:return 'waiting'
    if not ready:return 'gear_hold'
    return 'review'

def fixture():
    return (decision(True,True,True,True)=='blocked' and decision(False,False,False,True)=='blocked'
        and decision(False,False,True,True)=='waiting' and decision(True,False,False,False)=='gear_hold'
        and decision(True,False,False,True)=='review')

def serve(digest):
    freeze(HERE/'OWNER.json',dict(at=now(),native=op.native_identity(),review=digest))
    settled={}
    try:
        while len(settled)<len(PATHS):
            op.validate()
            need(digest==sha(PLAN) and read(PLAN)['pins']==fingerprint(),'Relay pin change')
            for name,tag,impl,key in PATHS:
                if tag in settled:continue
                src=LOCAL/name;dst=LOCAL/tag
                if settled.get(name) in ('blocked','gear_hold','insufficient_support'):
                    settled[tag]='blocked';continue
                if not (src/'OWNER.json').exists():
                    if (name in settled or name in read(PLAN)['pins']['parents']):settled[tag]='blocked'
                    continue
                state=decision((src/'BLOCK_DONE.json').exists(),(src/'FAILED.json').exists(),
                    op.is_same_live_process(read(src/'OWNER.json')['native']),op.q.width()==5)
                if state=='waiting':continue
                if state!='review':
                    settled[tag]=state;continue
                op.verify(src);proof=bank.receipt(name)
                if tag=='nt-icsi' and (proof['components']<11 or proof['headers_matched']==0):
                    settled[tag]='insufficient_support';continue
                if not dst.exists():op.prepare(tag,impl,[key])
                lib,rec=op.verify(dst)
                need(rec['args']==[key] and rec['module']==impl and not rec['human_fold'] and
                     not lib.HUMAN and rec['threads']==1 and not rec['gpu'],'Child scope')
                if not (dst/'OWNER.json').exists():
                    op.launch(tag)
                    for _ in range(60):
                        if (dst/'OWNER.json').exists():break
                        time.sleep(1)
                owner=read(dst/'OWNER.json')
                need(owner['review']==sha(dst/'REVIEW.json') and (op.is_same_live_process(owner['native']) or
                     (dst/'BLOCK_DONE.json').exists()),'No child owner')
                settled[tag]='submitted'
            atomic(HERE/'HEALTH.json',dict(at=now(),settled=settled))
            if len(settled)<len(PATHS):time.sleep(60)
        freeze(HERE/'DONE.json',dict(at=now(),review=digest,settled=settled))
    except BaseException as exc:
        freeze(HERE/'FAILED.json',dict(at=now(),reason=type(exc).__name__,review=digest))
        raise

def start():
    op.validate()
    need(fixture() and op.q.width()==5 and not HERE.exists(),'Relay state')
    pins=fingerprint()
    for name in pins['pins']:
        lib=op.package(name)
        need(not lib.HUMAN and lib.fixture() and pins['pins'][name]==op.pins(lib),'Child fixture')
    for t in pins['parents']:
        op.verify(LOCAL/t)
    HERE.mkdir(exist_ok=False)
    freeze(PLAN,dict(at=now(),pins=pins,fixture=True,release=False))
    sys.path.insert(0,str(op.REPO/'tools'))
    import codex_watch as watch
    from codex_common import atomic_json
    cfg=read(watch.STATE/'watch.json')
    need(cfg['single_pending_wake'] and cfg['block_mode'] and cfg['owner_idle_requires_work'],'Wake policy')
    mark=(HERE/'FAILED.json').relative_to(op.REPO).as_posix()
    for field in ('paths','urgent_paths'):cfg[field]=sorted(set(cfg[field])|{mark})
    atomic_json(watch.STATE/'watch.json',cfg)
    with (HERE/'monitor.log').open('xb')as f:
        p=subprocess.Popen([sys.executable,'-B','-m',op.MOD+'relations',sha(PLAN)],cwd=op.REPO,
                       stdin=subprocess.DEVNULL,stdout=f,stderr=subprocess.STDOUT,
                       creationflags=subprocess.CREATE_NO_WINDOW|subprocess.CREATE_NEW_PROCESS_GROUP)
    return p.pid

if __name__=='__main__':serve(sys.argv[1])
