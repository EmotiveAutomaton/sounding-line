"""Review and follow a registered conditional pair without touching the live dispatchers.
DESIGN CHECK (2026-12-23)
Lessons read: LESSONS sections 2 to 5 and CONTROLS sections 1 and 6.
Gates, null/alternative/direction: under the null, training leakage can create a false
positive. Under the alternative, a broken join or an omitted cluster can hide a gain
in either direction. Verify support, fold separation, control decisions and replay.
Verdict bands per arm, exhaustive: hold an invalid control, mark inadequate support,
otherwise require independent agreement and the six-place Holm check before a reading.
"""
import argparse
from concurrent.futures import ThreadPoolExecutor
import os
from pathlib import Path
import sys
import time
from runners.stage14.common import REPO,freeze,atomic,filehash,read,now
from runners.stage9.process_identity import native_identity,is_same_live_process
from runners.drive.cards.week15 import digest,require
from runners.drive.cards import week17 as w,week17_gate as gates
from tools import week17_pairs as p

PLANS={'PERSON-1':'PERSON_1.md','SOCIAL-1':'SOCIAL_1.md'}
b,q=p.block,p.q


def check(name):
    require(name in PLANS,'Unexpected lead')
    keys=[name,'CHECK17-'+name]
    manifest=p.cohort(keys)
    require(manifest['prerequisites']==w.CALS and q.width()==5,'Wrong order or gear')
    design=w.DESIGN/PLANS[name]
    for entry in manifest['reviews']:
        for path in (design,Path(__file__),Path(gates.__file__),Path(p.__file__)):
            require(entry['sources'].get(str(path.resolve()))==filehash(path),'Missing pin')
    return dict(manifest,design=filehash(design),conditional=True)


def waiting():
    for j in range(6):
        try:
            return [k for k in w.CALS if p.live(k)]
        except PermissionError as exc:
            path=Path(exc.filename)
            if j==5 or path.name!='STATUS.json' or path.parent.parent!=w.STATE/'blocks':
                raise
            time.sleep(.25*(j+1))


def precheck(name):
    plan=check(name)
    pending=waiting()
    path=p.PLANROOT/(digest(plan)+'.json')
    if not path.exists():
        freeze(path,plan)
    require(read(path)==plan,'Prospective review changed')
    print(path.name,pending,flush=True)


def admit(v):
    lead=v['keys'][0]
    verdict=gates.barrier()[lead]
    require(check(lead)==v,'Prospective source, design or fixture changed')
    require(lead=='PERSON-1' or verdict['passed'],'No supported control-only route')
    handoff=w.poll()
    items=[b.review('W17-'+k) for k in v['keys']]
    for item,snapshot in zip(items,v['reviews']):
        obj=read(w.STATE/'reviews'/item['review'])
        require(item['unit']=='W17-'+snapshot['unit'] and obj['fixture']==snapshot['fixture']
                and all(obj['pins'].get(k)==h for k,h in snapshot['sources'].items()),'Pin drift')
    ident=native_identity()
    with q.K.admission_lock(q.R.OLD_SLOTS):
        require(not q.stopped() and not (w.STATE/'STOP').exists() and q.width()==5,'Recheck gear')
        require(not any((w.RAW/it['attempt']).exists() for it in items),'Already claimed')
        d=w.STATE/'blocks'/str(time.time_ns())
        freeze(d/'PLAN.json',dict(at=now(),items=items,planned=q.width(),handoff=handoff,approval=digest(v),
                                  design=v['design'],parent=b.HEAD,control_only=not verdict['passed']))
        for it in items:
            loc=w.RAW/it['attempt']
            loc.mkdir(parents=True,exist_ok=False)
            freeze(loc/'RESERVATION.json',dict(unit=it['unit'],campaign='W17',block=d.name,
                   review=it,at=now(),stage='queue',threads=1,cap=None,deadline=None))
        b.watch_paths(d,items)
        states={item['unit']:'ready' for item in items}
        atomic(d/'STATUS.json',dict(native=ident,at=now(),states=states))
    with ThreadPoolExecutor(max_workers=len(items)) as pool:
        jobs={pool.submit(p.dispatch,it):it for it in items}
        while jobs:
            for future,item in list(jobs.items()):
                name=item['unit']
                if future.done():
                    try:
                        states[name]=future.result()
                    except Exception as exc:
                        states[name]='held'
                        freeze(d/(name+'-hold.json'),dict(at=now(),reason=str(exc)))
                    del jobs[future]
                elif (w.RAW/item['attempt']/'START.json').exists():
                    states[name]='running'
            atomic(d/'STATUS.json',dict(native=ident,at=now(),states=states))
            if jobs:
                time.sleep(2)
    freeze(d/'BLOCK_DONE.json',dict(block=d.name,states=states,at=now(),plan=filehash(d/'PLAN.json')))
    return states


def follow(filename):
    require(Path(filename).name==filename and filename.endswith('.json'),'Invalid plan name')
    v=read(p.PLANROOT/filename)
    code=digest(v)
    require(filename==code+'.json' and v['keys'][0] in PLANS,'Unrecognized approval')
    live,done,err=[p.PLANROOT/(code+'-'+x+'.json') for x in ('live','exit','hold')]
    ident=native_identity()
    with q.K.admission_lock(q.R.OLD_SLOTS):
        require(not any(x.exists() for x in (live,done,err)),'Previous approval')
        for path in p.PLANROOT.glob('*-live.json'):
            current=read(path)
            if is_same_live_process(current['native']):
                require(not set(current.get('keys',[])).intersection(v['keys']),'Duplicate supervisor')
        sys.path.insert(0,str(REPO/'tools'))
        import codex_watch as wt
        from codex_common import atomic_json
        cfg=read(wt.STATE/'watch.json')
        trigger=err.relative_to(REPO).as_posix()
        for field in ('paths','urgent_paths'):
            cfg[field]=sorted(set(cfg.get(field,[]))|{trigger})
        atomic_json(wt.STATE/'watch.json',cfg)
        require(trigger in read(wt.STATE/'watch.json')['urgent_paths'],'Missing monitor delivery')
        freeze(live,dict(at=now(),native=ident,keys=v['keys'],pending=w.CALS))
    try:
        require(check(v['keys'][0])==v,'Different approval at launch')
        while True:
            require(not q.stopped() and not (w.STATE/'STOP').exists(),'Operator stop')
            pending=waiting()
            atomic(live,dict(at=now(),native=ident,keys=v['keys'],pending=pending,approval=code))
            if not pending:
                break
            time.sleep(20)
        states=admit(v)
        freeze(done,dict(at=now(),native=ident,states=states))
    except Exception as exc:
        freeze(err,dict(at=now(),native=ident,reason=str(exc)))
        raise


if __name__=='__main__':
    args=argparse.ArgumentParser()
    choice=args.add_mutually_exclusive_group(required=True)
    choice.add_argument('--precheck',choices=PLANS)
    choice.add_argument('--after')
    a=args.parse_args()
    q.apply_profile()
    os.environ.update(OMP_NUM_THREADS='1',MKL_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1',
                      NUMEXPR_NUM_THREADS='1',CUDA_VISIBLE_DEVICES='')
    try:
        if a.precheck:
            precheck(a.precheck)
        else:
            follow(a.after)
    finally:
        freeze(w.STATE/'overhead'/(str(time.time_ns())+'.json'),
               dict(at=now(),kind='conditional pair review or supervision',cpu_seconds=time.process_time()))
