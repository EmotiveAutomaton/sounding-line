"""Extend Week 14 without changing the code or counters of existing workers.

Legacy plans have finite, precharged tails. Only this entry point may admit
new work while reserve blocks exist. All claim the same physical leases.
"""
from tools.week14_calendars import *
from tools import week14_calendars as base

legacy = tuple(units)
ROOT = w.RAW
RAW = ROOT/'reserve'
GEOMETRY = tuple(f'PARAGON-{model}-{k}' for model in ('ordinal','centers','simplex','factors','mixture')
                 for k in ('0057','0056'))
TIMING = tuple(f'REPAIR-{name}-{k}' for name in ('reactivation','certainty')
               for k in ('0057','0056'))
for key in GEOMETRY:
    units[key] = ('geometry', 2, 10800, 1250, ('PARAGON-stability',COMMON))
for key in TIMING:
    units[key] = ('traces', 2, 7200, 460, ('REPAIR-role',COMMON))
DEPTH = GEOMETRY + TIMING


def root_for(u):
    return RAW if u in DEPTH else ROOT


def completed(u):
    if u not in DEPTH:
        return w.completed(u)
    ds = [p for p in (RAW/u, RAW/(u+'-repair1')) if (p/'COMPLETE.json').is_file()]
    w.require(len(ds) <= 1, 'Two successful attempts')
    return ds[0] if ds else None


def result(u):
    d = completed(u)
    rec = read(d/'COMPLETE.json')
    w.require(rec['unit'] == u and rec['result_sha256'] == filehash(d/'RESULT.json'), 'Invalid result')
    return read(d/'RESULT.json')


def legacy_tail():
    # Previously armed calendar jobs cannot see the reserve subdirectory.
    # Account for every still possible reservation before starting a new job.
    pending = set()
    for plan in (STATE/'blocks').glob('*/PLAN.json'):
        if (plan.parent/'BLOCK_DONE.json').exists():
            continue
        for item in read(plan)['items']:
            if item['unit'] in legacy and not (ROOT/item['attempt']/'RESERVATION.json').exists():
                pending.add((item['unit'],item['attempt']))
    return sum(units[u][2] for u,_ in pending)


def usage():
    spent, checks = base.usage()
    for p in RAW.glob('*/RESERVATION.json'):
        r=read(p)
        u=r['unit']
        review=STATE/'reviews'/r['review']['review']
        w.require(r['campaign']=='W14' and filehash(review)==r['review']['hash'] and
                  read(review)['unit']==u and r['cap']==read(review)['cap'] and
                  p.parent.name==read(review)['attempt'],'Reservation mismatch')
        cost=p.parent/'COST.json'
        charge=r['cap']
        if cost.exists():
            paid=read(cost)
            w.require(paid['reservation_sha256']==filehash(p),'Cost mismatch')
            charge=paid['cpu_seconds']
        w.require(0<=charge<=r['cap'],'Bad charge')
        spent+=charge
        if u.startswith('CHECK'):checks+=charge
    return spent,checks


def eligible_quick(u):
    if u not in DEPTH:
        return base.eligible_quick(u)
    return (bool(completed(u)) or (RAW/u/'RESERVATION.json').exists()
            or not Path(w.__file__).with_name('week14_'+units[u][0]+'.py').exists()
            or any(not completed(v) for v in units[u][-1]))


def eligible(u,at=None):
    w.require(u in DEPTH,'Unknown reserve job')
    condition=base.eligible(u,at)
    if condition:
        return condition
    if completed(u):
        return 'complete'
    cap=units[u][2]
    spent,checks=usage()
    projected=spent+cap+legacy_tail()
    if projected>LIMIT or old.balance()[0]+previous()+projected>old.CEILING:
        return 'CPU ceiling'
    if projected-checks>LIMIT-CHECK:
        return 'check reserve'
    return None


def path_for(u):
    w.require(u in DEPTH,'Unlisted work')
    if not (RAW/u).exists():return RAW/u
    w.require((RAW/u/'FAILED.json').is_file() and (RAW/u/'COST.json').is_file(),'No settled failure')
    w.require(not (RAW/u/'COMPLETE.json').exists(),'Cannot repeat a completed unit')
    p=RAW/(u+'-repair1')
    w.require(not p.exists(),'Attempt already exists')
    return p

def qualify(u):
    d=path_for(u)
    f=w.fixture(u)
    pins=w.pins(u)
    rec=dict(unit=u,seed=0,pins=pins,fixture=f,cap=units[u][2],peak=units[u][1],route='local CPU',
             attempt=d.name,clock=[FREEZE,DRAIN,SEAL,FINAL],review='Owner checked design, controls, source and operator bytes')
    p=STATE/'reviews'/(d.name+'-'+w.digest(rec)+'.json')
    freeze(p,rec)
    return dict(unit=u,review=p.name,hash=filehash(p),attempt=d.name)

def verify(item):
    p=STATE/'reviews'/item['review']
    w.require(p.parent==STATE/'reviews' and filehash(p)==item['hash'],'Review changed')
    r=read(p)
    u=item['unit']
    w.require(r['attempt'] in (u,u+'-repair1') and not completed(u),'Replayed review')
    w.require(r['unit']==u and r['attempt']==item['attempt'] and r['cap']==units[u][2] and
              r['peak']==units[u][1] and r['clock']==[FREEZE,DRAIN,SEAL,FINAL],'Scope changed')
    w.require(r['pins']==w.pins(u) and r['fixture']==w.fixture(u),'Stale pins or fixture')
    return r

@contextmanager
def admit(item):
    lease=None
    u=item['unit']
    try:
        with K.admission_lock(R.OLD_SLOTS):
            r=verify(item)
            d=path_for(u)
            w.require(d.name==item['attempt'],'Attempt mismatch')
            reason=eligible(u)
            if reason:raise RuntimeError('Hold '+reason)
            count=width()
            record=dict(native=native_identity(),family='W14',card=u,at=now(),attempt_root=str(d),
                        projected_peak_ram_GiB=r['peak'],runtime='week14')
            for i in (4,5,6,7,0,1,2,3):
                path=(R.NEW_SLOTS if i>=4 else R.OLD_SLOTS)/f'slot-{i}.json'
                try:
                    with path.open('x',encoding='utf8') as f:json.dump(record,f)
                except FileExistsError:continue
                lease=(path,record)
                break
            w.require(lease,'No free lease')
            snap=R.post_claim()
            w.require(local_count(R.lease_paths())<=width() and len(R.lease_paths())<=old.shared_slot_limit(),'Shared allocation changed')
            d.mkdir(parents=True,exist_ok=False)
            freeze(d/'RESERVATION.json',dict(**record,unit=u,campaign='W14',cap=r['cap'],review=item,
                   gear=1 if count==1 else 2,threads=1,slot=path.name,resources=snap,deadline=DRAIN))
        yield d
    finally:
        if lease:old.release_slot(*lease)

def child(u,d):
    w.require(d.parent==RAW and d.name in (u,u+'-repair1'),'Unknown directory')
    res=read(d/'RESERVATION.json')
    w.require(res['unit']==u and is_same_live_process(res['native']) and time.time()<DRAIN,'Missing live owner')
    w.require(read(next(p for p in R.lease_paths() if p.name==res['slot']))['attempt_root']==str(d),'Missing lease')
    apply_profile()
    info=psutil.Process()
    freeze(d/'PROFILE.json',dict(native=native_identity(),cpus=info.cpu_affinity(),priority=int(info.nice()),at=now()))
    operator=w.mod(u)
    from threadpoolctl import threadpool_limits,threadpool_info
    with threadpool_limits(limits=1):
        x=operator.run(u,d)
        pools=[(p['internal_api'],p['num_threads']) for p in threadpool_info()]
        w.require(all(n==1 for _,n in pools),'Numerical threads exceeded')
        freeze(d/'THREADS.json',dict(pools=pools))
    w.digest(x)
    freeze(d/'RESULT.json',x)
    w.require(read(d/'RESULT.json')==json.loads(json.dumps(x)),'Output readback')

def watch_paths(folder,items):
    sys.path.insert(0,str(REPO/'tools'))
    import codex_watch as watch
    from codex_common import atomic_json
    cfg=read(watch.STATE/'watch.json')
    w.require(cfg.get('block_mode'),'Missing block policy')
    mark=(folder/'BLOCK_DONE.json').relative_to(REPO).as_posix()
    paths={mark}|{(RAW/i['attempt']/(t+'.json')).relative_to(REPO).as_posix()
                  for i in items for t in ('COMPLETE','FAILED')}
    cfg['paths']=sorted(set(cfg['paths'])|paths)
    cfg['urgent_paths']=sorted(set(cfg.get('urgent_paths',()))|{mark})
    atomic_json(watch.STATE/'watch.json',cfg)
    w.require(paths<=set(read(watch.STATE/'watch.json')['paths']),'Watcher registration failed')

def arm(names):
    w.require(names and len(set(names))==len(names),'Select unique units')
    w.require(all(eligible(u) in (None,'slots','headroom','disk') for u in names),'Unqualified unit')
    items=[qualify(u) for u in names]
    for item in items:verify(item)
    folder=STATE/'blocks'/str(time.time_ns())
    spec=freeze(folder/'PLAN.json',dict(at=now(),items=items,planned=width()))
    watch_paths(folder,items)
    print('Reviewed',folder.name,','.join(names),flush=True)
    return folder

def dispatch(item):
    u=item['unit']
    with admit(item) as d:
        cap=units[u][2]
        error=None
        try:
            cmd=[sys.executable,'-B','-m','tools.week14_reserve','--child',u,d.name]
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
    p.add_argument('--only', nargs='+', choices=DEPTH)
    args = p.parse_args()
    if args.child:
        u, attempt = args.child
        w.require(u in DEPTH, 'Unlisted comparison')
        return child(u, RAW/attempt)
    apply_profile()
    names = args.only or [k for k in DEPTH if not eligible_quick(k)]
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
