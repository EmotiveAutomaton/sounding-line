"""R4 registry and CPU entry point while the original measured tally remains pinned."""
import argparse, concurrent.futures, csv, sys, time
from pathlib import Path
from tools.week15_block import (w, STATE, RAW, K, R, units, old, LEAD, DRAIN, read, filehash, freeze, atomic,
    now, native_identity, apply_profile, arm, admit, child, stopped, width, eligible)

def register():
    src=w.DESIGN/'R4.csv'
    w.require(filehash(src)=='f3d130a40830fccfca1ececf7971b4cc3f6210acc974fc1027bbd211363990d9','Inventory changed')
    with src.open(encoding='utf8') as f:
        roster=[r['week14'][4:] for r in csv.DictReader(f) if not r['prior_refit']]
    w.require(len(roster)==len(set(roster))==128,'Inventory')
    for name in roster:
        u='R4-'+name
        module='r4_'+name.split('-')[0].lower()
        world=any(name.startswith('PARAGON-'+kind+'-') for kind in ('rank1','rank2','stress1','stress2','overlap','separated','curved'))
        if world:module='r4_worlds'
        if u not in units:
            w.unit(u,module,'COOL-schola PREEMPT-tempo',peak=6 if world else 5,cap=16000 if world else 7200,forecast=5400 if world else 1200)
    return ['R4-'+n for n in roster]

def main():
    names=register()
    w.require(R is old.resources and K is old.kernel,'Missing native controller')
    p=argparse.ArgumentParser()
    p.add_argument('--child',nargs=2)
    p.add_argument('--arm-reviewed',nargs='+',choices=names)
    args=p.parse_args()
    if args.child:
        u,attempt=args.child
        w.require(u in names,'Not a replay')
        return child(u,RAW/attempt)
    w.require(args.arm_reviewed,'Units required')
    for key in ('COOL-schola','PREEMPT-tempo','CALLOUT-menu-grid','CALLOUT-stack-k2','CALLOUT-stack-k8','COOL-edits-half','COOL-edits-double','PARETO-mediator-sum','PARETO-mediator-proportional'):
        w.result(key)
    folder=arm(args.arm_reviewed)
    serve(folder)

def dispatch(item):
    u=item['unit']
    with admit(item) as d:
        cap=units[u][2]
        error=None
        try:
            cmd=[sys.executable,'-B','-m','tools.week15_replay','--child',u,d.name]
            with K.measured_child(d,'execute',cmd) as proc:
                identity=native_identity(proc.pid)
                freeze(d/'CHILD.json',dict(native=identity,at=now()))
                while proc.poll() is None:
                    cpu=K.job_cpu(proc)
                    if cpu+10>=cap or time.time()>=(LEAD if u in w.MAIN else DRAIN) or stopped():raise RuntimeError('Time or stop')
                    snap=old.resource_snapshot()
                    if snap['ram_available_GiB']<4 or snap['commit_headroom_GiB']<6 or snap['disk_free_GiB']<20:
                        atomic(d/'RESOURCE_FLOOR.json',snap)
                        raise RuntimeError('Shared resource floor')
                    atomic(d/'PROGRESS.json',dict(at=now(),native=identity,cpu_seconds=cpu))
                    time.sleep(1)
                if proc.poll()!=0:raise RuntimeError('Measured child exit '+str(proc.poll()))
            x=read(d/'RESULT.json')
            w.require(x['limit'] and x['sample'] and x['rows'],'Incomplete study')
            w.digest(x)
            retained=sum(f.stat().st_size for f in d.rglob('*') if f.is_file())
            w.require(retained < 2**30 and old.resource_snapshot()['disk_free_GiB']>=20,'Final resource floor')
        except Exception as exc:
            error=str(exc)
        usage_path=d/'EXECUTE_JOB_USAGE.json'
        charge=read(usage_path)['cpu_seconds'] if usage_path.exists() else cap
        with K.admission_lock(R.OLD_SLOTS):
            w.require(0<=charge<=cap,'Manual overrun reconciliation required')
            freeze(d/'COST.json',dict(cpu_seconds=charge,reservation_sha256=filehash(d/'RESERVATION.json'),
                                      at=now(),basis='Windows job including descendants' if usage_path.exists() else 'Full reserve'))
            term=dict(unit=u,at=now(),review=item['hash'],cost_sha256=filehash(d/'COST.json'))
            if error:
                freeze(d/'FAILED.json',dict(**term,reason=error))
                return 'failed'
            freeze(d/'COMPLETE.json',dict(**term,result_sha256=filehash(d/'RESULT.json'),verified=True))
            return 'complete'

def serve(folder):
    apply_profile()
    tasks=read(folder/'PLAN.json')['items']
    status={i['unit']:'ready' for i in tasks}
    me=native_identity()
    def update():
        atomic(folder/'STATUS.json',dict(native=me,at=now(),states=status))
    # A running single-worker block retains its original ceiling through a gear change.
    admitted=width()
    with concurrent.futures.ThreadPoolExecutor(max_workers=admitted) as pool:
        futures={}
        while True:
            for future in list(futures):
                if not future.done():continue
                u=futures.pop(future)
                try:status[u]=future.result()
                except Exception as exc:
                    status[u]='ready' if str(exc) in ('Hold slots','Hold headroom','Hold disk','No free lease') else 'admission held'
                    atomic(folder/(u+'-hold.json'),dict(reason=str(exc),at=now()))
            for item in tasks:
                u=item['unit']
                if status[u]!='ready' or len(futures)>=min(admitted,width()):continue
                condition=eligible(u)
                if condition in ('slots','headroom','disk'):continue
                if condition:
                    status[u]='held '+condition
                    continue
                futures[pool.submit(dispatch,item)]=u
                status[u]='running'
            update()
            if not futures and 'ready' not in status.values():break
            time.sleep(2 if futures else 30)
    freeze(folder/'BLOCK_DONE.json',dict(block=folder.name,at=now(),states=status,plan=filehash(folder/'PLAN.json')))
    print(status,flush=True)


if __name__=='__main__':
    begin=time.process_time()
    try:main()
    finally:
        if '--child' not in sys.argv:
            freeze(STATE/'overhead'/('%d.json'%time.time_ns()),dict(at=now(),cpu_seconds=time.process_time()-begin,check=False,kind='replay review and supervisor'))
