"""Advance only the approved Seamless block through measurement and prediction.
No wake, timed loop, worker slot or outcome read while waiting.
"""
from pathlib import Path
import argparse
import time
import os
import psutil
from tools import week17_dyad_slots as slots
from runners.stage14.common import now,read,freeze,filehash
from runners.stage9.process_identity import is_same_live_process,native_identity
from runners.drive.cards.week15 import require,digest

w=slots.w


def live_gear():
    require(slots.q.width()==5 and not slots.q.stopped() and not (w.STATE/'STOP').exists(),'Changed gear')


def prepare(block):
    live_gear()
    require(block.isdigit(),'Invalid block')
    m=slots.register('dyad_clock')
    f=slots.register('dyad_forecast')
    c=slots.register('dyad_control')
    root=w.STATE/'blocks'/block
    plan=read(root/'PLAN.json')
    require(plan['approval']==digest(plan['items']) and
            [v['unit'] for v in plan['items']]==c.UNITS,'Control plan')
    for item in plan['items']:
        require(read(w.RAW/item['unit']/'RESERVATION.json')['review']==item,'Control owner')
        slots.b.validate(item)
    for code in c.PARENTS:
        c.gate.authenticated(code)
    require(not any((w.RAW/k).exists() for k in m.UNITS+f.UNITS),'Already admitted')
    files=m.sources()+[Path(x.__file__) for x in (m,f,slots,slots.b,slots.q,w)]
    files+=[w.SHEET,w.PREFLIGHT,w.STATE/'T0.json']
    return dict(block=block,original=filehash(root/'PLAN.json'),gear=2,threads=1,
                pins={str(p.resolve()):filehash(p) for p in files},
                runs={u:op.fixture(u) for op in (m,f) for u in op.UNITS})


def complete(folder,op):
    status=read(folder/'BLOCK_DONE.json')
    plan=read(folder/'PLAN.json')
    require(status['block']==folder.name and status['plan']==filehash(folder/'PLAN.json')
            and status['states']==dict.fromkeys(op.UNITS,'complete')
            and plan['approval']==digest(plan['items']) and
            [item['unit'] for item in plan['items']]==op.UNITS,'Dependency held')
    for item in plan['items']:
        u=item['unit']
        d=w.RAW/u
        r=read(d/'RESERVATION.json')
        require(r['block']==folder.name and r['review']==item and r['threads']==1
                and read(d/'COMPLETE.json')['review']==item['hash'],'Run changed')
        slots.b.validate(item)
    return filehash(folder/'BLOCK_DONE.json')


def run(key,root):
    info=read(root/'PLAN.json')
    require(digest(info)==key and prepare(info['block'])==info,'Review changed')
    folder=w.STATE/'blocks'/info['block']
    owner=read(folder/'PLAN.json')['owner']
    freeze(root/'WAITING.json',dict(at=now(),review=key,dependency=info['block'],
                                   native=native_identity(),cpu_workers=0))
    if not (folder/'BLOCK_DONE.json').exists() and is_same_live_process(owner):
        try:
            worker=psutil.Process(owner['pid'])
            if is_same_live_process(owner):
                worker.wait()
        except psutil.NoSuchProcess:
            pass
    require(prepare(info['block'])==info,'Changed during wait')
    previous=slots.register('dyad_control')
    for module in ('dyad_clock','dyad_forecast'):
        live_gear()
        proof=complete(folder,previous)
        require(all(filehash(Path(p))==h for p,h in info['pins'].items()),'Changed source')
        op=slots.register(module)
        decision=op.ready()
        freeze(root/(module+'-eligible.json'),dict(at=now(),review=key,
               previous=folder.name,terminal=proof,selection=digest(decision)))
        folder=slots.admit(module)
        previous=op
    freeze(root/'DONE.json',dict(at=now(),review=key,block=folder.name,
               final=complete(folder,previous)))


if __name__=='__main__':
    arg=argparse.ArgumentParser()
    arg.add_argument('--after',required=True)
    key=arg.parse_args().after
    require(len(key)==64 and all(x in '0123456789abcdef' for x in key),'Key')
    root=w.STATE/'successors'/key
    try:
        slots.q.apply_profile()
        os.environ.update(OMP_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1',MKL_NUM_THREADS='1',
                          NUMEXPR_NUM_THREADS='1',CUDA_VISIBLE_DEVICES='')
        run(key,root)
    except Exception as err:
        freeze(root/'HOLD.json',dict(at=now(),review=key,issue=type(err).__name__))
        raise
    finally:
        freeze(w.STATE/'overhead'/(str(time.time_ns())+'.json'),
               dict(at=now(),kind='Paired successor verification and admission',cpu_seconds=time.process_time()))
