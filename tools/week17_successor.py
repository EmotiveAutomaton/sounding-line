"""Dependency gate for individually reviewed week 17 simulation blocks."""
from pathlib import Path
import time
import argparse

from tools import week17_block as b
from runners.stage14.common import now,read,filehash,freeze,atomic
from runners.drive.cards import week17 as w
from runners.drive.cards.week15 import require
from runners.stage9.process_identity import native_identity,is_same_live_process


def known(u):
    require(u.removeprefix('W17-') in w.CALS,'Only stage two')
    op=b.operator(u)
    files=[Path(x.__file__) for x in [w,op,b,b.q]]+[Path(__file__),w.PREFLIGHT,w.SHEET,w.DESIGN/'DESIGN.md',
           w.STATE/'T0.json',*op.inputs(u)]
    return dict(fixture=op.fixture(u),files={str(p.resolve()):filehash(p) for p in files})


def plan(names):
    require(len(names)==len(set(names)) and all(not (w.RAW/u).exists() for u in names),'Duplicate unit')
    return dict(units=names,review={u:known(u) for u in names},requires=w.BINDS)


def execute(path):
    data=read(path)
    require(path.parent==w.STATE/'successors' and path.name==b.digest(data)+'.json','Bad pre-review')
    key=path.stem
    work=path.parent/(key+'-progress.json')
    ident=native_identity()
    anchor=read(w.STATE/'T0.json')['owner']
    require(not work.exists(),'Already scheduled')
    try:
        while True:
            require(not b.q.stopped() and not (w.STATE/'STOP').exists(),'Operator stop')
            pending=[]
            for k in w.BINDS:
                d=w.RAW/('W17-'+k)
                if (d/'COMPLETE.json').exists():
                    w.completed(k)
                else:
                    require(not (d/'FAILED.json').exists(),'Failed prerequisite '+k)
                    block=read(d/'RESERVATION.json')['block']
                    status=read(w.STATE/'blocks'/block/'STATUS.json')
                    require(status['states']['W17-'+k] in ('ready','running') and is_same_live_process(status['native']),
                            'No live supervisor for '+k)
                    pending.append(k)
            atomic(work,dict(native=ident,at=now(),owner=anchor,pending=pending,units=data['units']))
            if not pending:
                break
            time.sleep(8)
        require(plan(data['units'])==data,'Changed source before admission')
        require(b.q.width()==5,'Reconcile live gear')
        b.arm(data['units'])
        freeze(path.parent/(key+'-exit.json'),dict(at=now(),native=ident))
    except Exception as exc:
        freeze(path.parent/(key+'-hold.json'),dict(at=now(),native=ident,reason=str(exc)))
        raise
    finally:
        freeze(w.STATE/'overhead'/(str(time.time_ns())+'.json'),dict(at=now(),cpu_seconds=time.process_time(),
               kind='stage two gate and supervisor'))


def main():
    ap=argparse.ArgumentParser()
    group=ap.add_mutually_exclusive_group(required=True)
    group.add_argument('--precheck',nargs='+')
    group.add_argument('--run')
    args=ap.parse_args()
    b.q.apply_profile()
    for key in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS','OMP_NUM_THREADS'):
        b.os.environ[key]='1'
    b.os.environ['CUDA_VISIBLE_DEVICES']=''
    if args.precheck:
        data=plan(args.precheck)
        rel=b.digest(data)+'.json'
        freeze(w.STATE/'successors'/rel,data)
        print(rel)
        freeze(w.STATE/'overhead'/(str(time.time_ns())+'.json'),dict(at=now(),cpu_seconds=time.process_time(),
               kind='stage two fixture and pinning'))
    else:
        execute(w.STATE/'successors'/args.run)


if __name__=='__main__':
    main()
