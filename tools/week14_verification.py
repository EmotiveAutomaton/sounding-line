"""Check-only successor using the Week 14 native admission and charge protocol."""
from tools.week14_transport import *

AUDIT = 'CHECK14-common'
units[AUDIT] = ('check_common', 3, 900, 120, (COMMON,))

def dispatch(item):
    u=item['unit']
    with admit(item) as d:
        cap=units[u][2]
        error=None
        try:
            cmd=[sys.executable,'-B','-m','tools.week14_verification','--child',u,d.name]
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


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--child', nargs=2)
    parser.add_argument('--arm-reviewed', metavar='REVIEW_HASH')
    args = parser.parse_args()
    if args.child:
        u, name = args.child
        w.require(u == AUDIT, 'Unlisted audit')
        return child(u, RAW / name)
    apply_profile()
    review = qualify(AUDIT)
    verify(review)
    if not args.arm_reviewed:
        print(json.dumps(dict(review=review, gate=eligible(AUDIT))))
        return
    w.require(review['hash'] == args.arm_reviewed, 'Review changed')
    folder = arm([AUDIT])
    item, = read(folder/'PLAN.json')['items']
    w.require(item == review, 'Unexpected manifest')
    state = {'native':native_identity(), 'states':{AUDIT:'ready'}}

    def update(stage):
        state['states'][AUDIT] = stage
        atomic(folder/'STATUS.json', dict(state, at=now()))

    while True:
        update('ready')
        gate = eligible(AUDIT)
        if gate in ('slots','headroom','disk'):
            time.sleep(5)
            continue
        if gate:
            update('held '+gate)
            break
        update('running')
        try:
            update(dispatch(item))
        except Exception as exc:
            if str(exc) in ('Hold slots','Hold headroom','Hold disk','No free lease'):
                time.sleep(5)
                continue
            atomic(folder/(AUDIT+'-hold.json'), dict(reason=str(exc), at=now()))
            update('admission held')
        break
    freeze(folder/'BLOCK_DONE.json', dict(at=now(), block=folder.name, states=state['states'],
                                          plan=filehash(folder/'PLAN.json')))


if __name__ == '__main__':
    main()
