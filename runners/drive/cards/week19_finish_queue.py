"""Week 19, MB–MG. Design check dated 28 December 2026.
Lessons 2, 3 and 5 and Controls 6. Leakage inflates null calls and noise hides
plants. Test constructed rivals and recoveries independently. Fail closed on
source drift, a missing condition or disagreement. No partial release.
"""

"""Finite last-reserve handoff. No scheduler or repeated wake."""
import time,sys,psutil,subprocess,traceback
from pathlib import Path
from . import week19_next as prior,week19_run as w,week19_reserve_checks as check
from .week19_run import LOCAL,STAGE,REPO,need,read,freeze,atomic,sha,now
ROOT=LOCAL.parent/'r3-to-r4'
TAGS={'r3-bank':('reply_cal',['cmv']),'r3-primary':('reply_results',['cmv']),
      'r3-check':('reply_verify',['cmv']),'edge-cal':('edge',['a1']),
      **{'open-'+k:('openers',[k]) for k in check.opens.SIZES}}

def plan():
    w.validate()
    need(w.q.width()==5,'Gear changed')
    need(sha(prior.ROOT/'REVIEW.json')=='83fe51bb601a50d723b3c8d1e1f6195965732706e088d046d1262e3948997099'
         and read(prior.ROOT/'REVIEW.json')['plan']==prior.manifest(),'Previous review')
    need(check.fixture(),'Gate examples')
    pins={}
    for k,(module,args)in TAGS.items():
        lib=w.package(module)
        need(lib.fixture() is True,'Known answer')
        pins[k]=w.pins(lib)
    return dict(pins=pins,source=sha(Path(__file__)),checks=sha(Path(check.__file__)),
                parent=sha(prior.ROOT/'REVIEW.json'),roles={k:[lib,a]for k,(lib,a)in TAGS.items()})
def event(action,tag):
    atomic(ROOT/'STATUS.json',dict(at=now(),action=action,tag=tag,cpu=time.process_time()))
def watch():
    p=w.STATE/'watch.json'
    old=sha(p);r=read(p)
    need(r['single_pending_wake'] and r['block_mode'],'Watcher mode')
    for path in [*(LOCAL/tag/end for tag in TAGS for end in ['BLOCK_DONE.json','FAILED.json']),ROOT/'FAILED.json']:
        rel=path.relative_to(REPO).as_posix()
        for key in ('paths','urgent_paths'):
            if rel not in r[key]:r[key].append(rel)
    need(old==sha(p),'Changed watch')
    atomic(p,r)
    need(read(p)==r,'Watcher write')
def parent():
    receipt=read(prior.ROOT/'OWNER.json')
    need(receipt['review']==sha(prior.ROOT/'REVIEW.json'),'Continuation review')
    ident=receipt['native']
    if (prior.ROOT/'DONE.json').exists():return None
    need(not (prior.ROOT/'FAILED.json').exists(),'Earlier failure')
    proc=psutil.Process(ident['pid'])
    if not w.is_same_live_process(ident):
        need((prior.ROOT/'DONE.json').exists(),'Missing prior')
        return None
    need(w.MOD+'next'in proc.cmdline() and 'serve'in proc.cmdline(),'Not the admitted handoff')
    return proc
def launch(k,admission):
    need(admission==plan(),'Review drift')
    d=LOCAL/k
    module,args=TAGS[k]
    if not d.exists():
        event('preparing',k)
        w.prepare(k,module,args)
    _,rec=w.verify(d)
    need(rec['module']==module and rec['args']==args and rec['pins']==admission['pins'][k],'Source drift')
    if (d/'BLOCK_DONE.json').exists():return
    need(not (d/'FAILED.json').exists(),'Keep the initial failure')
    if not (d/'OWNER.json').exists():
        need(not (d/'launcher.log').exists(),'Inspect launcher first')
        event('starting',k)
        w.launch(k)
        for _ in range(120):
            if (d/'OWNER.json').exists():break
            time.sleep(.5)
    need((d/'BLOCK_DONE.json').exists() or w.is_same_live_process(prior.owner(k)),'Check native owner')
def finish(k):
    if not(LOCAL/k/'BLOCK_DONE.json').is_file():
        event('waiting for exit',k)
        try:
            proc=psutil.Process(prior.owner(k)['pid'])
            if w.is_same_live_process(prior.owner(k)):
                need(w.MOD+'run'in proc.cmdline()and k in proc.cmdline(),'Owner identity')
                proc.wait()
        except psutil.NoSuchProcess:pass
    return w.package('reconcile').local(k)['terminal']
def advance(a):
    event('waiting for R1 through R3 binding','r3-frame')
    p=parent()
    if p is not None:p.wait()
    d=prior.ROOT
    need((d/'DONE.json').exists() and not(d/'FAILED.json').exists() and a==plan(),'R1 and R2 verification')
    need(sha(STAGE/'DEEP.json')==read(d/'FIRST.json')['data'] and
         sha(STAGE/'CLOCK_GRIDS.json')==read(d/'SECOND.json')['data'],'Local parent filing')
    terminal,frame=check.cmv.verify_frame()
    need(terminal==read(d/'DONE.json')['frame'],'Binding verification')
    if frame['ready']:
        launch('r3-bank',a)
        finish('r3-bank')
        if check.verified('r3-bank','reply_cal',['cmv'],check.cmv.SPEC)['passed']:
            for k in ('r3-primary','r3-check'):launch(k,a)
            for k in ('r3-primary','r3-check'):finish(k)
    event('reconciling','r3-frame')
    need(a==plan(),'Changed plan')
    h,r=check.publish3()
    freeze(ROOT/'THIRD.json',dict(at=now(),data=h,report=r,cpu=time.process_time()))
    queue=['open-'+k for k in check.opens.SIZES]
    if check.edge.gate():queue.append('edge-cal')
    for k in queue:launch(k,a)
    for k in queue:finish(k)
    verified=check.review4()
    freeze(ROOT/'DONE.json',dict(at=now(),cpu=time.process_time(),gate=verified,release=False))
    event('review Tier 4 admissions','controls')
def serve(digest):
    freeze(ROOT/'OWNER.json',dict(at=now(),native=w.native_identity(),review=digest))
    try:
        need(sha(ROOT/'REVIEW.json')==digest,'Manifest')
        advance(read(ROOT/'REVIEW.json')['plan'])
    except BaseException as e:
        traceback.print_exc()
        freeze(ROOT/'FAILED.json',dict(at=now(),reason=type(e).__name__,review=digest,cpu=time.process_time()))
        raise
def start():
    need(not ROOT.exists(),'Already armed')
    p=parent()
    reviewed=plan()
    for k in check.opens.SIZES:check.opens.source(k)
    ROOT.mkdir(exist_ok=False)
    watch()
    freeze(ROOT/'REVIEW.json',dict(at=now(),plan=reviewed,cpu=time.process_time(),parent=p.pid if p else None))
    with (ROOT/'launcher.log').open('xb')as log:
        process=subprocess.Popen([sys.executable,'-B','-m',w.MOD+'finish_queue','serve',sha(ROOT/'REVIEW.json')],
              cwd=REPO,stdin=subprocess.DEVNULL,stdout=log,stderr=subprocess.STDOUT,
              creationflags=subprocess.CREATE_NO_WINDOW|subprocess.CREATE_NEW_PROCESS_GROUP)
    print(process.pid,sha(ROOT/'REVIEW.json'))
if __name__=='__main__':
    args=sys.argv[1:]
    if args==['start']:start()
    elif args==['review']:print(list(plan()['pins']),time.process_time())
    elif len(args)==2 and args[0]=='serve':serve(args[1])
    else:raise ValueError('Use review or start')
