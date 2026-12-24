"""Additional protected pairs. Keep the original live speech launcher byte-stable. Operate only on reviewed paths, never on a partial calibration wave."""
import argparse
import os
import sys
from pathlib import Path
import time
import math
from concurrent.futures import ThreadPoolExecutor
from runners.stage14.common import REPO,atomic,filehash,freeze,now,read
from runners.stage9.process_identity import native_identity,is_same_live_process
from runners.drive.cards import week17 as w,week17_gate as gate
from runners.drive.cards.week15 import require,digest
from tools import week17_block as block

STATE,RAW=w.STATE,w.RAW
SPECS={key:((key.replace('CHECK17-','check_')).lower().replace('-','_'),4,4000)
       for key in w.PAIRS if not key.endswith('DERIVE-1')}
SPECS[w.HOLM]=('check_holm',2,40)
q=block.q
# This interpreter's child and supervisor add only the named entries.
# Stage 1 and 2 keep their exact pinned loader.
for key,(module,peak,forecast) in SPECS.items():
    block.UNITS['W17-'+key]=(module,w.parents(key),peak,forecast)
PLANROOT=STATE/'stage3'


def current_pins(k):
    u='W17-'+k
    op=block.operator(u)
    sources=[Path(obj.__file__) for obj in (w,block,gate,q,op)]+[Path(__file__),w.SHEET,
             w.PREFLIGHT,w.DESIGN/'DESIGN.md',w.DESIGN/'STAGE3.md',STATE/'T0.json',*op.inputs(u)]
    pins={str(p.resolve()):filehash(p) for p in sources}
    for k0 in w.BINDS:
        d=w.completed(k0)
        r=read(d/'RESERVATION.json')['review']
        p=STATE/'reviews'/r['review']
        require(filehash(p)==r['hash'],'Invalid bind review')
        for name,sha in read(p)['pins'].items():
            if name in pins:
                require(pins[name]==sha,'Bound source changed')
    return dict(unit=k,sources=pins,fixture=op.fixture(u))


def cohort(keys):
    require(keys and len(keys)==len(set(keys)) and set(keys)<=set(SPECS),'Unregistered prospective unit')
    require((set(keys)=={w.HOLM}) or (set(keys)<=set(w.PAIRS) and
            all((k in keys)==('CHECK17-'+k in keys) for k in w.LEADS)), 'Require exact pairs')
    require(all(not (RAW/('W17-'+k)).exists() for k in keys),'Existing attempt needs inspection')
    return dict(keys=keys,reviews=[current_pins(k) for k in keys],gear=2,ceiling=None,
                owner=read(STATE/'T0.json')['owner'],prerequisites=w.parents(keys[0]))


def live(k):
    d=RAW/('W17-'+k)
    if (d/'COMPLETE.json').exists():
        w.completed(k)
        return None
    require(d.exists() and not (d/'FAILED.json').exists(),'Incomplete or failed dependency '+k)
    path=STATE/'blocks'/read(d/'RESERVATION.json')['block']/'STATUS.json'
    status=read(path)
    require(is_same_live_process(status['native']) and status['states'][d.name] in ('running','ready'),
            'Lost prerequisite '+k)
    return k


def plan(keys):
    v=cohort(keys)
    # A live worker or a signed receipt must exist for every prerequisite.
    pending=[r for r in map(live,v['prerequisites']) if r]
    name=digest(v)+'.json'
    path=PLANROOT/name
    if not path.exists():
        freeze(path,v)
    require(read(path)==v,'Changed review')
    print('Pinned',name,'pending',pending,flush=True)


def dispatch(item):
    name=item['unit']
    d=RAW/item['attempt']
    with block.claim(item,d):
        reason=None
        try:
            cmd=[sys.executable,'-B','-m','tools.week17_pairs','--child',name,d.name]
            with q.K.measured_child(d,'execute',cmd) as proc:
                native=native_identity(proc.pid)
                freeze(d/'CHILD.json',dict(native=native,at=now()))
                while proc.poll() is None:
                    block.floor()
                    require(not q.stopped() and not (STATE/'STOP').exists(),'Operator stop')
                    cpu=q.K.job_cpu(proc)
                    budget=block.UNITS[name][3]
                    if cpu>10*budget and not (d/'FORECAST.json').exists():
                        freeze(d/'FORECAST.json',dict(at=now(),cpu=cpu,forecast=budget))
                    atomic(d/'PROGRESS.json',dict(native=native,at=now(),cpu_seconds=cpu))
                    time.sleep(1)
                require(proc.poll()==0,'Measured process exit '+str(proc.poll()))
            block.floor()
            checks=read(d/'CHECKS.json')
            require(checks['replayed'] and checks['files'] and all(Path(p).name==p and filehash(d/p)==sha
                    for p,sha in checks['files'].items()),'Checkpoint validation')
            require(sum(p.stat().st_size for p in d.iterdir() if p.is_file())<2**30,'Output size')
            digest(read(d/'RESULT.json'))
        except Exception as e:
            reason=str(e)
        usage=read(d/'EXECUTE_JOB_USAGE.json')
        cost=usage['cpu_seconds']
        require(math.isfinite(cost) and cost>=0,'CPU charge')
        freeze(d/'COST.json',dict(cpu_seconds=cost,at=now(),usage_sha256=filehash(d/'EXECUTE_JOB_USAGE.json'),
                                   reservation_sha256=filehash(d/'RESERVATION.json')))
        terminal=dict(unit=name,at=now(),review=item['hash'],cost_sha256=filehash(d/'COST.json'))
        if reason is not None:
            freeze(d/'FAILED.json',dict(**terminal,reason=reason))
            return 'failed'
        freeze(d/'COMPLETE.json',dict(**terminal,verified=True,result_sha256=filehash(d/'RESULT.json'),
                                      checks_sha256=filehash(d/'CHECKS.json')))
        return 'complete'


def start(v,approval):
    decisions=gate.barrier()
    require(cohort(v['keys'])==v,'Changed prospective fixture or source')
    require(q.width()==5 and not q.stopped() and not (STATE/'STOP').exists(),'Reinspect live gear')
    for k in v['keys']:
        if k!=w.HOLM:
            require(decisions[k.removeprefix('CHECK17-')]['passed'],'Calibration refusal')
    received=w.poll()
    items=[block.review('W17-'+k) for k in v['keys']]
    for item,review in zip(items,v['reviews']):
        pinned=read(STATE/'reviews'/item['review'])
        require(pinned['fixture']==review['fixture'] and
            all(pinned['pins'].get(path)==sha for path,sha in review['sources'].items()),'Stage three review drift')
    with q.K.admission_lock(q.R.OLD_SLOTS):
        require(not any((RAW/i['attempt']).exists() for i in items),'Duplicate stage three')
        d=STATE/'blocks'/str(time.time_ns())
        freeze(d/'PLAN.json',dict(at=now(),items=items,planned=q.width(),handoff=received,approval=approval,
                                  design=filehash(w.DESIGN/'PLAY.md'),parent=block.HEAD))
        for item in items:
            path=RAW/item['attempt']
            path.mkdir(parents=True,exist_ok=False)
            freeze(path/'RESERVATION.json',dict(unit=item['unit'],campaign='W17',block=d.name,
                   review=item,at=now(),stage='queue',threads=1,cap=None,deadline=None))
        block.watch_paths(d,items)
    ident=native_identity()
    states={item['unit']:'ready' for item in items}
    atomic(d/'STATUS.json',dict(native=ident,at=now(),states=states))
    with ThreadPoolExecutor(max_workers=q.width()) as pool:
        waiting={pool.submit(dispatch,i):i for i in items}
        while waiting:
            for future,item in list(waiting.items()):
                name=item['unit']
                if future.done():
                    try:
                        states[name]=future.result()
                    except Exception as e:
                        states[name]='held'
                        freeze(d/(name+'-hold.json'),dict(at=now(),reason=str(e)))
                    del waiting[future]
                elif (RAW/item['attempt']/'START.json').exists():
                    states[name]='running'
            atomic(d/'STATUS.json',dict(native=ident,at=now(),states=states))
            if waiting:
                time.sleep(2)
    freeze(d/'BLOCK_DONE.json',dict(block=d.name,states=states,at=now(),plan=filehash(d/'PLAN.json')))
    return states

def follow(name):
    require(Path(name).name==name and name.endswith('.json'),'Invalid review name')
    v=read(PLANROOT/name)
    code=digest(v)
    require(name==code+'.json','Unverified stage three record')
    witness=PLANROOT/(code+'-live.json')
    result=PLANROOT/(code+'-exit.json')
    err=PLANROOT/(code+'-hold.json')
    ident=native_identity()
    with q.K.admission_lock(q.R.OLD_SLOTS):
        require(not any(p.exists() for p in (witness,result,err)),'Already admitted')
        freeze(witness,dict(at=now(),native=ident,pending=v['prerequisites']))
        sys.path.insert(0,str(REPO/'tools'))
        import codex_watch as watch
        from codex_common import atomic_json
        cfg=read(watch.STATE/'watch.json')
        hold=err.relative_to(REPO).as_posix()
        cfg['paths']=sorted(set(cfg['paths'])|{hold})
        cfg['urgent_paths']=sorted(set(cfg.get('urgent_paths',()))|{hold})
        atomic_json(watch.STATE/'watch.json',cfg)
    try:
        while True:
            require(not q.stopped() and not (STATE/'STOP').exists(),'Operator hold')
            pending=[s for s in map(live,v['prerequisites']) if s]
            atomic(witness,dict(at=now(),native=ident,pending=pending,keys=v['keys']))
            if not pending:
                break
            time.sleep(20)
        states=start(v,code)
        freeze(result,dict(at=now(),native=ident,states=states))
    except Exception as e:
        freeze(err,dict(at=now(),reason=str(e),native=ident))
        raise


def main():
    parser=argparse.ArgumentParser()
    choice=parser.add_mutually_exclusive_group(required=True)
    choice.add_argument('--precheck',nargs='+')
    choice.add_argument('--after',type=str)
    choice.add_argument('--child',nargs=2)
    cfg=parser.parse_args()
    if cfg.child:
        u,name=cfg.child
        require(u.removeprefix('W17-') in SPECS,'Not a reviewed follow-on')
        return block.child(u,RAW/name)
    q.apply_profile()
    os.environ.update(OMP_NUM_THREADS='1',NUMEXPR_NUM_THREADS='1',MKL_NUM_THREADS='1',
                      OPENBLAS_NUM_THREADS='1',CUDA_VISIBLE_DEVICES='')
    if cfg.precheck:
        return plan(cfg.precheck)
    follow(cfg.after)


if __name__=='__main__':
    try:
        main()
    finally:
        if '--child' not in sys.argv:
            freeze(STATE/'overhead'/(str(time.time_ns())+'.json'),
                   dict(at=now(),kind='stage three fixture or supervisor',cpu_seconds=time.process_time()))
