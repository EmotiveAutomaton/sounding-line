"""Standalone successor while the scaled-clock dispatcher retains its pins."""
from tools.week14_scaled import *

COMMON='PARAGON-common'
units[COMMON]=('transport',3,900,120,('PARAGON-discover','PARAGON-transfer'))

def preceding_admissions_pending():
    # Never add a reservation unknown to an older dispatcher that is
    # still computing its global budget for subsequent admissions.
    for p in (STATE/'blocks').glob('*/PLAN.json'):
        if (p.parent/'BLOCK_DONE.json').exists():
            continue
        for item in read(p)['items']:
            if item['unit'] in SCALED and not (RAW/item['attempt']/'RESERVATION.json').exists():
                return True
    return False

def dispatch(item):
    u=item['unit']
    with admit(item) as d:
        cap=units[u][2]
        error=None
        try:
            cmd=[sys.executable,'-B','-m','tools.week14_transport','--child',u,d.name]
            with K.measured_child(d,'execute',cmd) as proc:
                identity=native_identity(proc.pid)
                freeze(d/'CHILD.json',dict(native=identity,at=now()))
                while proc.poll() is None:
                    cpu=K.job_cpu(proc)
                    if cpu+10>=cap or time.time()>=DRAIN or stopped():raise RuntimeError('Time or stop')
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
                if not condition and u==COMMON and preceding_admissions_pending():continue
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
                  ==['12-20 14:00','12-20 15:30','12-20 16:15','12-20 17:00'],'Wrong clock')
        w.require(eligible('BIND',FREEZE)=='clock','Late science accepted')
    if a.check_resume:resume_test()
    if a.plan:print(json.dumps(plan()))
    if a.arm_reviewed:serve(arm(a.arm_reviewed))

if __name__=='__main__':main()
