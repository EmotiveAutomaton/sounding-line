"""Launch the three PERSON shape partitions and their reduction on the Week 17 CPU pool.
DESIGN CHECK (2026-12-23)
Lessons read: LESSONS sections 2 to 5 and CONTROLS sections 1 and 6.
Gates, null/alternative/direction: partial banks can hide false positive calls
under the null or falsely depress recovery under the alternative. Verify full
coverage against the original frozen allocation before summarizing.
Verdict bands per arm, exhaustive: hold broken inputs, preserve failed attempts,
and accept a complete bank for independent review only.
"""
import argparse
import math
import os
from pathlib import Path
import subprocess
import sys
import time
from runners.drive.cards import week17_shape as op, week17 as w
from runners.drive.cards.week15 import digest, require
from runners.stage14.common import REPO, atomic, filehash, freeze, now, read
from runners.stage9.process_identity import native_identity, is_same_live_process
from tools import week17_block as block

q = block.q
ALL = [*op.PARTS, op.UNIT]
CMD = [sys.executable, '-B', '-m', 'tools.week17_shape']


def register():
    # Interpreter-local registrations, separate from the live base workers.
    for u in ALL:
        block.UNITS[u] = ('shape', list(w.BINDS), .625, 7200 if u in op.PARTS else 30)


def approve():
    passed = dict(implementation=filehash(op.__file__), design=filehash(op.SPEC),
                  layout=filehash(op.LAYOUT), tests=filehash(REPO/'tests/test_week17_shape.py'), passed=4)
    proof = op.ROOT/('test-'+digest(passed)+'.json')
    require(read(proof)==passed, 'Requalify exact sources')
    op.validate_distribution(read(op.LAYOUT))
    require(read(op.LAYOUT)['operator']==passed['implementation'], 'Rebuild layout')
    items = []
    for u in op.PARTS:
        if any(p.name==u or p.name.removeprefix(u+'-repair').isdigit()
               for p in w.RAW.glob(u+'*') if (p/'COMPLETE.json').is_file()):
            op.terminal(u)
            continue
        item = block.review(u)
        block.validate(item)
        items.append(item)
    require(not any(w.RAW.glob(op.UNIT+'/COMPLETE.json')), 'Already reduced')
    plan = dict(items=items,design=filehash(op.SPEC),launcher=filehash(Path(__file__)),
                fixture=filehash(proof),terminal=op.UNIT,owner=read(w.STATE/'T0.json')['owner'],
                units=ALL,threads=1,cap=None,deadline=None,stop_ladder=None,gear=2)
    key = digest(plan)
    freeze(op.ROOT/(key+'.json'),plan)
    print('Qualified',key, [i['attempt'] for i in items],flush=True)
    return key


def reserve(folder,items):
    with q.K.admission_lock(q.R.OLD_SLOTS):
        require(not q.stopped() and not (w.STATE/'STOP').exists() and q.width()==5, 'Check gear or hold')
        require(not any((w.RAW/i['attempt']).exists() for i in items), 'Duplicate attempt')
        block.watch_paths(folder,items)
        for item in items:
            path = w.RAW/item['attempt']
            path.mkdir(exist_ok=False)
            freeze(path/'RESERVATION.json',dict(unit=item['unit'],campaign='W17',block=folder.name,
                   review=item,at=now(),stage='queue',threads=1,cap=None,deadline=None))


def execute(item):
    u = item['unit']
    d = w.RAW/item['attempt']
    with block.claim(item,d):
        issue = None
        try:
            with q.K.measured_child(d,'execute',CMD+['--child',u,d.name]) as child:
                ident = native_identity(child.pid)
                freeze(d/'CHILD.json',dict(native=ident,at=now()))
                while child.poll() is None:
                    block.floor()
                    require(not q.stopped() and not (w.STATE/'STOP').exists(),'Operator stop')
                    cpu = q.K.job_cpu(child)
                    if cpu>10*block.UNITS[u][3] and not (d/'FORECAST.json').exists():
                        freeze(d/'FORECAST.json',dict(at=now(),cpu=cpu,forecast=block.UNITS[u][3]))
                    atomic(d/'PROGRESS.json',dict(native=ident,at=now(),cpu_seconds=cpu))
                    time.sleep(1)
                require(child.poll()==0, 'Native child exit '+str(child.poll()))
            block.floor()
            checks = read(d/'CHECKS.json')
            require(checks['replayed'] and checks['files'] and
                    checks['files']=={p.name:filehash(p) for p in d.glob('cell-*.json')},'Checkpoints')
            require(sum(p.stat().st_size for p in d.iterdir() if p.is_file())<2**30,'Output size')
            block.validate(item)
            require(read(d/'RESULT.json')['sample']==(1000 if u==op.UNIT else len(op.schedule(op.PARTS.index(u)))),
                    'Panel total')
        except Exception as e:
            issue = str(e)
        usage = read(d/'EXECUTE_JOB_USAGE.json')
        cpu = usage['cpu_seconds']
        require(math.isfinite(cpu) and cpu>=0, 'Charge')
        freeze(d/'COST.json',dict(cpu_seconds=cpu,at=now(),usage_sha256=filehash(d/'EXECUTE_JOB_USAGE.json'),
                                  reservation_sha256=filehash(d/'RESERVATION.json')))
        term = dict(unit=u,at=now(),review=item['hash'],cost_sha256=filehash(d/'COST.json'))
        if issue is not None:
            freeze(d/'FAILED.json',dict(term,reason=issue))
            return False
        freeze(d/'COMPLETE.json',dict(term,verified=True,result_sha256=filehash(d/'RESULT.json'),
                                      checks_sha256=filehash(d/'CHECKS.json')))
        return True


def manage(folder,items,states,owner):
    # Separate supervisor trees so memory accounting sees each child exactly once.
    jobs = {}
    def update():
        atomic(folder/'STATUS.json',dict(native=owner,at=now(),states=states))
    update()
    for item in items:
        u = item['unit']
        try:
            with (folder/(u+'.log')).open('xb') as log:
                jobs[u] = (subprocess.Popen(CMD+['--worker',folder.name,item['attempt']],cwd=REPO,
                    stdout=log,stderr=subprocess.STDOUT,stdin=subprocess.DEVNULL,
                    creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0)),w.RAW/item['attempt'])
        except OSError as e:
            states[u] = 'held'
            freeze(folder/(u+'-hold.json'),dict(at=now(),reason=str(e)))
    while jobs:
        for u,(proc,d) in list(jobs.items()):
            if proc.poll() is None:
                if (d/'START.json').exists():
                    states[u] = 'running'
                continue
            if proc.returncode==0 and (d/'COMPLETE.json').exists():
                states[u] = 'complete'
            elif (d/'FAILED.json').exists():
                states[u] = 'failed'
            else:
                states[u] = 'held'
                freeze(folder/(u+'-hold.json'),dict(at=now(),code=proc.returncode))
            del jobs[u]
        update()
        if jobs:
            time.sleep(3)


def launch(approval):
    require(approve()==approval and q.width()==5,'Different plan or gear')
    plan = read(op.ROOT/(approval+'.json'))
    owner = native_identity()
    folder = w.STATE/'blocks'/str(time.time_ns())
    items = plan['items']
    freeze(folder/'PLAN.json', dict(at=now(),items=items,planned=q.width(),approval=approval,
           design=filehash(op.SPEC),owner=owner,handoff=w.poll(),join=op.UNIT))
    reserve(folder,items)
    states = {i['unit']:'ready' for i in items}
    print('Admitted',folder.name,owner['pid'],flush=True)
    try:
        manage(folder,items,states,owner)
        if all(x=='complete' for x in states.values()):
            for u in op.PARTS:
                op.terminal(u)
            item = block.review(op.UNIT)
            proof = block.validate(item)
            require(proof['pins'][str(Path(__file__).resolve())]==plan['launcher'] and
                    proof['pins'][str(op.SPEC.resolve())]==plan['design'],'Reducer drift')
            freeze(folder/'JOIN.json',item)
            reserve(folder,[item])
            states[op.UNIT] = 'ready'
            manage(folder,[item],states,owner)
    except Exception as e:
        states[op.UNIT]='held'
        freeze(folder/'JOIN-hold.json',dict(at=now(),reason=str(e)))
        raise
    finally:
        freeze(folder/'BLOCK_DONE.json',dict(block=folder.name,states=states,at=now(),
               plan=filehash(folder/'PLAN.json')))


def main():
    parser = argparse.ArgumentParser()
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument('--verify',action='store_true')
    group.add_argument('--arm')
    group.add_argument('--worker',nargs=2)
    group.add_argument('--child',nargs=2)
    a = parser.parse_args()
    q.apply_profile()
    os.environ.update(OPENBLAS_NUM_THREADS='1',MKL_NUM_THREADS='1',NUMEXPR_NUM_THREADS='1',
                      OMP_NUM_THREADS='1',CUDA_VISIBLE_DEVICES='')
    register()
    if a.child:
        u,name = a.child
        require(u in ALL and Path(name).name==name,'Unknown child')
        return block.child(u,w.RAW/name)
    if a.worker:
        identifier,name = a.worker
        require(identifier.isdigit() and Path(name).name==name,'Invalid worker')
        folder = w.STATE/'blocks'/identifier
        plan = read(folder/'PLAN.json')
        res = read(w.RAW/name/'RESERVATION.json')
        item = res['review']
        require(is_same_live_process(plan['owner']) and res['block']==identifier and
                item['attempt']==name and item['unit'] in ALL and
                (item==read(folder/'JOIN.json') if item['unit']==op.UNIT else item in plan['items']),
                'Unowned job')
        if not execute(item):
            raise SystemExit(1)
    elif a.verify:
        approve()
    else:
        launch(a.arm)


if __name__=='__main__':
    try:
        main()
    finally:
        if '--child' not in sys.argv:
            freeze(w.STATE/'overhead'/(str(time.time_ns())+'.json'),
                   dict(at=now(),kind='shape verification or supervision',cpu_seconds=time.process_time()))
