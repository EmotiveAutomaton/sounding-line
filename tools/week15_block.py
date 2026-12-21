"""Week 15 native admission. Immutable plans, one shared slot bank, metered child jobs."""
from runners.drive.cards import week15 as w
from runners.drive.cards import week11_income_gear as old
from runners.stage14.common import freeze, atomic, filehash, read, now, REPO
from runners.stage9.process_identity import native_identity, is_same_live_process
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
import argparse, concurrent.futures, json, os, subprocess, sys, time
import psutil

STATE, RAW, units = w.STATE,w.RAW,w.UNITS
PREV=REPO/'.agent-state/drive-20261209/week11'
LIMIT=900000
CHECK=135000
FREEZE,DRAIN,SEAL,FINAL=1798207200,1798212600,1798215300,1798218000
LEAD=1798164000
REG=read(STATE/'T0.json')
w.require(REG['sha256']==w.SHA and REG['ceiling']==LIMIT and REG['protected']==CHECK and [REG[k] for k in ('lead','last_start','park','freeze','delivery')]==[LEAD,FREEZE,DRAIN,SEAL,FINAL], 'Clock or allowance mismatch')
CLOSE=old.CLOSING_TABLE
CTRL=PREV/'LOCAL_GEAR1.json'
R=old.resources
K=old.kernel
def closed():
    p=REPO/'docs/exchange/WEEK11_CLOSING_TABLE.md'
    e=old.ROOT.parent/'drive-calendar-20261209-week11/CLOSING_TABLE_DUE.json'
    return (datetime.now(timezone.utc)>=CLOSE and e.is_file() and read(e)['scheduled']==CLOSE.isoformat()
            and read(e)['campaign']==old.CAMPAIGN and p.is_file() and p.stat().st_size>10000
            and ((REPO/'.agent-state/drive-20261218/week13/closing-cleared.json')).is_file() and read((REPO/'.agent-state/drive-20261218/week13/closing-cleared.json'))['sha256']==filehash(p))

def width():
    if CTRL.exists():
        g=read(CTRL)
        w.require(g['gear']==1 and g['jobs']==1 and 0<g['affinity_mask'].bit_count()<=2,'Bad Gear 1 profile')
        return 1
    w.require(closed(),'Closing clearance required for Gear 2')
    return min(old.shared_slot_limit()-3,5)

def usage():
    charges=0.
    checks=0.
    for p in (STATE/'overhead').glob('*.json'):
        r=read(p)
        charges+=r['cpu_seconds']
        if r.get('check'):checks+=r['cpu_seconds']
    for p in RAW.glob('*/RESERVATION.json'):
        r=read(p)
        u=r['unit']
        w.require(r['campaign']=='W15' and u in units and r['cap']==units[u][2],'Reservation mismatch')
        c=p.parent/'COST.json'
        charge=r['cap']
        if c.exists():
            paid=read(c)
            w.require(paid['reservation_sha256']==filehash(p),'Cost mismatch')
            charge=paid['cpu_seconds']
        w.require(0<=charge<=r['cap'],'Bad charge')
        charges+=charge
        if u.startswith('CHECK'):checks+=charge
    return charges,checks

def local_count(leases):
    # Peer leases still count against the shared ceiling and all memory floors.
    return sum(not str(read(p).get('card','')).lower().startswith(('tompathy-','ghost-')) for p in leases)

def stopped():return any((root/'STOP').exists() for root in (STATE,PREV,REPO/'.agent-state/drive-20261219/week14',REPO/'.agent-state/drive-20261218/week13'))

def eligible(u,at=None):
    t=time.time() if at is None else at
    if u not in units:raise ValueError('Unknown unit')
    _,peak,cap,forecast,parents=units[u]
    if t<REG['start_epoch'] or (u in w.MAIN and t+1.25*forecast+120>=LEAD):return 'clock'
    if t>=FREEZE or t+2*forecast+120>=DRAIN:return 'clock'
    if stopped():return 'stop'
    if u not in units:raise ValueError('Unknown unit')
    if not Path(w.__file__).with_name('week15_'+units[u][0]+'.py').is_file():return 'unbuilt'
    if w.completed(u):return 'complete'
    if any(not w.completed(p) for p in parents):return 'dependency'
    if any(w.result(p).get('gate')=='closed' for p in parents):return 'closed'
    if u.startswith('PARETO-separate') and not (w.completed('PARETO-bind')/'LOCAL_GROUPS.json').exists():return 'no participant key'
    if u=='COOL-reaccept' and not w.result('COOL-bind')['supported']:return 'support'
    if u=='ARROW-persist' and not w.result('ARROW-bind')['supported']:return 'support'
    if u in ('PREEMPT-cal','PREEMPT-diary') and not w.result('PREEMPT-bind')['supported']:return 'support'
    if u.startswith('CALLOUT-stack') and u!='CALLOUT-stack-bind' and not w.result('CALLOUT-stack-bind')['supported'] and u.endswith('-cal'):return 'description'
    if (RAW/u/'RESERVATION.json').exists() and not (RAW/u/'FAILED.json').exists():return 'reserved'
    if (RAW/(u+'-repair1')).exists():return 'attempt limit'
    leases=R.lease_paths()
    if local_count(leases)>=width() or len(leases)>=old.shared_slot_limit():return 'slots'
    snap=old.resource_snapshot()
    if snap['disk_free_GiB']<20:return 'disk'
    if snap['ram_available_GiB']<6 or min(snap['ram_available_GiB'],snap['commit_headroom_GiB'])<14+peak+R.memory_reserve(leases):
        return 'headroom'
    spent,checks=usage()
    if spent+cap>LIMIT:return 'CPU ceiling'
    if not u.startswith('CHECK') and (spent-checks+cap>LIMIT-CHECK or cap>0.85*width()*(DRAIN-t)):return 'check reserve'
    return None

def path_for(u):
    w.require(u in units,'Unlisted work')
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
    w.require(r['attempt'] in (u,u+'-repair1') and not w.completed(u),'Replayed review')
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
            record=dict(native=native_identity(),family='W15',card=u,at=now(),attempt_root=str(d),
                        projected_peak_ram_GiB=r['peak'],runtime='week15')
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
            freeze(d/'RESERVATION.json',dict(**record,unit=u,campaign='W15',cap=r['cap'],review=item,
                   gear=1 if count==1 else 2,threads=1,slot=path.name,resources=snap,deadline=LEAD if u in w.MAIN else DRAIN))
        yield d
    finally:
        if lease:old.release_slot(*lease)

def apply_profile():
    p=psutil.Process()
    p.nice(psutil.BELOW_NORMAL_PRIORITY_CLASS)
    if width()==1:
        mask=read(CTRL)['affinity_mask']
        p.cpu_affinity([i for i in range(mask.bit_length()) if (mask>>i)&1])
        w.require(sum(1<<i for i in p.cpu_affinity())==mask,'Wrong mask')

def child(u,d):
    w.require(d.parent==RAW and d.name in (u,u+'-repair1'),'Unknown directory')
    res=read(d/'RESERVATION.json')
    w.require(res['unit']==u and is_same_live_process(res['native']) and time.time()<(LEAD if u in w.MAIN else DRAIN),'Missing live owner')
    w.require(read(next(p for p in R.lease_paths() if p.name==res['slot']))['attempt_root']==str(d),'Missing lease')
    apply_profile()
    info=psutil.Process()
    freeze(d/'PROFILE.json',dict(native=native_identity(),cpus=info.cpu_affinity(),priority=int(info.nice()),at=now()))
    operator=w.mod(u)
    w.require(os.environ['CUDA_VISIBLE_DEVICES']=='' and os.environ['OMP_NUM_THREADS']=='1','Device profile')
    from threadpoolctl import threadpool_limits,threadpool_info
    with threadpool_limits(limits=1):
        x=operator.run(u,d)
        pools=[(p['internal_api'],p['num_threads']) for p in threadpool_info()]
        w.require(all(n==1 for _,n in pools),'Numerical threads exceeded')
        freeze(d/'THREADS.json',dict(pools=pools))
    w.digest(x)
    freeze(d/'RESULT.json',x)
    w.require(read(d/'RESULT.json')==json.loads(json.dumps(x)),'Output readback')

def dispatch(item):
    u=item['unit']
    with admit(item) as d:
        cap=units[u][2]
        error=None
        try:
            cmd=[sys.executable,'-B','-m','tools.week15_block','--child',u,d.name]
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

def plan():
    snap=old.resource_snapshot()
    cons,_=usage()
    return dict(at=now(),max_workers=width(),leases=len(R.lease_paths()),shared_limit=old.shared_slot_limit(),
                peer_reservation=R.shared_reservation()['active'],resources=snap,
                closing_due=CLOSE.isoformat(),cleared=closed(),freeze=FREEZE,drain=DRAIN,seal=SEAL,final=FINAL,
                current_charges=cons,cap=LIMIT,reserved_checks=CHECK,
                units={u:dict(ready=(not eligible_quick(u)),forecast_seconds=v[3],needs=v[4],
                         source='local or generated')
                        for u,v in units.items()})

def eligible_quick(u):
    return bool(w.completed(u)) or (RAW/u/'RESERVATION.json').exists() and not (RAW/u/'FAILED.json').exists() or (RAW/(u+'-repair1')).exists() or not Path(w.__file__).with_name('week15_'+units[u][0]+'.py').exists() or any(
        not w.completed(v) for v in units[u][-1])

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

def resume_test():
    import tempfile
    with tempfile.TemporaryDirectory(dir=STATE) as tmp:
        p=Path(tmp)/'shard.json'
        src="from runners.stage14.common import freeze; from pathlib import Path; import time,sys; freeze(Path(sys.argv[1]),dict(seed=0,items=[1,2])); time.sleep(120)"
        with K.measured_child(Path(tmp),'restart',[sys.executable,'-B','-c',src,str(p)]) as c:
            for _ in range(250):
                if p.exists():break
                time.sleep(.05)
            w.require(c.poll() is None and p.exists(),'Fixture checkpoint missing')
            h=filehash(p)
        w.require(filehash(p)==h and read(p)['items']==[1,2],'Checkpoint did not survive')
        freeze(p,dict(seed=0,items=[1,2]))
        try:freeze(p,dict(seed=0,items=[2,3]))
        except ValueError:pass
        else:raise ValueError('Changed checkpoint accepted')
    print('Killed constructed shard, retained checked prefix, rejected changed duplicate')

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--workers',choices=['auto'],default='auto')
    p.add_argument('--plan',action='store_true')
    p.add_argument('--check-clock',action='store_true')
    p.add_argument('--check-resume',action='store_true')
    p.add_argument('--child',nargs=2)
    p.add_argument('--arm-reviewed',nargs='+',choices=units)
    a=p.parse_args()
    if a.child:return child(a.child[0],RAW/a.child[1])
    if a.check_clock:
        w.require([datetime.fromtimestamp(t,timezone.utc).strftime('%m-%d %H:%M') for t in [FREEZE,DRAIN,SEAL,FINAL]]
                  ==['12-25 14:00','12-25 15:30','12-25 16:15','12-25 17:00'],'Wrong clock')
        w.require(eligible('BIND',FREEZE)=='clock','Late science accepted')
    if a.check_resume:resume_test()
    if a.plan:print(json.dumps(plan()))
    if a.arm_reviewed:
        folder=arm(a.arm_reviewed)
        serve(folder)

if __name__=='__main__':
    start=time.process_time()
    try:
        main()
    finally:
        if '--child' not in sys.argv:
            freeze(STATE/'overhead'/('%d.json'%time.time_ns()),dict(at=now(),cpu_seconds=time.process_time(),check='--arm-reviewed' not in sys.argv,kind='admission and fixtures'))
