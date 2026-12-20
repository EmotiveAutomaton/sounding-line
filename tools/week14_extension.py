"""One bounded continuation of the 24 clock-held Week 14 simulation cells."""
from tools.week14_adjacent import *
from tools import week14_block as native
from tools import week14_reserve as bank

SUNDAY = (1797775200, 1797780600, 1797783300, 1797786000)
FREEZE, DRAIN = SUNDAY[0] + 86400, SUNDAY[1] + 86400
# Separate administrative timestamps for this supplement. Neither is a
# compute deadline. The original Sunday seal and delivery are unchanged.
WINDOW = [FREEZE, DRAIN, SEAL + 86400, FINAL + 86400]
PREVIOUS = '7f311853ba9a6c46ea8b0b0b1e1f6a8bc107b48e50d5333f21153a7ef6776dc0'
NOTE = w.DESIGN / 'EXTENSION.md'
MODELS = {
    'separated': ('mixture',),
    'overlap': ('mixture','simplex','centers','factors'),
    'curved': ('mixture','simplex','centers','factors'),
    'stress1': ('mixture','simplex'),
    'stress2': ('mixture','simplex','centers','factors'),
}
NEW = tuple(sorted(
    (f'PARAGON-{mode}-{model}-{cohort}' for mode, models in MODELS.items()
     for model in models for cohort in ('0057','0056')
     if cohort == '0057' or (mode != 'separated' and
         (model in ('mixture','simplex') or (mode,model) == ('stress2','centers')))),
    key=lambda u: (-units[u][3],u)))
w.require(len(NEW) == 24 and w.digest(NEW) ==
          '1f0265985838ef10046dba33d97648f68d30e468e03bc5b2ded6ebf9280886df', 'Extension scope')


def prior_reviews():
    originals = {}
    for u in NEW:
        p, = (p for p in (STATE/'reviews').glob(u+'-*.json')
              if read(p)['clock'] == list(SUNDAY))
        rec = read(p)
        w.require(rec['unit'] == rec['attempt'] == u and
                  p.name == u+'-'+w.digest(rec)+'.json', 'Prior review mismatch')
        originals[u] = (p, filehash(p))
    w.require(w.digest([(u,h) for u,(_,h) in originals.items()]) == PREVIOUS,
              'Original review set changed')
    return originals


def reviewed(u, originals):
    w.require(u in NEW and not (RAW/u).exists() and not completed(u), 'Unlisted or started')
    path, sha = originals[u]
    original = read(path)
    w.require(filehash(path) == sha and units[u][2] == original['cap'] and
              units[u][1] == original['peak'] and original['pins'] == w.pins(u)
              and w.fixture(u) == original['fixture'], 'Changed simulation')
    # Keep scientific pins byte-identical for world checkpoint replay.
    return dict(original, clock=WINDOW, extension=dict(original=sha,
                authorization=filehash(NOTE), launcher=filehash(Path(__file__)),
                forecast=units[u][3], population=PREVIOUS))


def qualify(u, originals):
    r = reviewed(u, originals)
    path = STATE/'reviews'/(u+'-'+w.digest(r)+'.json')
    freeze(path,r)
    return dict(unit=u,review=path.name,hash=filehash(path),attempt=u)


def verify(item):
    u = item['unit']
    w.require(u in NEW and item['attempt'] == u, 'Outside continuation')
    r = bank.verify(item)
    w.require(r == reviewed(u, prior_reviews()), 'Stale continuation review')
    return r


def eligible(u, at=None):
    w.require(u in NEW, 'Outside continuation')
    return bank.eligible(u,at)


@contextmanager
def admit(item):
    verify(item)
    with bank.admit(item) as d:
        yield d


def dispatch(item):
    u=item['unit']
    with admit(item) as d:
        cap=units[u][2]
        error=None
        try:
            cmd=[sys.executable,'-B','-m','tools.week14_extension','--child',u,d.name]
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
    w.require(all(i['unit'] in NEW for i in tasks),'Bank scope')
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
    parser = argparse.ArgumentParser()
    parser.add_argument('--child',nargs=2)
    parser.add_argument('--arm-reviewed')
    args = parser.parse_args()
    # Only the dedicated executable and its children use the new clock.
    # No imported reporting module, parent dispatcher or live plan changes.
    w.require((native.FREEZE,native.DRAIN,bank.SEAL,bank.FINAL) == SUNDAY,
              'Unexpected parent clock')
    originals = prior_reviews()
    if args.child:
        u, attempt = args.child
        w.require(u in NEW and u == attempt, 'Out of scope')
        d = RAW/attempt
        res = read(d/'RESERVATION.json')
        p = STATE/'reviews'/res['review']['review']
        r = read(p)
        w.require(res['deadline'] == DRAIN and res['review']['hash'] == filehash(p)
                  and r['unit'] == u and r['clock'] == WINDOW
                  and r['extension']['original'] == originals[u][1]
                  and r['extension']['launcher'] == filehash(Path(__file__))
                  and r['extension']['authorization'] == filehash(NOTE), 'Wrong child')
        bank.DRAIN = DRAIN
        return bank.child(u,d)
    apply_profile()
    w.require(width() > 1 and not stopped(), 'Gear 2 and live controls required')
    w.require(all(bank.eligible(u) == 'clock' for u in NEW), 'Expected Sunday holds')
    items = [qualify(k,originals) for k in NEW]
    native.FREEZE, native.DRAIN = FREEZE, DRAIN
    bank.FREEZE, bank.DRAIN, bank.SEAL, bank.FINAL = WINDOW
    reasons = {u:eligible(u) for u in NEW}
    key = w.digest(items)
    print(key, reasons, flush=True)
    w.require(all(r in (None,'slots','headroom','disk') for r in reasons.values()),'Hold')
    if not args.arm_reviewed:
        return
    w.require(key == args.arm_reviewed, 'Stale reviews')
    with K.admission_lock(R.OLD_SLOTS):
        for plan in (STATE/'blocks').glob('*/PLAN.json'):
            if not (plan.parent/'BLOCK_DONE.json').exists():
                w.require(not any(i['unit'] in NEW for i in read(plan)['items']), 'Duplicate plan')
        w.require(all(not (RAW/u).exists() for u in NEW), 'Already reserved')
        folder = STATE/'blocks'/str(time.time_ns())
        freeze(folder/'PLAN.json',dict(at=now(),items=items,planned=width(),
               extension=key,original_clock=SUNDAY,clock=WINDOW))
        watch_paths(folder,items)
    w.require(read(folder/'PLAN.json')['items'] == items, 'Changed plan')
    print('Reviewed',folder.name,key,flush=True)
    serve(folder)


if __name__ == '__main__':
    main()
