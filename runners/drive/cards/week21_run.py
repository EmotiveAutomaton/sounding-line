"""Stage 15 Week 21, amendments NR through NW.
DESIGN CHECK (2026-12-30)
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
from . import week18_bind as paths

MOD='runners.drive.cards.week21_'
HERE=Path(__file__).resolve().parent
DESIGN=REPO/'docs/design/stage-15/week21'
STAGE=REPO/'results/phase_2_4_stage_15/WEEK21'
LOCAL=STAGE/'private/workstation'
STATE=REPO/'.agent-state'
R=read(DESIGN/'REGISTRATION.json')
F=read(DESIGN/'FORMS.json')
def need(ok,msg):
    if not ok: raise ValueError(msg)

def validate():
    need(os.name=='nt' and __debug__ and R['sha256']==sha(REPO/R['sheet']),'Wrong site or sheet')
    need(set(R['roster'])==set(F['forms']) and list(R['cohorts'])==R['holm'],'Roster')
    need(R['m']==len(set(R['holm']))==5 and R['panels']==200 and R['draws']==R['deep']==2000,'Family')
    need(F['floor']==F['minimum_nonempty_joint_atom']==11 and not F['gender_export'],'Floor')
    need(set(R['sources'])==set(F['sources']) and R['gear']==2 and R['gpu'] is False,'Sources')
    for k,v in F['sources'].items():
        need(v['source']==R['sources'][k] and v['host']=='W' and v['joint'] and v['form']=='summary'
             and not v['coarse'] and not v['fine'] and v['summary']==['pooled'],'Forms')
        for t in v['source']:
            need(t.startswith(('open/','private/candor-')) and '..' not in t and not any(
                x in t for x in ['sapa-sd7sve','sapa-gu70ev','openesm-0057','pandora']),'Excluded')
    for u,row in F['forms'].items():
        need(row['sources']==R['roster'][u] and row['form_by_source']==dict.fromkeys(row['sources'],'summary'),'Source mismatch')
    need(not q.stopped() and not (LOCAL/'STOP').exists(),'Stop flag')

def package(impl):
    need(re.fullmatch('[a-z_]+',impl) is not None,'Module name')
    return importlib.import_module(MOD+impl)

def pins(lib):
    files=[DESIGN/f for f in ('REGISTRATION.json','FORMS.json','GPT_PREFLIGHT_REVIEW.md','SOURCE_PINS.json','DESIGN.md')]
    files += [Path(t.__file__).resolve() for t in (lib,q,q.K,q.R,paths,sys.modules[__name__])]
    files += [REPO/R['sheet'],REPO/'runners/stage14/common.py',REPO/'runners/stage9/process_identity.py']
    files += [(HERE/t).resolve() for t in lib.FILES]
    if lib.HUMAN:
        files.append(DESIGN/'BIND_VERIFIED.json')
        need(read(files[-1])['eligible'] and lib.authorize() is True,'Human admission closed')
    return {p.relative_to(REPO).as_posix():sha(p) for p in files}

def names(tag):
    need(re.fullmatch('[a-zA-Z0-9_-]{1,65}',tag),'Name')
    return LOCAL/tag

def verify(d):
    validate()
    rec=read(d/'REVIEW.json')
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

def room(local, families, shared, width):
    # Count only real W20 leases towards the protected two. Reserve shared space too.
    reserved=max(0,2-families.count('W20'))
    return (families.count('W21')<3 and local+reserved<min(width,5)
            and len(families)+reserved<shared)

def claim(d,rec):
    with q.K.admission_lock(q.R.OLD_SLOTS):
        validate()
        slots=q.R.lease_paths()
        snap=q.old.resource_snapshot()
        families=[read(p).get('family','') for p in slots]
        if (not room(q.local_count(slots),families,q.old.shared_slot_limit(),q.width())
            or min(snap['ram_available_GiB'],snap['commit_headroom_GiB'])<14+rec['peak']+q.R.memory_reserve(slots)
            or snap['disk_free_GiB']<20): return
        record=dict(at=now(),native=native_identity(),card='W21-'+d.name,family='W21',
                    attempt_root=str(d/'work'),projected_peak_ram_GiB=rec['peak'],runtime='week21')
        for i in (4,5,6,7,0,1,2,3):
            p=(q.R.NEW_SLOTS if i>=4 else q.R.OLD_SLOTS)/f'slot-{i}.json'
            try:
                with p.open('x',encoding='utf8') as f:json.dump(record,f)
            except FileExistsError: continue
            try:
                state=q.R.post_claim()
                need(q.local_count(q.R.lease_paths())<=min(q.width(),5),'Changed width')
                (d/'work').mkdir()
                freeze(d/'START.json',dict(**record,slot=p.name,resources=state,review=sha(d/'REVIEW.json')))
                return p,record
            except BaseException:
                q.old.release_slot(p,record)
                raise

def child(tag,digest):
    d=names(tag)
    q.apply_profile()
    need(sha(d/'REVIEW.json')==digest,'Review digest')
    lib,rec=verify(d)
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
        with q.K.measured_child(d,'execute',[sys.executable,'-B','-m',MOD+'run','child',tag,digest]) as proc:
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
        need(not result['release'],'Release')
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

def launch(tag):
    d=names(tag)
    verify(d)
    need(not (d/'OWNER.json').exists() and not (d/'FAILED.json').exists(),'Duplicate')
    sys.path.insert(0,str(REPO/'tools'))
    import codex_watch as watcher
    from codex_common import atomic_json
    cfg=read(watcher.STATE/'watch.json')
    need(cfg['block_mode'] and cfg['single_pending_wake'] and cfg['owner_idle_requires_work'],'Wake policy')
    marks={(d/t).relative_to(REPO).as_posix() for t in ('BLOCK_DONE.json','FAILED.json')}
    cfg['paths']=sorted(set(cfg['paths'])|marks)
    cfg['urgent_paths']=sorted(set(cfg.get('urgent_paths',[]))|{t for t in marks if t.endswith('/FAILED.json')})
    atomic_json(watcher.STATE/'watch.json',cfg)
    need(marks<=set(read(watcher.STATE/'watch.json')['paths']),'Missing registration')
    with (d/'launcher.log').open('xb') as log:
        worker=subprocess.Popen([sys.executable,'-B','-m',MOD+'run','serve',tag,sha(d/'REVIEW.json')],
             cwd=REPO,stdin=subprocess.DEVNULL,stdout=log,stderr=subprocess.STDOUT,
             creationflags=subprocess.CREATE_NO_WINDOW|subprocess.CREATE_NEW_PROCESS_GROUP)
    print(tag,worker.pid,flush=True)

if __name__=='__main__':
    what,*args=sys.argv[1:]
    if what=='prepare':prepare(args[0],args[1],args[2:])
    elif what=='serve':serve(*args)
    elif what=='child':child(*args)
    elif what=='launch':launch(*args)
    else:raise ValueError('Command')
