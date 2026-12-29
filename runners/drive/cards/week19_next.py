"""Week 19, MB–MG. Design check dated 28 December 2026.
Lessons 2, 3 and 5 and Controls 6. Leakage inflates null calls and noise hides
plants. Test constructed rivals and recoveries independently. Fail closed on
source drift, a missing condition or disagreement. No partial release.
"""

"""Finite local continuation from the last R1 owner through R2 and R3 binding.

Wait only on identified native owners. No timer, Git operation, owner prompt,
remote process, ACK or change to the registered test family.
"""
from . import week19_run as w
from . import week19_deep_report as deep,week19_grid_release as grid
from . import week19_grid_fixture as qa,week19_reconcile as rc
from .week19_run import LOCAL,STAGE,need,read,sha,atomic,freeze,now
import os,sys,subprocess,time,traceback
from pathlib import Path
import psutil
ROOT=LOCAL.parent/'r1-to-r3'
TAGS={'grid-cal':('grid',['a1']),'grid-primary':('grid_primary',['grid-cal']),
      'grid-check':('grid_check',['grid-cal']),'r3-frame':('reply_frame',['cmv'])}
FIRST={k:'deep-'+k for k in deep.PARENTS}

def manifest():
    w.validate()
    need(w.q.width()==5,'Gear changed')
    original={name:sha(STAGE/(name+'.json'))for name in grid.ORIGINAL}
    need(original==grid.ORIGINAL,'Initial receipts')
    stamps={}
    for k,(lib,args) in TAGS.items():
        module=w.package(lib)
        need(module.fixture() is True,'Known answer')
        stamps[k]=w.pins(module)
    return dict(prior=original,pins=stamps,chain=sha(Path(__file__)),fixture=sha(Path(qa.__file__)),
                first={k:sha(LOCAL/tag/'REVIEW.json')for k,tag in FIRST.items()},
                spark=sha(LOCAL.parent/'spark/deep01/BLOCK_DONE.json'),
                roles={k:[lib,a]for k,(lib,a)in TAGS.items()})

def watch():
    file=w.STATE/'watch.json'
    before=sha(file);cfg=read(file)
    need(cfg['single_pending_wake'] and cfg['block_mode'],'Watcher mode')
    for path in [*(LOCAL/k/f for k in TAGS for f in ('BLOCK_DONE.json','FAILED.json')),ROOT/'FAILED.json']:
        value=path.relative_to(w.REPO).as_posix()
        for k in ['paths','urgent_paths']:
            if value not in cfg[k]:cfg[k].append(value)
    need(before==sha(file),'Concurrent watcher update')
    atomic(file,cfg)
    need(cfg==read(file),'Watcher write')

def event(action,tag):
    atomic(ROOT/'STATUS.json',dict(at=now(),action=action,tag=tag,cpu=time.process_time()))
def owner(tag):
    d=LOCAL/tag
    st=read(d/'OWNER.json')
    need(sha(d/'REVIEW.json')==st['review'] and not (d/'FAILED.json').exists(),'Owner review')
    return st['native']
def wait_for(tag):
    d=LOCAL/tag
    if not (d/'BLOCK_DONE.json').is_file():
        event('waiting for exit',tag)
        ident=owner(tag)
        try:
            proc=psutil.Process(ident['pid'])
            if w.is_same_live_process(ident):
                need(w.MOD+'run' in proc.cmdline() and tag in proc.cmdline(),'Wrong process')
                proc.wait()
        except psutil.NoSuchProcess:
            pass
    need((d/'BLOCK_DONE.json').is_file() and not (d/'FAILED.json').exists(),'Inspect incomplete '+tag)
    return rc.local(tag)['terminal']

def dispatch(tag,plan):
    need(plan==manifest(),'Changed plan')
    impl,args=TAGS[tag]
    d=LOCAL/tag
    if not d.exists():
        event('preparing',tag)
        w.prepare(tag,impl,args)
    lib,rec=w.verify(d)
    need(rec['module']==impl and rec['args']==args and rec['pins']==plan['pins'][tag],'Different attempt')
    if (d/'BLOCK_DONE.json').exists():return
    need(not (d/'FAILED.json').exists(),'Retain original failure')
    if not (d/'OWNER.json').exists():
        need(not (d/'launcher.log').exists(),'Verify existing launcher')
        event('launching',tag)
        w.launch(tag)
        for _ in range(120):
            if (d/'OWNER.json').exists():break
            time.sleep(.5)
        need((d/'OWNER.json').exists(),'No native supervisor')
    need((d/'BLOCK_DONE.json').exists() or w.is_same_live_process(owner(tag)),'Missing native supervisor')

def advance(plan):
    need(plan==manifest() and qa.fixture(),'Frozen intention')
    for tag in FIRST.values():
        if not (LOCAL/tag/'BLOCK_DONE.json').exists():wait_for(tag)
    event('checking','R1')
    need(plan==manifest(),'First bank changed')
    need(all((LOCAL/tag/'BLOCK_DONE.json').exists() for tag in FIRST.values()),'Missing terminal')
    a,b=deep.publish(FIRST)
    freeze(ROOT/'FIRST.json',dict(at=now(),data=a,report=b,cpu=time.process_time()))
    if grid.parents():
        dispatch('grid-cal',plan)
        wait_for('grid-cal')
        if grid.verified_masks('grid-cal')['grids']:
            for tag in ('grid-primary','grid-check'):dispatch(tag,plan)
            for tag in ('grid-primary','grid-check'):wait_for(tag)
    event('checking','R2')
    need(plan==manifest(),'Grid changed')
    a,b=grid.publish()
    freeze(ROOT/'SECOND.json',dict(at=now(),data=a,report=b,cpu=time.process_time()))
    dispatch('r3-frame',plan)
    signal=wait_for('r3-frame')
    meta=read(LOCAL/'r3-frame'/'RESULT.json')
    need(meta['structure']==sha(LOCAL/'r3-frame'/'STRUCTURE.json') and not meta['human_fold'],'Binding')
    return dict(at=now(),frame=signal,eligible=meta['eligible'],cpu=time.process_time(),release=False)

def serve(digest):
    freeze(ROOT/'OWNER.json',dict(at=now(),native=w.native_identity(),review=digest))
    try:
        need(digest==sha(ROOT/'REVIEW.json'),'Chain digest')
        result=advance(read(ROOT/'REVIEW.json')['plan'])
        freeze(ROOT/'DONE.json',result)
        event('finished','r3-frame')
    except BaseException as exc:
        traceback.print_exc()
        freeze(ROOT/'FAILED.json',dict(at=now(),reason=type(exc).__name__,review=digest,cpu=time.process_time()))
        raise

def review():
    plan=manifest()
    need(qa.fixture() is True and plan==manifest(),'Synthetic paired release')
    need(w.package('reply_frame').metadata()['receipt']==w.package('reply_frame').META,'Archive')
    pending=[]
    for tag in FIRST.values():
        d=LOCAL/tag
        if (d/'BLOCK_DONE.json').exists():continue
        ident=owner(tag)
        proc=psutil.Process(ident['pid'])
        need(w.is_same_live_process(ident) and w.MOD+'run' in proc.cmdline() and tag in proc.cmdline(),'Missing initial owner')
        pending.append(tag)
    return dict(at=now(),pending=pending,plan=plan,cpu=time.process_time())

def start():
    need(not ROOT.exists(),'Continuation already exists')
    receipt=review()
    ROOT.mkdir(exist_ok=False)
    watch()
    freeze(ROOT/'REVIEW.json',receipt)
    with (ROOT/'launcher.log').open('xb') as log:
        job=subprocess.Popen([sys.executable,'-B','-m',w.MOD+'next','serve',sha(ROOT/'REVIEW.json')],
            cwd=w.REPO,stdin=subprocess.DEVNULL,stdout=log,stderr=subprocess.STDOUT,
            creationflags=subprocess.CREATE_NO_WINDOW|subprocess.CREATE_NEW_PROCESS_GROUP)
    print(job.pid,receipt['pending'],sha(ROOT/'REVIEW.json'))

if __name__=='__main__':
    args=sys.argv[1:]
    if args==['start']:start()
    elif args==['review']:
        r=review()
        print(r['pending'],list(r['plan']['pins']),r['cpu'])
    elif len(args)==2 and args[0]=='serve':serve(args[1])
    else:raise ValueError('Use review or start')
