"""Week 16 CPU queue. Reuse the established native hardware, identity and accounting services.
DESIGN CHECK (2026-12-22)
Lessons read: LESSONS sections 3 to 5 and CONTROLS section 1.
Gates, null/alternative/direction: under the null and under the alternative
only complete authenticated panels may be filed. Missing panels can bias
either direction. An absent claim must never suffice to declare a result.
Verdict bands per arm, exhaustive: wait for capacity, stop on a broken pin,
record a failed exit, otherwise verify every output before completion.
"""
import argparse
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
import importlib
import json
import os
from pathlib import Path
import sys
import time
import math
import psutil

from tools import week15_follow as q
from runners.stage14.common import REPO, atomic, filehash, freeze, now, read
from runners.drive.cards.week15 import require, digest
from runners.stage9.process_identity import native_identity, is_same_live_process

from runners.drive.cards import week16 as reg

STATE, RAW = reg.STATE, reg.RAW
REG = reg.DESIGN/'DESIGN.md'
HEAD = '8c3bfffc2ccc094e230c0a9676c7cecf0a79d32f'
UNITS = {'W16-'+u: ('inventory' if u=='BIND' else 'bind_'+u.split('-')[0].lower(),reg.parents(u),
                    6 if u.startswith('SPEECH') else 3, 300) for u in reg.BINDS}
for code in reg.CALS+reg.PAIRS+[reg.HOLM]+reg.WAVE3+reg.CONDITIONAL+reg.RESERVE:
    UNITS['W16-'+code] = (code.lower().replace('-','_'),reg.parents(code),6,3600)
UNITS['W16-REPAIR-bind-pairs']=('bind_awry',['REPAIR-bind'],3,300)
# Keep one scientific R4 row. The five interleaved sets make independent
# claims on the same shared resources as every other measured child.
DEEP='R4-DEEP-BANKS'
PARTS=tuple(DEEP+'-part'+str(i) for i in range(5))
for i,part in enumerate(PARTS):
    UNITS['W16-'+part]=('r4_deep_banks',reg.parents(DEEP),7 if i==0 else 3,5100)
UNITS['W16-'+DEEP]=('r4_deep_banks',reg.parents(DEEP)+list(PARTS),3,120)
for code in reg.CALS:
    module, parents, memory, forecast=UNITS['W16-'+code]
    UNITS['W16-'+code]=(module,parents+['REPAIR-bind-pairs'],memory,forecast)


def operator(u):
    if u[4:] in PARTS and (RAW/u/'FAILED.json').is_file():
        return importlib.import_module('runners.drive.cards.week16_r4_resume')
    return importlib.import_module('runners.drive.cards.week16_'+UNITS[u][0])


def pins(u):
    first = read(STATE/'T0.json')
    require(first['anchor']==HEAD and filehash(reg.SHEET)==first['sheet'] and
            all(first[k] is None for k in ['deadline','cap','stop_ladder']),'Registration changed')
    op = operator(u)
    local = [Path(__file__),Path(op.__file__),Path(reg.__file__),REG,reg.SHEET,STATE/'T0.json',
             Path(q.__file__),REPO/'tools/week15_block.py',REPO/'runners/stage9/process_identity.py',
             REPO/'runners/drive/cards/week16_inventory.py',REPO/'runners/drive/cards/week15.py']
    for v in UNITS[u][1]:
        base=reg.completed(v)
        local.extend([base/'COMPLETE.json',base/'RESULT.json',base/'CHECKS.json'])
    local.extend(op.inputs(u))
    if u[4:] in reg.CALS:
        local.extend([REG.parent/'CALIBRATION.md',REPO/'runners/drive/cards/week16_bank.py'])
    if u[4:] in (*reg.CONDITIONAL,*reg.RESERVE,*PARTS):
        from tools import week16_handoffs
        if u[4:] in reg.WHILE_CANDOR+reg.BEFORE_ATTENTION+PARTS:
            # op.inputs validates every document and payload for this study.
            # Keep the exact batch receipt pinned without rereading other datasets.
            promoted=read(STATE/'R46.json')
            hand=Path(os.environ['SOUNDING_LINE_DATA_ROOT'])/'_handoffs/repo-requests'/week16_handoffs.COMMISSION/'READY.json'
            require(filehash(hand)==promoted['receipt'],'R46 delivery changed. Verify again.')
            local.append(hand)
        else:
            promoted=week16_handoffs.scan()
        require(not promoted['held'],'Check changed handoff')
        if u[4:] in reg.CONDITIONAL:
            require(u[4:] in promoted['after_wave3'],'Conditional entry not cleared')
        order=reg.WHILE_CANDOR if u[4:] in reg.WHILE_CANDOR else promoted['after_wave3']
        if u[4:] in reg.BEFORE_ATTENTION+PARTS:
            require(set(reg.WHILE_CANDOR+('COOL-costello',))<=set(promoted['after_wave3']),
                    'New delivery requires review')
            local.append(reg.DESIGN/'RESERVE.md')
        for unlocked in order:
            if unlocked==u[4:]:
                break
            local.append(reg.completed(unlocked)/'COMPLETE.json')
        local.append(Path(week16_handoffs.__file__))
    return {str(f.resolve()):filehash(f) for f in set(local)}


def watch_paths(folder,items):
    sys.path.insert(0,str(REPO/'tools'))
    import codex_watch as watch
    from codex_common import atomic_json
    cfg=read(watch.STATE/'watch.json')
    require(cfg.get('block_mode'),'Missing block policy')
    mark=(folder/'BLOCK_DONE.json').relative_to(REPO).as_posix()
    paths={mark}|{(RAW/i['attempt']/(t+'.json')).relative_to(REPO).as_posix()
                  for i in items for t in ('COMPLETE','FAILED')}
    cfg['paths']=sorted(set(cfg['paths'])|paths)
    cfg['urgent_paths']=sorted(set(cfg.get('urgent_paths',()))|{mark})
    atomic_json(watch.STATE/'watch.json',cfg)
    require(paths<=set(read(watch.STATE/'watch.json')['paths']),'Watcher registration failed')


def validate(item):
    path = STATE/'reviews'/item['review']
    require(path.parent==STATE/'reviews' and filehash(path)==item['hash'],'Review digest')
    review = read(path)
    u = item['unit']
    require(review['unit']==u and review['attempt']==item['attempt'] and
            (item['attempt']==u or item['attempt'].removeprefix(u+'-repair').isdigit()) and review['pins']==pins(u)
            and review['fixture']==operator(u).fixture(u),'Identity or source mismatch')
    return review


def review(u):
    attempt = u
    retry=0
    while (RAW/attempt).exists():
        failed = RAW/attempt/'FAILED.json'
        require(failed.exists() and not (RAW/attempt/'COMPLETE.json').exists() and
                read(failed)['cost_sha256']==filehash(RAW/attempt/'COST.json'),'Already started or unaccounted')
        retry+=1
        attempt = u+'-repair'+str(retry)
    require(not (RAW/attempt).exists(),'Duplicate attempt')
    op = operator(u)
    spec = dict(unit=u,attempt=attempt,pins=pins(u),fixture=op.fixture(u),parent=UNITS[u][1],
                host='workstation CPU',peak=UNITS[u][2],forecast=UNITS[u][3],threads=1,
                window=None,stop_ladder=None,ceiling=None,seed=0,scope='JT-JY',
                review='Operator reviewed source, registration, coverage, stopping rules and constructed tests')
    name = attempt+'-'+digest(spec)+'.json'
    path = STATE/'reviews'/name
    freeze(path,spec)
    return dict(unit=u,attempt=attempt,review=name,hash=filehash(path))


def ready(peak):
    leases = q.R.lease_paths()
    if q.local_count(leases)>=q.width() or len(leases)>=q.old.shared_slot_limit():
        return False
    s = q.old.resource_snapshot()
    return s['disk_free_GiB']>=20 and min(s['ram_available_GiB'],s['commit_headroom_GiB'])>=14+peak+q.R.memory_reserve(leases)


def floor():
    s = q.old.resource_snapshot()
    require(s['ram_available_GiB']>=4 and s['commit_headroom_GiB']>=6 and s['disk_free_GiB']>=20,
            'Shared resource floor')
    return s


@contextmanager
def claim(item,d):
    r = validate(item)
    lease = None
    try:
        while not lease:
            require(not q.stopped() and not (STATE/'STOP').exists(),'Operator stop')
            with q.K.admission_lock(q.R.OLD_SLOTS):
                require(not (d/'START.json').exists() and read(d/'RESERVATION.json')['review']==item,'Claim changed')
                if ready(r['peak']):
                    record = dict(native=native_identity(),family='W16',card=item['unit'],at=now(),
                                  attempt_root=str(d),projected_peak_ram_GiB=r['peak'],runtime='week16')
                    for i in (4,5,6,7,0,1,2,3):
                        path = (q.R.NEW_SLOTS if i>=4 else q.R.OLD_SLOTS)/f'slot-{i}.json'
                        try:
                            with path.open('x',encoding='utf8') as f:
                                json.dump(record,f)
                        except FileExistsError:
                            continue
                        lease = path,record
                        break
                    if lease:
                        snap = q.R.post_claim()
                        require(q.local_count(q.R.lease_paths())<=q.width() and
                                len(q.R.lease_paths())<=q.old.shared_slot_limit(),'Over allocation')
                        freeze(d/'START.json',dict(**record,gear=1 if q.width()==1 else 2,threads=1,
                            slot=path.name,review=item,resources=snap,deadline=None,cap=None,
                            reservation_sha256=filehash(d/'RESERVATION.json')))
            if not lease:
                time.sleep(4)
        yield
    finally:
        if lease:
            q.old.release_slot(*lease)


def child(u,d):
    t = read(d/'START.json')
    require(d.parent==RAW and d.name==t['review']['attempt'] and t['card']==u and is_same_live_process(t['native']) and
            t['reservation_sha256']==filehash(d/'RESERVATION.json'),'Invalid start')
    require(any(p.name==t['slot'] and read(p)['attempt_root']==str(d) and read(p)['native']==t['native']
                for p in q.R.lease_paths()),'No lease')
    q.apply_profile()
    proc = psutil.Process()
    freeze(d/'PROFILE.json',dict(native=native_identity(),cpus=proc.cpu_affinity(),priority=int(proc.nice()),at=now()))
    require(os.environ['CUDA_VISIBLE_DEVICES']=='' and os.environ['OMP_NUM_THREADS']=='1','Device profile')
    from threadpoolctl import threadpool_limits,threadpool_info
    os.environ.update(HF_HUB_OFFLINE='1',TRANSFORMERS_OFFLINE='1',TOKENIZERS_PARALLELISM='false')
    validate(t['review'])
    with threadpool_limits(limits=1):
        op = operator(u)
        token = t['review']['hash']
        result = op.assemble(u,d,token)
        require(result==op.assemble(u,d,token,replay=True),'Checkpoint replay mismatch')
        pools = [(p['internal_api'],p['num_threads']) for p in threadpool_info()]
        require(all(n==1 for _,n in pools),'Numerical threads')
        freeze(d/'THREADS.json',dict(pools=pools))
    require(result['sample'] and result['rows'] and result['limit'],'Incomplete')
    digest(result)
    freeze(d/'RESULT.json',result)
    require(read(d/'RESULT.json')==result,'Result serialization')
    freeze(d/'CHECKS.json',dict(replayed=True,files={p.name:filehash(p) for p in d.glob('cell-*.json')}))

def dispatch(item):
    u = item['unit']
    d = RAW/item['attempt']
    with claim(item,d):
        reason = None
        try:
            cmd = [sys.executable,'-B','-m','tools.week16_block','--child',u,d.name]
            with q.K.measured_child(d,'execute',cmd) as p:
                me = native_identity(p.pid)
                freeze(d/'CHILD.json',dict(native=me,at=now()))
                while p.poll() is None:
                    floor()
                    require(not q.stopped() and not (STATE/'STOP').exists(),'Operator stop')
                    cpu = q.K.job_cpu(p)
                    if cpu>10*UNITS[u][3] and not (d/'FORECAST.json').exists():
                        freeze(d/'FORECAST.json',dict(at=now(),cpu=cpu,forecast=UNITS[u][3]))
                    atomic(d/'PROGRESS.json',dict(native=me,at=now(),cpu_seconds=cpu))
                    time.sleep(1)
                require(p.poll()==0,'Measured child exit '+str(p.poll()))
            floor()
            require(sum(p.stat().st_size for p in d.iterdir() if p.is_file())<2**30,'Output size')
            checks = read(d/'CHECKS.json')
            require(checks['replayed'] and checks['files'] and all(filehash(d/k)==h for k,h in checks['files'].items()),
                    'Invalid checkpoints')
            digest(read(d/'RESULT.json'))
        except Exception as exc:
            reason = str(exc)
        usage = read(d/'EXECUTE_JOB_USAGE.json')
        cost = usage['cpu_seconds']
        require(math.isfinite(cost) and cost>=0,'Missing accounting')
        freeze(d/'COST.json',dict(cpu_seconds=cost,at=now(),usage_sha256=filehash(d/'EXECUTE_JOB_USAGE.json'),
                                   reservation_sha256=filehash(d/'RESERVATION.json')))
        terminal = dict(unit=u,at=now(),review=item['hash'],cost_sha256=filehash(d/'COST.json'))
        if reason is not None:
            freeze(d/'FAILED.json',dict(**terminal,reason=reason))
            return 'failed'
        freeze(d/'COMPLETE.json',dict(**terminal,verified=True,result_sha256=filehash(d/'RESULT.json'),
                                      checks_sha256=filehash(d/'CHECKS.json')))
        return 'complete'


def arm(names):
    require(len(set(names))==len(names) and names,'Select unique units')
    q.apply_profile()
    os.environ.update(OPENBLAS_NUM_THREADS='1',MKL_NUM_THREADS='1',NUMEXPR_NUM_THREADS='1',
                      OMP_NUM_THREADS='1',CUDA_VISIBLE_DEVICES='')
    items = [review(u) for u in names]
    with q.K.admission_lock(q.R.OLD_SLOTS):
        require(not q.stopped() and not (STATE/'STOP').exists(),'Operator stop')
        require(not any((RAW/i['attempt']).exists() for i in items),'Attempt already exists')
        b = STATE/'blocks'/str(time.time_ns())
        freeze(b/'PLAN.json',dict(at=now(),items=items,planned=q.width(),design=filehash(REG),parent=HEAD))
        for it in items:
            d = RAW/it['attempt']
            d.mkdir(parents=True,exist_ok=False)
            freeze(d/'RESERVATION.json',dict(unit=it['unit'],campaign='W16',block=b.name,review=it,
                    at=now(),stage='queue',threads=1,cap=None,deadline=None))
        watch_paths(b,items)
    owner = native_identity()
    print('Admitted',b.name,owner['pid'],flush=True)
    states = dict.fromkeys(names,'ready')
    def update():
        atomic(b/'STATUS.json',dict(native=owner,at=now(),states=states))
    update()
    with ThreadPoolExecutor(max_workers=q.width()) as pool:
        futures = {pool.submit(dispatch,it):it for it in items}
        while futures:
            for future,it in list(futures.items()):
                u = it['unit']
                if future.done():
                    try:
                        states[u] = future.result()
                    except Exception as exc:
                        states[u] = 'held'
                        freeze(b/(u+'-hold.json'),dict(reason=str(exc),at=now()))
                    del futures[future]
                elif (RAW/it['attempt']/'START.json').exists():
                    states[u] = 'running'
            update()
            if futures:
                time.sleep(2)
    freeze(b/'BLOCK_DONE.json',dict(block=b.name,states=states,at=now(),plan=filehash(b/'PLAN.json')))
    print(states,flush=True)


def main():
    parser = argparse.ArgumentParser()
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument('--arm-reviewed',nargs='+',choices=UNITS)
    group.add_argument('--verify',nargs='+',choices=UNITS)
    group.add_argument('--child',nargs=2)
    args = parser.parse_args()
    if args.child:
        return child(args.child[0],RAW/args.child[1])
    if args.verify:
        for u in args.verify:
            spec = review(u)
            validate(spec)
            print(u,spec['hash'],flush=True)
    else:
        arm(args.arm_reviewed)


if __name__=='__main__':
    try:
        main()
    finally:
        if '--child' not in sys.argv:
            freeze(STATE/'overhead'/(str(time.time_ns())+'.json'),dict(at=now(),cpu_seconds=time.process_time(),kind='supervision or verification'))
