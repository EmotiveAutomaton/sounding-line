"""W-only R2 reconciliation and conditional R3 dispatcher. No publication or wake timer.
DESIGN CHECK (2026-12-28)
Lessons read: LESSONS sections 2 to 5 and CONTROLS sections 1 and 6.
Gates, null/alternative/direction: under the null stale terminals can cause duplicate fits.
Under the alternative a missing charge can hide interrupted work. Verify plan, controls, eligibility and locks at handoff.
The failure direction is false support through leakage or loss of real support
through omission. Preserve all holds, failures, costs and original assignments.
Verdict bands per arm, exhaustive: reject missing or altered support and hold
disagreement. A complete match qualifies for review only. No release here.
"""
import argparse
from concurrent.futures import ThreadPoolExecutor, wait, FIRST_COMPLETED
import math
import os
from pathlib import Path
import sys
import time

for key in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS',
            'BLIS_NUM_THREADS','ARROW_NUM_THREADS'):
    os.environ[key]='1'
os.environ.update(CUDA_VISIBLE_DEVICES='',HF_HUB_OFFLINE='1',TRANSFORMERS_OFFLINE='1')

from runners.drive.cards import week17 as w,week17_r3 as r
from runners.drive.cards.week15 import digest,require
from runners.stage14.common import atomic,freeze,now,read,filehash,REPO
from runners.stage9.process_identity import native_identity,is_same_live_process
from tools import week17_block as b

q=b.q
R47='64992464f10f26d37a9deee22578d1222590d4191f12d67b31447441a74f861f'
JOBS=[r.R2,*r.ALL,r.R3]


def configure():
    require(len(JOBS)==len(set(JOBS))==165,'Roster or duplicates')
    for u in JOBS:
        b.UNITS[u]=('r3',*r.config(u))


def safe():
    require(q.width()==5 and not q.stopped() and not (w.STATE/'STOP').exists()
            and not (r.CHAIN/'STOP').exists(),'Gear or stop changed')


def design():
    files=[*r.base_files(),Path(r.__file__),Path(b.__file__),Path(w.__file__),
           w.SHEET,w.PREFLIGHT,b.REG,w.STATE/'T0.json',Path(q.__file__)]
    # Include all W17 numerical and feature code used in any independent replay.
    files.extend(Path(r.__file__).parent.glob('week17*.py'))
    return {f.relative_to(REPO).as_posix():filehash(f) for f in sorted(set(files))}


def manifests():
    plans={}
    for name,(members,key) in r.prior.BLOCKS.items():
        p=w.STATE/'blocks'/name/'PLAN.json'
        rows=read(p)['items']
        require(digest(rows)==key==read(p)['approval'] and tuple(x['unit'] for x in rows)==members,
                'R2 plan changed')
        plans[name]=filehash(p)
    return plans


def check(key):
    f=r.CHAIN/(key+'.json')
    require(len(key)==64 and all(k in 'abcdef0123456789' for k in key) and
            f.is_file() and digest(read(f))==key,'Conditional authorization')
    rec=read(f)
    require(rec['jobs']==JOBS and rec['design']==design() and rec['r2']==manifests() and
            w.poll()['receipt']==rec['r47']==R47,'Changed design or handoff')
    return rec


def prepare():
    safe()
    inventory=r.base.inventory()
    require(inventory['verified'] in (30,31) and w.poll()['receipt']==R47,'Parent review')
    require(r.film.fixture() and r.replay.fixture() and len(r.film.columns())==50,
            'Independent solver or assignment')
    # Validate the source checks now without assigning a human fold.
    terminals={}
    for name in r.FITS.values():
        d=r.replay.parent(name)
        terminals[name]=filehash(d/'COMPLETE.json')
    for u in [*r.FIVE,*r.CAL,r.WRITERS,r.FAMILY,next(iter(r.FILMS))]:
        require(all(p.is_file() for p in r.evidence(u)),'Source evidence unavailable '+u)
    spec=dict(version=1,jobs=JOBS,design=design(),r2=manifests(),r47=R47,
              prerequisites=inventory,source_terminals=terminals,workers=5,threads=1,
              ceiling=None,deadline=None,gpu=False,dispatch='local joint replay and source audit')
    key=digest(spec)
    f=r.CHAIN/(key+'.json')
    if not f.exists():
        freeze(f,spec)
    check(key)
    print(key,flush=True)


def measured(item):
    UNIT=item["unit"]
    d=w.RAW/item['attempt']
    with b.claim(item,d):
        issue=None
        try:
            cmd=[sys.executable,'-B','-m','tools.week17_r3','--child',d.name]
            with q.K.measured_child(d,'execute',cmd) as child:
                ident=native_identity(child.pid)
                freeze(d/'CHILD.json',dict(native=ident,at=now()))
                while child.poll() is None:
                    b.floor()
                    require(not q.stopped() and not (w.STATE/'STOP').exists(),'Operator stop')
                    cpu=q.K.job_cpu(child)
                    if cpu>10*b.UNITS[UNIT][3] and not (d/'FORECAST.json').exists():
                        freeze(d/'FORECAST.json',dict(at=now(),cpu=cpu,forecast=b.UNITS[UNIT][3]))
                    atomic(d/'PROGRESS.json',dict(native=ident,at=now(),cpu_seconds=cpu))
                    time.sleep(1)
                require(child.poll()==0,'Native child exit '+str(child.poll()))
            b.floor()
            checks=read(d/'CHECKS.json')
            require(checks['replayed'] and checks['files'] and checks['files']=={p.name:filehash(p) for p in d.glob('cell-*.json')},
                    'Replay')
            require(sum(p.stat().st_size for p in d.iterdir() if p.is_file())<2**30,'Output size')
            b.validate(item)
            require(read(d/'RESULT.json')['rows']==[dict(checked=True,release=False)],'Audit result')
        except Exception as exc:
            issue=str(exc)
        cpu=read(d/'EXECUTE_JOB_USAGE.json')['cpu_seconds']
        require(math.isfinite(cpu) and cpu>=0,'Missing charge')
        freeze(d/'COST.json',dict(cpu_seconds=cpu,at=now(),usage_sha256=filehash(d/'EXECUTE_JOB_USAGE.json'),
                                  reservation_sha256=filehash(d/'RESERVATION.json')))
        term=dict(unit=UNIT,at=now(),review=item['hash'],cost_sha256=filehash(d/'COST.json'))
        if issue is not None:
            freeze(d/'FAILED.json',dict(term,reason=issue))
            return 'failed'
        freeze(d/'COMPLETE.json',dict(term,verified=True,result_sha256=filehash(d/'RESULT.json'),
                                      checks_sha256=filehash(d/'CHECKS.json')))
        return 'complete'


def admit(names, key):
    safe()
    check(key)
    require(names and len(set(names))==len(names) and set(names)<=set(JOBS),'Roster')
    if r.R2 not in names:
        r.joint_inputs()
    else:
        require(names==[r.R2] and all((w.STATE/'blocks'/n/'BLOCK_DONE.json').exists()
                                    for n in r.prior.BLOCKS),'Premature join')
    items=[b.review(name) for name in names]
    safe()
    folder=w.STATE/'blocks'/str(time.time_ns())
    owner=native_identity()
    with q.K.admission_lock(q.R.OLD_SLOTS):
        safe()
        require(all(not (w.RAW/i['attempt']).exists() for i in items),'Duplicate attempt')
        freeze(folder/'PLAN.json',dict(at=now(),owner=owner,items=items,planned=len(items),
               approval=digest(items),conditional=key,receipt=R47))
        b.watch_paths(folder,items)
        for i in items:
            d=w.RAW/i['attempt']
            d.mkdir(exist_ok=False)
            freeze(d/'RESERVATION.json',dict(unit=i['unit'],campaign='W17',block=folder.name,
                   review=i,at=now(),stage='queue',threads=1,cap=None,deadline=None))
    return folder,items


def runwave(names,key):
    remaining=[]
    for name in names:
        if any(p.is_file() for p in w.RAW.glob(name+'*/COMPLETE.json')
               if p.parent.name==name or p.parent.name.removeprefix(name+'-repair').isdigit()):
            r.finished(name)
        else:
            remaining.append(name)
    if not remaining:
        return
    batches=[remaining] if len(remaining)<=5 else [remaining[:5],remaining[5:16]]+[
        remaining[k:k+15] for k in range(16,len(remaining),15)]
    batches=[v for v in batches if v]
    owner=native_identity()
    failed=[]
    jobs={}
    states={}
    folders=[]
    def update():
        for folder in folders:
            atomic(folder/'STATUS.json',dict(at=now(),native=owner,states=states[folder]))
    # Compute the next signed reservation concurrently with the previous workers.
    # A single pool restricts running children. Claims share the W18 admission lock.
    with ThreadPoolExecutor(max_workers=5) as pool, ThreadPoolExecutor(max_workers=1) as review:
        building=review.submit(admit,batches.pop(0),key)
        while jobs or building:
            ready,_=wait([*jobs,*([building] if building else [])],timeout=3,return_when=FIRST_COMPLETED)
            for task in ready:
                if task is building:
                    folder,items=task.result()
                    folders.append(folder)
                    states[folder]=dict.fromkeys([i['unit'] for i in items],'ready')
                    update()
                    print('Admitted',folder.name,len(items),flush=True)
                    for i in items:
                        jobs[pool.submit(measured,i)]=folder,i
                    building=review.submit(admit,batches.pop(0),key) if batches else None
                else:
                    folder,item=jobs.pop(task)
                    name=item['unit']
                    try:
                        states[folder][name]=task.result()
                    except Exception as exc:
                        freeze(folder/(name+'-hold.json'),dict(at=now(),kind=type(exc).__name__))
                        states[folder][name]='held'
                    if states[folder][name]!='complete':
                        failed.append(name)
            for folder,i in jobs.values():
                if (w.RAW/i['attempt']/'START.json').exists():
                    states[folder][i['unit']]='running'
            update()
            for folder in list(folders):
                if not (set(states[folder].values())&{'ready','running'}):
                    freeze(folder/'BLOCK_DONE.json',dict(at=now(),block=folder.name,states=states[folder],
                                                         plan=filehash(folder/'PLAN.json')))
                    folders.remove(folder)
    require(not failed,'Recover individual receipts')


def stage(completed,verified):
    if completed<3:
        return 'await R2 workers'
    return 'R3' if verified else 'joint audit'


def verify_handoff():
    # The independent R2 joint replay is mandatory. Publication is a separate process.
    r.joint_inputs()
    root=r.finished(r.R2)
    require(read(root/'cell-proof.json')['data']==r.r2proof(),'Joint R2 replay changed')
    n=r.base.inventory()['verified']
    require(n in (30,31) and r.base.check_source(r.R2)[0]==root.name,'R3 source inventory')


def serve(key):
    safe()
    spec=check(key)
    home=r.CHAIN/key
    home.mkdir(exist_ok=True)
    me=native_identity()
    status=home/'STATUS.json'
    with q.K.admission_lock(q.R.OLD_SLOTS):
        for p in r.CHAIN.glob('*/STATUS.json'):
            require(not is_same_live_process(read(p)['native']),'Existing handoff')
        atomic(status,dict(at=now(),native=me,phase='verification'))
    try:
        while True:
            safe()
            folders=[w.STATE/'blocks'/n for n in r.prior.BLOCKS]
            count=0
            for d in folders:
                if (d/'BLOCK_DONE.json').exists():
                    require(set(read(d/'BLOCK_DONE.json')['states'].values())=={'complete'},
                            'R2 needs recovery')
                    count+=1
                else:
                    s=read(d/'STATUS.json')
                    require(is_same_live_process(s['native']) and
                            set(s['states'].values())<={'complete','ready','running'},'R2 worker lost')
            if count==3:
                break
            atomic(status,dict(at=now(),native=me,phase=stage(count,False),blocks=count))
            time.sleep(20)
        check(key)
        atomic(status,dict(at=now(),native=me,phase=stage(3,False)))
        runwave([r.R2],key)
        verify_handoff()
        require(spec['source_terminals']=={v:filehash(r.replay.parent(v)/'COMPLETE.json')
                for v in r.FITS.values()},'Parent terminals changed')
        check(key)
        atomic(status,dict(at=now(),native=me,phase=stage(3,True)))
        runwave(r.WORK,key)
        runwave([r.SITE_JOIN],key)
        runwave([r.R3],key)
        atomic(status,dict(at=now(),native=me,phase='await R3 filing'))
    except BaseException as err:
        if not (home/'FAILED.json').exists():
            freeze(home/'FAILED.json',dict(at=now(),native=me,kind=type(err).__name__,plan=key))
        raise


def main():
    parser=argparse.ArgumentParser()
    mode=parser.add_mutually_exclusive_group(required=True)
    mode.add_argument('--prepare',action='store_true')
    mode.add_argument('--serve')
    mode.add_argument('--child')
    args=parser.parse_args()
    q.apply_profile()
    configure()
    if args.child:
        name,=[u for u in JOBS if args.child in (u,u+'-repair1',u+'-repair2')]
        b.child(name,w.RAW/args.child)
        return
    try:
        prepare() if args.prepare else serve(args.serve)
    finally:
        freeze(w.STATE/'overhead'/(str(time.time_ns())+'.json'),
               dict(at=now(),kind='R2 joint and R3 controller',cpu_seconds=time.process_time()))


if __name__=='__main__':
    main()
