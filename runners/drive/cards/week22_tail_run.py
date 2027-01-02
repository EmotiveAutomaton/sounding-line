"""Stage 15 Week 22 post-qualification dispatcher, OS through OX.
DESIGN CHECK (2027-01-01)
Lessons read: LESSONS §§2, 3, 4 and 5, CONTROLS §6.
Under the null, leakage inflates calls. Under a planted alternative missing
support and reversed keys suppress recovery. Refuse mismatched provenance,
unsafe atoms and unverified clocks. Hold a failed arm, keep its siblings.
A qualified control only admits its own next step, never a release.
"""
import os
for key in ('OMP_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS','OPENBLAS_NUM_THREADS','ARROW_NUM_THREADS','VECLIB_MAXIMUM_THREADS'):
    os.environ[key]='1'
os.environ.update(CUDA_VISIBLE_DEVICES='',HF_HUB_OFFLINE='1')
import sys, time, subprocess, importlib, json, re, traceback
from pathlib import Path
from tools import week15_follow as q
from runners.stage14.common import REPO, filehash as sha, read, now, atomic, freeze
from runners.stage9.process_identity import native_identity, is_same_live_process

from . import week22_run as zero
from .week22_run import MOD,HERE,DESIGN,STAGE,LOCAL,STATE,need,names,claim,callback_pending
REG=DESIGN/'REGISTRATION.json'
HASH='df79b2f190021c779fe2ae44504580578562639ae2aacb7a6b2c42f36e851ed8'

from . import week22_recovery_dispatch as previous, week22_tail as tail
from .week22_companion import dependency
OUT=LOCAL.parent/'serial03'
FLOW=[(tail.ATLAS if name=='r2-atlas' else name,key)
      for name,_,key in read(tail.PRIOR/'PLAN.json')['flow']]

def validate():
    previous.validate()
    need(HASH==previous.HASH,'Registration drift')

def package(impl):
    need(impl=='tail' and tail.HUMAN is True,'R2 and registered successors only')
    return tail

def pins(lib):
    files=[Path(__file__)]
    return {**previous.pins(lib),**{p.resolve().relative_to(REPO).as_posix():sha(p) for p in files}}

def verify(d):
    validate()
    rec=read(d/'REVIEW.json')
    need((d.name,rec['args'][0]) in FLOW,'Target mismatch')
    lib=package(rec['module'])
    need(rec['tag']==d.name and rec['pins']==pins(lib) and rec['fixture'] is True and rec['release'] is False,'Changed pins')
    need(rec['parameters']==lib.review(rec['args']),'Dependency changed')
    return lib,rec

def prepare(tag,impl,args):
    validate()
    d=names(tag)
    need(not d.exists(),'Attempt exists')
    lib=package(impl)
    pp=pins(lib)
    metadata=lib.review(args)
    need(lib.fixture() is True and pp==pins(lib),'Known answers')
    rec=dict(at=now(),tag=tag,module=impl,args=args,parameters=metadata,fixture=True,pins=pp,
             threads=1,gpu=False,ceiling=None,stop_ladder=None,deadline=None,host='W',release=False,
             peak=lib.PEAK,human_fold=lib.HUMAN)
    d.mkdir(parents=True,exist_ok=False)
    freeze(d/'REVIEW.json',rec)
    verify(d)
    print(tag,sha(d/'REVIEW.json'),flush=True)


def child(tag,digest):
    d=names(tag)
    q.apply_profile()
    need(sha(d/'REVIEW.json')==digest,'Review digest')
    lib,rec=verify(d)
    need(rec['human_fold'] is lib.HUMAN,'Scientific stage')
    st=read(d/'START.json')
    need(st['review']==digest and is_same_live_process(st['native']) and any(
        p.name==st['slot'] and read(p)['native']==st['native'] and read(p)['attempt_root']==str(d/'work')
        for p in q.R.lease_paths()),'Reservation')
    from threadpoolctl import threadpool_info
    need(all(x['num_threads']==1 for x in threadpool_info()),'Numeric threads')
    supervisor=st['native']
    me=native_identity()
    parent=native_identity(os.getppid())
    if parent!=supervisor:
        import psutil
        need(Path(parent['executable']).samefile(sys.executable) and
             Path(me['executable']).samefile(sys._base_executable) and
             native_identity(psutil.Process(parent['pid']).ppid())==supervisor and
             supervisor['created_ticks']<=parent['created_ticks']<=me['created_ticks'],'Unverified launcher')
    freeze(d/'NATIVE.json',dict(at=now(),native=me,parent=parent,owner=supervisor,review=digest,threads=1,gpu=False))
    result=lib.execute(d,rec)
    verify(d)
    need(isinstance(result,dict) and result.get('release') is False,'Local evidence')
    need(sha(d/'REVIEW.json')==digest,'Review changed')
    freeze(d/'RESULT.json',result)

def serve(tag,digest):
    d=names(tag)
    lease=None
    try:
        freeze(d/'OWNER.json',dict(at=now(),native=native_identity(),review=digest))
    except FileExistsError:return
    try:
        need(sha(d/'REVIEW.json')==digest,'Wrong review')
        lib,rec=verify(d)
        while not lease:
            lease=claim(d,rec)
            if not lease:time.sleep(15)
        with q.K.measured_child(d,'execute',[sys.executable,'-B','-m',MOD+'tail_run','child',tag,digest]) as proc:
            ident=native_identity(proc.pid)
            while proc.poll() is None:
                validate()
                snap=q.old.resource_snapshot()
                need(snap['ram_available_GiB']>=4 and snap['commit_headroom_GiB']>=6 and snap['disk_free_GiB']>=20,'Hardware')
                atomic(d/'STATUS.json',dict(at=now(),worker=ident,cpu=q.K.job_cpu(proc)))
                time.sleep(2)
            need(proc.poll()==0,'Worker exit')
        identity=read(d/'NATIVE.json')
        need(identity['owner']==read(d/'OWNER.json')['native'] and identity['review']==digest==sha(d/'REVIEW.json')
             and (identity['native']==ident or identity['parent']==ident),'Identity')
        verify(d)
        result=read(d/'RESULT.json')
        need(not result['release'] and result['human_fold']==rec['human_fold'],'Release and scope')
        usage=read(d/'EXECUTE_JOB_USAGE.json')
        need(usage['exit_code']==0 and usage['includes_all_descendants_and_exited_processes'] and usage['cpu_seconds']>=0,'Usage')
        need(q.old.resource_snapshot()['disk_free_GiB']>=20,'Disk floor')
        final=dict(at=now(),review=digest,tag=tag,usage=sha(d/'EXECUTE_JOB_USAGE.json'),
                   result=sha(d/'RESULT.json'),human_fold=rec['human_fold'],release=False)
    except BaseException as exc:
        traceback.print_exc()
        freeze(d/'FAILED.json',dict(at=now(),tag=tag,reason=type(exc).__name__,review=digest))
        raise
    finally:
        if lease:q.old.release_slot(*lease)
    freeze(d/'BLOCK_DONE.json',final)


def snapshot():
    validate()
    depth=tail.verify_predecessor()
    need(len(FLOW)==len(dict(FLOW))==11 and FLOW[0]==(tail.ATLAS,'atlas') and FLOW[-1]==('check22','holm'),'Order')
    return dict(flow=[list(pair) for pair in FLOW],pins=pins(tail),prior=sha(tail.PRIOR/'FAILED.json'),
                first=sha(tail.FAILED/'FAILED.json'),prefix=dependency('r1-resume1'),depth=depth,
                host='W',parallel=1,threads=1,gpu=False,registry=HASH,spend=0,release=False)

def qualify():
    need(not OUT.exists() and not any(names(t).exists()for t,_ in FLOW),'Duplicate')
    plan=snapshot()
    need(tail.fixture() is True and plan==snapshot(),'Known answers')
    OUT.mkdir()
    freeze(OUT/'PLAN.json',plan)
    print('Qualified',sha(OUT/'PLAN.json'),flush=True)

def continue_block(digest):
    plan=read(OUT/'PLAN.json')
    need(sha(OUT/'PLAN.json')==digest and plan==snapshot(),'Plan digest')
    need(not any(names(t).exists() for t,_ in FLOW),'Existing worker or attempt')
    need(not any(read(p).get('family')=='W22' for p in q.R.lease_paths()),'Active W22')
    need(not any(is_same_live_process(read(tail.FAILED/'NATIVE.json')[k]) for k in ('native','parent','owner')),
         'Failed process live')
    need(not is_same_live_process(read(tail.PRIOR/'OWNER.json')['native']),'Active predecessor')
    need(q.width()==5 and not callback_pending(),'Gear or protected handoff')
    freeze(OUT/'OWNER.json',dict(at=now(),native=native_identity(),plan=digest))
    receipts={}
    failures=[]
    for tag,key in FLOW:
        if key=='holm' and failures:break
        try:
            need(plan==snapshot() and sha(OUT/'PLAN.json')==digest,'Changed predecessor')
            need(not any(read(p).get('family')=='W22' for p in q.R.lease_paths()),'Overlap')
            prepare(tag,'tail',[key])
            serve(tag,sha(names(tag)/'REVIEW.json'))
            receipts[tag]=dependency(tag)
            freeze(OUT/(tag+'.json'),dict(at=now(),terminal=receipts[tag]))
            print('Verified',tag,flush=True)
        except Exception as exc:
            failures.append(tag)
            freeze(OUT/(tag+'-hold.json'),dict(at=now(),reason=type(exc).__name__))
            print('Held',tag,type(exc).__name__,flush=True)
            if key in ('atlas','grid'):break
    filename='FAILED.json' if failures else 'BLOCK_DONE.json'
    freeze(OUT/filename,dict(at=now(),plan=digest,receipts=receipts,failures=failures,release=False))
    need(not failures and len(receipts)==11,'Incomplete serial replay')

if __name__=='__main__':
    what,*args=sys.argv[1:]
    if what=='child':child(*args)
    elif what=='qualify':qualify()
    elif what=='continue':continue_block(*args)
    else:raise ValueError('Command')
