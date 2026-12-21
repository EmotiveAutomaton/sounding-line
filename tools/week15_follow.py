"""Issue B native CPU supervisor. Timestamps and CPU use are observations only.

A queue reservation identifies unique work. A distinct START receipt, made only
under the shared lease lock, identifies a charged worker. Older running jobs
retain their original immutable attempt records.
"""
import argparse, concurrent.futures, csv, sys, time, os, json, math, psutil
from pathlib import Path
from contextlib import contextmanager
from runners.stage9.process_identity import is_same_live_process
from tools.week15_block import (w, STATE, RAW, K, R, units, old, read, filehash, freeze, atomic,
    now, native_identity, apply_profile, stopped, width, path_for, local_count, watch_paths)
REGISTER=STATE/'REGISTRATION_B.json'
SHEET=w.DESIGN/'SHEET_2026-12-21_B.md'
SHA='a2cb1e9f82726e7c0b1e2cb02dd8eb08ca440cbb197fa4a2f64f421dac90a241'
REG=read(REGISTER)
def authority():
    w.require(filehash(SHEET)==REG['sha256']==SHA and REG['edition']=='B' and REG['campaign']=='W15'
              and REG['gpu'] is False and REG['max_workers']==5 and REG['threads']==1
              and all(REG[k] is None for k in ('window','closing_time','stop_ladder','ceiling','protected'))
              and REG['historical_registration']==filehash(STATE/'T0.json'),'Registration mismatch')
    for u,digest in REG['verified_binds'].items():
        w.require(filehash(w.completed(u)/'COMPLETE.json')==digest,'Changed binding')

def register():
    authority()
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
        if name.startswith('PARAGON-bridge-'):module='r4_bridge'
        elif name.startswith('PARAGON-') and name.split('-')[1] in ('common','crossover','acts','discover','transfer'):module='r4_diary'
        if u not in units:
            w.unit(u,module,'COOL-schola PREEMPT-tempo',peak=6 if world else 5,cap=None,forecast=5400 if world else 1200)
    return ['R4-'+n for n in roster]


def usage():
    # Keep old reservation records as history. No estimate is a charge.
    charges=checks=0.
    for p in (STATE/'overhead').glob('*.json'):
        if p.name=='validation-hold.json':continue
        r=read(p)
        charges+=r['cpu_seconds']
        if r.get('check'):checks+=r['cpu_seconds']
    for p in RAW.glob('*/RESERVATION.json'):
        r=read(p)
        u=r['unit']
        w.require(r['campaign']=='W15' and u in units,'Unknown reservation')
        c=p.parent/'COST.json'
        if not c.exists():continue
        paid=read(c)
        w.require(paid['reservation_sha256']==filehash(p),'Cost mismatch')
        charge=paid['cpu_seconds']
        w.require(math.isfinite(charge) and charge>=0,'Bad charge')
        charges+=charge
        if u.startswith(('CHECK','R4-')):checks+=charge
    return charges,checks

def available(u):
    if stopped():return 'stop'
    if w.completed(u):return 'complete'
    if any(not w.completed(k) for k in units[u][-1]):return 'dependency'
    if any(w.result(k).get('gate')=='closed' for k in units[u][-1]):return 'closed'
    leases=R.lease_paths()
    if local_count(leases)>=width() or len(leases)>=old.shared_slot_limit():return 'slots'
    snap=old.resource_snapshot()
    if snap['disk_free_GiB']<20:return 'disk'
    if min(snap['ram_available_GiB'],snap['commit_headroom_GiB'])<14+units[u][1]+R.memory_reserve(leases):
        return 'headroom'
    return None

def pins(u):
    vals=w.pins(u)
    for p in (REGISTER,SHEET,Path(__file__).resolve(),w.DESIGN/'REGISTRATION_B.md'):
        vals[str(p)]=filehash(p)
    return vals

def qualify(u):
    d=path_for(u)
    w.require(available(u) in (None,'slots','headroom','disk'),'Missing prerequisites')
    rec=dict(unit=u,seed=0,pins=pins(u),fixture=w.fixture(u),cap=None,peak=units[u][1],route='local CPU',
             attempt=d.name,clock=None,edition='B',forecast_seconds=units[u][3],
             review='Owner checked design, controls, source and operator bytes')
    p=STATE/'reviews'/(d.name+'-'+w.digest(rec)+'.json')
    freeze(p,rec)
    return dict(unit=u,review=p.name,hash=filehash(p),attempt=d.name)

def verify(item):
    p=STATE/'reviews'/item['review']
    w.require(p.parent==STATE/'reviews' and filehash(p)==item['hash'],'Review changed')
    r=read(p)
    u=item['unit']
    w.require(r['attempt'] in (u,u+'-repair1') and not w.completed(u),'Replayed review')
    w.require(r['unit']==u and r['attempt']==item['attempt'] and r['cap'] is None and
              r['peak']==units[u][1] and r['clock'] is None and r['edition']=='B','Scope changed')
    w.require(r['pins']==pins(u) and r['fixture']==w.fixture(u),'Stale pins or fixture')
    return r

def arm(names,adopt=None):
    w.require(names and len(set(names))==len(names),'Unique units required')
    for key in ('COOL-schola','PREEMPT-tempo','CALLOUT-menu-grid','CALLOUT-stack-k2','CALLOUT-stack-k8','COOL-edits-half','COOL-edits-double','PARETO-mediator-sum','PARETO-mediator-proportional'):
        w.result(key)
    items=[qualify(u) for u in names]
    for item in items:verify(item)
    with K.admission_lock(R.OLD_SLOTS):
        if adopt:
            prior=read(adopt/'STATUS.json')
            w.require([i['unit'] for i in read(adopt/'PLAN.json')['items'] if prior['states'][i['unit']]=='ready']==names,'Old plan advanced. Review remaining units again.')
            live=[u for u,s in prior['states'].items() if s=='running']
            w.require(is_same_live_process(prior['native']) and live and all(
                is_same_live_process(read(RAW/u/'CHILD.json')['native']) for u in live),'Inspect old owner')
        for item in items:
            w.require(not (RAW/item['attempt']).exists(),'Duplicate attempt')
        folder=STATE/'blocks'/str(time.time_ns())
        freeze(folder/'PLAN.json',dict(at=now(),items=items,planned=width(),edition='B',
               adopts=adopt.name if adopt else None,authority=filehash(REGISTER)))
        # Claim the unstarted units as a single reviewed queue, without taking
        # CPU leases. The live predecessor recognizes reserved units natively.
        for item in items:
            d=RAW/item['attempt']
            d.mkdir(exist_ok=False)
            freeze(d/'RESERVATION.json',dict(unit=item['unit'],edition='B',campaign='W15',at=now(),
                stage='queue',block=folder.name,review=item,cap=None,deadline=None,threads=1))
        atomic(folder/'STATUS.json',dict(at=now(),native=native_identity(),states=dict.fromkeys(names,'ready')))
    watch_paths(folder,items)
    print('Reviewed',folder.name,len(names),flush=True)
    return folder

@contextmanager
def admit(item):
    lease=None
    u=item['unit']
    try:
        with K.admission_lock(R.OLD_SLOTS):
            r=verify(item)
            d=RAW/item['attempt']
            res=read(d/'RESERVATION.json')
            w.require(res['edition']=='B' and res['review']==item and not (d/'START.json').exists(),'Claim changed')
            w.require(d.name==item['attempt'],'Attempt mismatch')
            reason=available(u)
            if reason:raise RuntimeError('Hold '+reason)
            count=width()
            record=dict(native=native_identity(),family='W15',card=u,at=now(),attempt_root=str(d),
                        projected_peak_ram_GiB=r['peak'],runtime='week15B')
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
            freeze(d/'START.json',dict(**record,unit=u,campaign='W15',cap=r['cap'],review=item,
                   gear=1 if count==1 else 2,threads=1,slot=path.name,resources=snap,deadline=None,reservation_sha256=filehash(d/'RESERVATION.json')))
        yield d
    finally:
        if lease:old.release_slot(*lease)


def child(u,d):
    w.require(d.parent==RAW and d.name in (u,u+'-repair1'),'Unknown directory')
    res=read(d/'START.json')
    w.require(res['reservation_sha256']==filehash(d/'RESERVATION.json'),'Queue reservation changed')
    w.require(res['unit']==u and is_same_live_process(res['native']),'Missing live owner')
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
        error=None
        try:
            cmd=[sys.executable,'-B','-m','tools.week15_follow','--child',u,d.name]
            with K.measured_child(d,'execute',cmd) as proc:
                identity=native_identity(proc.pid)
                freeze(d/'CHILD.json',dict(native=identity,at=now()))
                while proc.poll() is None:
                    cpu=K.job_cpu(proc)
                    if stopped():raise RuntimeError('Operator stop')
                    if cpu>10*units[u][3] and not (d/'FORECAST.json').exists():
                        freeze(d/'FORECAST.json',dict(at=now(),cpu=cpu,forecast=units[u][3],reason='Investigate progress. Continue unless a fault is established.'))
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
        w.require(usage_path.is_file(),'Native metering receipt required')
        charge=read(usage_path)['cpu_seconds']
        with K.admission_lock(R.OLD_SLOTS):
            w.require(0<=charge and math.isfinite(charge),'Manual overrun reconciliation required')
            freeze(d/'COST.json',dict(cpu_seconds=charge,reservation_sha256=filehash(d/'RESERVATION.json'),
                                      at=now(),basis='Windows job including descendants'))
            term=dict(unit=u,at=now(),review=item['hash'],cost_sha256=filehash(d/'COST.json'))
            if error:
                freeze(d/'FAILED.json',dict(**term,reason=error))
                return 'failed'
            freeze(d/'COMPLETE.json',dict(**term,result_sha256=filehash(d/'RESULT.json'),verified=True))
            return 'complete'

def serve(folder):
    apply_profile()
    tasks=read(folder/'PLAN.json')['items']
    status={i['unit']:'complete' if (RAW/i['attempt']/'COMPLETE.json').exists() else
            'failed' if (RAW/i['attempt']/'FAILED.json').exists() else 'ready' for i in tasks}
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
                condition=available(u)
                if condition in ('slots','disk'):break
                if condition=='headroom':continue
                if condition:
                    status[u]='held '+condition
                    continue
                futures[pool.submit(dispatch,item)]=u
                status[u]='running'
            update()
            if not futures and 'ready' not in status.values():break
            time.sleep(2 if futures else 6)
    freeze(folder/'BLOCK_DONE.json',dict(block=folder.name,at=now(),states=status,plan=filehash(folder/'PLAN.json')))
    print(status,flush=True)



def main():
    names=register()
    p=argparse.ArgumentParser()
    group=p.add_mutually_exclusive_group(required=True)
    group.add_argument('--child',nargs=2)
    group.add_argument('--arm-reviewed',nargs='+',choices=names)
    group.add_argument('--adopt-ready')
    group.add_argument('--resume-block')
    group.add_argument('--verify',nargs='+',choices=names)
    args=p.parse_args()
    if args.child:
        u,attempt=args.child
        w.require(u in names,'Not a replay')
        return child(u,RAW/attempt)
    if args.verify:
        for n in args.verify:
            w.require(w.fixture(n) and pins(n),'Unqualified')
        print('Fixtures and pins verified',len(args.verify))
        return
    if args.resume_block:
        w.require(args.resume_block.isdecimal(),'Block id')
        folder=STATE/'blocks'/args.resume_block
        plan=read(folder/'PLAN.json')
        w.require(plan.get('edition')=='B' and plan['authority']==filehash(REGISTER) and not (folder/'BLOCK_DONE.json').exists(),'Resume plan')
        status=read(folder/'STATUS.json')
        w.require(not is_same_live_process(status['native']),'Supervisor already active')
        for item in plan['items']:
            d=RAW/item['attempt']
            w.require(read(d/'RESERVATION.json')['review']==item,'Resume identities')
            if not (d/'START.json').exists():verify(item)
            else:w.require((d/'COMPLETE.json').exists() or (d/'FAILED.json').exists(),'Reconcile missing terminal first')
        watch_paths(folder,plan['items'])
        return serve(folder)
    if args.adopt_ready:
        w.require(args.adopt_ready.isdecimal(),'Block id')
        source=STATE/'blocks'/args.adopt_ready
        s=read(source/'STATUS.json')['states']
        todo=[item['unit'] for item in read(source/'PLAN.json')['items'] if s[item['unit']]=='ready']
        w.require(all(u in names and units[u][0]=='r4_worlds' for u in todo),'Only the original world block')
        return serve(arm(todo,source))
    serve(arm(args.arm_reviewed))

if __name__=='__main__':
    begin=time.process_time()
    try:main()
    finally:
        if '--child' not in sys.argv:
            freeze(STATE/'overhead'/('%d.json'%time.time_ns()),dict(at=now(),cpu_seconds=time.process_time()-begin,check=False,kind='issue B review and supervisor'))
