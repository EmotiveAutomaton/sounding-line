"""File a failed WASH-1 gate only after all 16 calibration receipts. No human operator is eligible.
DESIGN CHECK (2026-12-23)
Lessons read: LESSONS sections 2 to 5 and CONTROLS sections 1 and 6.
Gates, null/alternative/direction: under both the null and the alternative,
require valid clocks, keys, sources and independent groups. Leakage biases gain in the positive
direction, while broken links can cause a false negative. Refuse both before interpretation.
Verdict bands per arm, exhaustive: refuse an invalid execution, hold an
unqualified or unsafe contrast, otherwise release only the declared scope.

"""
import argparse
import os
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from tools import week17_pairs as pairs
from runners.drive.cards import week17 as w,week17_gate as gate,week17_check_holm as holm
from runners.drive.cards import week17_wash_1 as refusal,week17_check_wash_1 as audit
from runners.drive.cards.week15 import digest,require
from runners.stage14.common import REPO,atomic,freeze,read,filehash,now
from runners.stage9.process_identity import native_identity

KEYS=['WASH-1','CHECK17-WASH-1']
q,b=pairs.q,pairs.block


def proofs():
    a,x=refusal.refusal()
    z,y=audit.verify()
    require(a['status']==z['status']=='held' and x==y and holm.pair('WASH-1',a,z)==2000,'Refusal mismatch')
    return digest([a,z,x])


def snapshot():
    for key,source in zip(KEYS,(refusal,audit)):
        require(b.operator('W17-'+key) is source,'Incorrect control-only code')
    v=pairs.cohort(KEYS)
    require(v['prerequisites']==w.CALS,'Full calibration dependency required')
    return dict(v,hold_only=True,proof=proofs(),holm=filehash(Path(holm.__file__)))


def precheck():
    v=snapshot()
    pending=[key for key in w.CALS if pairs.live(key)]
    fn=digest(v)+'.json'
    p=pairs.PLANROOT/fn
    if not p.exists():
        freeze(p,v)
    require(read(p)==v,'Manifest drift')
    print(fn,pending,flush=True)


def admit(v):
    require(snapshot()==v and v['hold_only'] is True,'Changed review')
    require(not gate.barrier()['WASH-1']['passed'],'Cannot file a refusal for a passing study')
    require(q.width()==5 and not q.stopped() and not (w.STATE/'STOP').exists(),'Gear review')
    fresh=w.poll()
    items=[b.review('W17-'+k) for k in KEYS]
    for item,record in zip(items,v['reviews']):
        reviewed=read(w.STATE/'reviews'/item['review'])
        require(reviewed['fixture']==record['fixture'] and reviewed['unit']=='W17-'+record['unit']
                and all(reviewed['pins'].get(p)==sha for p,sha in record['sources'].items()),'Changed dependencies')
    with q.K.admission_lock(q.R.OLD_SLOTS):
        require(not any((w.RAW/i['attempt']).exists() for i in items),'Duplicate admission')
        d=w.STATE/'blocks'/str(time.time_ns())
        freeze(d/'PLAN.json',dict(at=now(),items=items,planned=q.width(),handoff=fresh,approval=digest(v),
               design=filehash(w.DESIGN/'WASH_CONTROL.md'),parent=b.HEAD,hold_only=True))
        for item in items:
            path=w.RAW/item['attempt']
            path.mkdir(parents=True,exist_ok=False)
            freeze(path/'RESERVATION.json',dict(unit=item['unit'],campaign='W17',block=d.name,review=item,
                   at=now(),stage='queue',threads=1,cap=None,deadline=None,hold_only=True))
        b.watch_paths(d,items)
    native=native_identity()
    states={i['unit']:'ready' for i in items}
    def save():
        atomic(d/'STATUS.json',dict(native=native,at=now(),states=states))
    save()
    with ThreadPoolExecutor(max_workers=2) as pool:
        work={i['unit']:pool.submit(pairs.dispatch,i) for i in items}
        while work:
            for name,future in list(work.items()):
                if future.done():
                    try:
                        states[name]=future.result()
                    except Exception as e:
                        states[name]='held'
                        freeze(d/(name+'-hold.json'),dict(at=now(),reason=str(e)))
                    del work[name]
                elif (w.RAW/name/'START.json').exists():
                    states[name]='running'
            save()
            if work:
                time.sleep(2)
    if set(states.values())=={'complete'}:
        r,s=[read(gate.authenticated(k)[0]/'RESULT.json') for k in KEYS]
        require(r['rows']==s['rows'] and digest([r['primary'],s['primary'],r['rows']])==v['proof'] and
                holm.pair(KEYS[0],r['primary'],s['primary'])==2000,'Reconstructed control changed')
    freeze(d/'BLOCK_DONE.json',dict(at=now(),block=d.name,states=states,plan=filehash(d/'PLAN.json'),hold_only=True))
    require(set(states.values())=={'complete'},'Inspection required')
    return states


def after(name):
    require(Path(name).name==name and name.endswith('.json'),'Invalid review file')
    v=read(pairs.PLANROOT/name)
    code=digest(v)
    require(name==code+'.json' and v['keys']==KEYS and v.get('hold_only') is True,'Wrong review')
    live,done,err=[pairs.PLANROOT/(code+'-'+state+'.json') for state in ('live','exit','hold')]
    native=native_identity()
    with q.K.admission_lock(q.R.OLD_SLOTS):
        require(not any(f.exists() for f in [live,done,err]),'Already submitted')
        sys.path.insert(0,str(REPO/'tools'))
        import codex_watch as watch
        from codex_common import atomic_json
        cfg=read(watch.STATE/'watch.json')
        rel=err.relative_to(REPO).as_posix()
        for field in ('paths','urgent_paths'):
            cfg[field]=sorted(set(cfg.get(field,[]))|{rel})
        atomic_json(watch.STATE/'watch.json',cfg)
        require(rel in read(watch.STATE/'watch.json')['urgent_paths'],'Missed failure trigger')
        freeze(live,dict(at=now(),native=native,pending=w.CALS,keys=KEYS,hold_only=True))
    try:
        require(snapshot()==v,'Approval mismatch')
        while True:
            require(not q.stopped() and not (w.STATE/'STOP').exists(),'Stop signal')
            pending=[k for k in w.CALS if pairs.live(k)]
            atomic(live,dict(at=now(),native=native,pending=pending,keys=KEYS,hold_only=True))
            if not pending:
                break
            time.sleep(20)
        states=admit(v)
        freeze(done,dict(at=now(),native=native,states=states))
    except Exception as exc:
        freeze(err,dict(at=now(),reason=str(exc),native=native))
        raise


if __name__=='__main__':
    try:
        parser=argparse.ArgumentParser()
        group=parser.add_mutually_exclusive_group(required=True)
        group.add_argument('--precheck',action='store_true')
        group.add_argument('--after')
        args=parser.parse_args()
        q.apply_profile()
        os.environ.update(OMP_NUM_THREADS='1',NUMEXPR_NUM_THREADS='1',MKL_NUM_THREADS='1',
                          OPENBLAS_NUM_THREADS='1',CUDA_VISIBLE_DEVICES='')
        if args.precheck:
            precheck()
        else:
            after(args.after)
    finally:
        freeze(w.STATE/'overhead'/(str(time.time_ns())+'.json'),
               dict(at=now(),kind='protected refusal verification',cpu_seconds=time.process_time()))
