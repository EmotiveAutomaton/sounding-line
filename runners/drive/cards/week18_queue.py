"""One non-preemptive W18 workstation queue using the shared admission lock.
DESIGN CHECK (2026-12-26)
Lessons read: LESSONS §§2, 3 and 5 and CONTROLS §6.
Gates, null/alternative/direction: under the null leakage or reuse can give a false gain.
Under the alternative a broken join or collapsed fit can erase the planted gain.
Test each control in its own direction, exhaust the bank and preserve failures.
Verdict bands per arm, exhaustive: missing support holds that arm, a failed control
voids its dependent comparison, otherwise require independent verification before release.
"""
import os
import sys
import json
import time
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor

for key in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','BLIS_NUM_THREADS',
            'NUMEXPR_NUM_THREADS','ARROW_NUM_THREADS'):
    os.environ[key]='1'
os.environ.update(CUDA_VISIBLE_DEVICES='',HF_HUB_OFFLINE='1',TRANSFORMERS_OFFLINE='1')

from tools import week15_follow as q
from runners.drive.cards import week18_bind as b
from runners.stage14.common import REPO, read, freeze, filehash, atomic, now
from runners.stage9.process_identity import native_identity, is_same_live_process

STORE=REPO/'results/phase_2_4_stage_15/WEEK18/private/workstation'
PREV=REPO/'.agent-state/drive-20261223/week17'
MOD='runners.drive.cards.week18_queue'
PEAK=3


def require(ok,why):
    if not ok:
        raise RuntimeError(why)


def pins():
    files=[Path(x.__file__) for x in (b,q,q.K,q.R,q.old)]
    files+=[Path(__file__),REPO/b.REG['sheet'],REPO/'runners/stage9/process_identity.py',
            REPO/'runners/stage14/common.py',b.D/'REGISTRATION.json',b.D/'FORMS.json',
            b.D/'GPT_PREFLIGHT_REVIEW.md']+[b.D/(u+'.md') for u in b.ORDER]
    return {str(x.relative_to(REPO)):filehash(x) for x in files}


def prior():
    # A slot remains earmarked for each eligible older job even between workers.
    waiting=0
    for block in (PREV/'blocks').iterdir():
        if not block.is_dir() or (block/'BLOCK_DONE.json').exists():
            continue
        if not (block/'STATUS.json').is_file():
            return 5
        s=read(block/'STATUS.json')
        waiting+=sum(v in ('ready','queued','admitted','reserved','starting','retry')
                     for v in s['states'].values())
    return waiting


def capacity(used,shared,width,limit,pending):
    return max(0,min(min(5,width)-used,limit-shared)-pending)


def fixture():
    require(capacity(5,5,5,8,0)==0,'Limit')
    require(capacity(4,4,5,8,1)==0,'Priority')
    require(capacity(3,7,5,8,0)==1,'Peer')
    require(capacity(0,0,1,8,0)==1,'Gear')
    require(capacity(2,4,5,8,2)==1,'Reserve')
    require(capacity(0,0,5,8,0)==5,'Width')
    return b.fixture()


def check_stop():
    require(not q.stopped() and not (PREV/'STOP').exists() and not (STORE/'STOP').exists(),
            'Live stop switch')


def claim(d,u,review):
    with q.K.admission_lock(q.R.OLD_SLOTS):
        check_stop()
        paths=q.R.lease_paths()
        if capacity(q.local_count(paths),len(paths),q.width(),q.old.shared_slot_limit(),prior())==0:
            return
        s=q.old.resource_snapshot()
        if (s['disk_free_GiB']<20 or
                min(s['ram_available_GiB'],s['commit_headroom_GiB'])<14+PEAK+q.R.memory_reserve(paths)):
            return
        require(not d.exists(),'Existing attempt')
        record=dict(native=native_identity(),family='W18',card='W18-'+u+'-bind',at=now(),
                    attempt_root=str(d),projected_peak_ram_GiB=PEAK,runtime='week18')
        for i in (4,5,6,7,0,1,2,3):
            p=(q.R.NEW_SLOTS if i>=4 else q.R.OLD_SLOTS)/f'slot-{i}.json'
            try:
                with p.open('x',encoding='utf8') as f:
                    json.dump(record,f)
            except FileExistsError:
                continue
            try:
                snap=q.R.post_claim()
                count=q.R.lease_paths()
                require(q.local_count(count)<=min(5,q.width()) and
                        len(count)<=q.old.shared_slot_limit(),'Shared width')
                d.mkdir()
                freeze(d/'START.json',dict(**record,review=review,slot=p.name,threads=1,resources=snap))
                return p,record
            except BaseException:
                q.old.release_slot(p,record)
                raise


def child(u):
    d=STORE/u
    t=read(d/'START.json')
    require(is_same_live_process(t['native']) and filehash(STORE/'REVIEW.json')==t['review'],'Owner')
    require(any(p.name==t['slot'] and read(p).get('attempt_root')==str(d) and
                read(p)['native']==t['native'] for p in q.R.lease_paths()),'Lease')
    review=read(STORE/'REVIEW.json')
    require(review['pins']==pins() and review['fixture']==fixture(),'Runner drift')
    q.apply_profile()
    freeze(d/'PROFILE.json',dict(native=native_identity(),threads=1,gpu=False,at=now()))
    require(b.receipts(u)==review['sources'][u],'Source receipt changed')
    result=b.bind(u,review['sources'][u])
    require(b.receipts(u)==review['sources'][u] and review['pins']==pins(),'Source drift')
    freeze(d/'STRUCTURE.json',result)
    require(read(d/'STRUCTURE.json')==result and not result['release'],'Serialization')


def measure(d,u,lease):
    try:
        with q.K.measured_child(d,'execute',[sys.executable,'-B','-m',MOD,'child',u]) as worker:
            ident=native_identity(worker.pid)
            while worker.poll() is None:
                check_stop()
                s=q.old.resource_snapshot()
                require(s['disk_free_GiB']>=20 and s['ram_available_GiB']>=4 and
                        s['commit_headroom_GiB']>=6,'Hardware floor')
                atomic(d/'PROGRESS.json',dict(at=now(),native=ident,cpu=q.K.job_cpu(worker)))
                time.sleep(1)
            require(worker.poll()==0,'Binder exit')
        freeze(d/'EXIT.json',dict(at=now(),structure=filehash(d/'STRUCTURE.json'),
               usage=filehash(d/'EXECUTE_JOB_USAGE.json'),human=False))
        return 'structural audit'
    except Exception as exc:
        freeze(d/'FAILED.json',dict(at=now(),reason=type(exc).__name__))
        return 'inspection required'
    finally:
        q.old.release_slot(*lease)


def review():
    check_stop()
    require(os.name=='nt' and q.width()==5,'Workstation Gear 2')
    STORE.mkdir(exist_ok=True,parents=True)
    freeze(STORE/'REVIEW.json',dict(at=now(),fixture=fixture(),pins=pins(),deadline=None,
            cap=None,stop_ladder=None,threads=1,gpu=False,units=b.ORDER,
            sources={u:b.receipts(u) for u in b.ORDER},intake=b.intake()))
    print(filehash(STORE/'REVIEW.json'))


def serve(expected):
    require(filehash(STORE/'REVIEW.json')==expected and read(STORE/'REVIEW.json')['pins']==pins(),
            'Review mismatch')
    require(fixture()==read(STORE/'REVIEW.json')['fixture'],'Fixture mismatch')
    ident=native_identity()
    freeze(STORE/'LAUNCH.json',dict(native=ident,at=now(),review=expected))
    todo=list(b.ORDER)
    state={k:'queued' for k in todo}
    running={}
    with ThreadPoolExecutor(max_workers=5) as pool:
        while todo or running:
            check_stop()
            pending=prior()
            for k,f in list(running.items()):
                if f.done():
                    state[k]=f.result()
                    del running[k]
            while todo and len(running)<5 and pending<5:
                u=todo[0]
                lease=claim(STORE/u,u,expected)
                if not lease:
                    break
                todo.pop(0)
                state[u]='binding'
                running[u]=pool.submit(measure,STORE/u,u,lease)
            try:
                snapshot=b.intake()
            except (OSError,ValueError,KeyError):
                snapshot={'receipt':'recheck'}
            atomic(STORE/'STATUS.json',dict(at=now(),native=ident,older_waiting=pending,
                   live_width=q.width(),claimed=q.local_count(q.R.lease_paths()),
                   state=state,intake=snapshot))
            if running or todo:
                time.sleep(5 if running or pending<5 else 45)
    freeze(STORE/'BIND_BATCH.json',dict(at=now(),state=state,human=False))


if __name__=='__main__':
    if sys.argv[1:] == ['review']:
        review()
    elif sys.argv[1]=='serve' and len(sys.argv)==3:
        serve(sys.argv[2])
    elif sys.argv[1]=='child' and sys.argv[2] in b.ORDER:
        child(sys.argv[2])
    else:
        raise SystemExit(2)
