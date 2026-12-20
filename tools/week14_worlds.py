"""Metered Week 14 response-world banks on the same reserve account."""
from tools import week14_reserve as bank
from tools.week14_reserve import *
from runners.drive.cards.week14_worlds import MODES

# Immutable for every admission. Round the observed upper CPU time up
# before applying a 25 percent margin and a two-minute release allowance.
UPPER = {'ordinal': (11,8), 'centers': (39,27), 'factors': (35,23),
         'simplex': (44,30), 'mixture': (47,34)}
WORLDS = tuple(f'PARAGON-{mode}-{model}-{k}' for mode in MODES
               for model in UPPER for k in ('0057','0056'))
for key in WORLDS:
    _, mode, model, cohort = key.split('-')
    forecast = UPPER[model][cohort=='0056']*250+120
    units[key] = ('worlds',2,int(1.5*forecast),forecast,('PARAGON-stability',COMMON))
# The extension applies only to the new dispatcher and its own children.
bank.DEPTH = DEPTH = GEOMETRY + TIMING + WORLDS


def dispatch(item):
    u=item['unit']
    with admit(item) as d:
        cap=units[u][2]
        error=None
        try:
            cmd=[sys.executable,'-B','-m','tools.week14_worlds','--child',u,d.name]
            with K.measured_child(d,'execute',cmd) as proc:
                identity=native_identity(proc.pid)
                freeze(d/'CHILD.json',dict(native=identity,at=now()))
                peak = 0
                while proc.poll() is None:
                    cpu=K.job_cpu(proc)
                    if cpu+10>=cap or time.time()>=DRAIN or stopped():raise RuntimeError('Time or stop')
                    snap=old.resource_snapshot()
                    if snap['ram_available_GiB']<4 or snap['commit_headroom_GiB']<6 or snap['disk_free_GiB']<20:
                        atomic(d/'RESOURCE_FLOOR.json',snap)
                        raise RuntimeError('Shared resource floor')
                    try:
                        info = psutil.Process(proc.pid)
                        procs = [info, *info.children(recursive=True)]
                        committed = sum(x.memory_info().private for x in procs)
                    except (psutil.NoSuchProcess, psutil.AccessDenied):
                        committed = 0
                    peak = max(peak,committed)
                    atomic(d/'PROGRESS.json',dict(at=now(),native=identity,cpu_seconds=cpu,
                                                 sampled_peak_commit_bytes=peak))
                    time.sleep(1)
                if proc.poll()!=0:raise RuntimeError('Measured child exit '+str(proc.poll()))
            x=read(d/'RESULT.json')
            w.require(x['limit'] and x['sample'] and x['rows'],'Incomplete study')
            w.digest(x)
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
    w.require(all(i['unit'] in WORLDS for i in tasks),'Bank scope')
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
                if condition in ('slots','headroom','disk'):break
                if not condition and (RAW/item['attempt']).exists():
                    status[u]='held duplicate'
                    continue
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


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--child', nargs=2)
    p.add_argument('--arm-reviewed')
    p.add_argument('--only', nargs='+', choices=WORLDS)
    args = p.parse_args()
    if args.child:
        u, attempt = args.child
        w.require(u in WORLDS, 'Unlisted comparison')
        return child(u, RAW/attempt)
    apply_profile()
    names = args.only or [k for k in WORLDS if not eligible_quick(k)]
    w.require(all(k in WORLDS for k in names),'Bank scope')
    items = [qualify(k) for k in names]
    for item in items:
        verify(item)
    key = w.digest(items)
    print(key, [(k, eligible(k)) for k in names], flush=True)
    if args.arm_reviewed:
        w.require(key == args.arm_reviewed, 'Stale reviews')
        folder = arm(names)
        w.require(read(folder/'PLAN.json')['items'] == items, 'Changed reviews')
        serve(folder)


if __name__ == '__main__':
    main()
