"""Resume a failed prospective diary monitor. Keep the old receipt and the live dispatcher intact."""
import os
import sys
import time
from pathlib import Path

from tools import week17_pairs as pairs
from runners.drive.cards.week15 import require, digest
from runners.stage14.common import read, freeze, atomic, now, filehash, REPO
from runners.stage9.process_identity import native_identity, is_same_live_process


def verified_plan(code):
    require(len(code)==64 and all(c in '0123456789abcdef' for c in code),'Invalid approval')
    root=pairs.PLANROOT
    v=read(root/(code+'.json'))
    hold=read(root/(code+'-hold.json'))
    old=read(root/(code+'-live.json'))
    require(digest(v)==code and v['keys']==old['keys']==['NONFUNG-1','CHECK17-NONFUNG-1']
            and v['prerequisites']==pairs.w.CALS and old['native']==hold['native']
            and not is_same_live_process(old['native']) and not (root/(code+'-exit.json')).exists(),
            'Missing original disposition or process still live')
    require('Permission denied' in hold['reason'] and 'STATUS.json' in hold['reason']
            and any(read(pairs.RAW/('W17-'+k)/'RESERVATION.json')['block'] in hold['reason']
                    for k in old['pending']), 'Unexpected reason')
    require(pairs.cohort(v['keys'])==v,'Changed prospective review')
    return v


def waiting(v):
    for count in range(6):
        try:
            return [k for k in v['prerequisites'] if pairs.live(k)]
        except PermissionError as exc:
            p=Path(exc.filename)
            if p.parent.parent!=pairs.STATE/'blocks' or p.name!='STATUS.json' or count==5:
                raise
            time.sleep(0.25*(count+1))


def recover(code):
    v=verified_plan(code)
    key=code+'-retry1'
    root=pairs.PLANROOT
    live=root/(key+'-live.json')
    fail=root/(key+'-hold.json')
    done=root/(key+'-exit.json')
    native=native_identity()
    with pairs.q.K.admission_lock(pairs.q.R.OLD_SLOTS):
        require(not any(p.exists() for p in [live,fail,done]),'Check prior recovery')
        for p in root.glob('*-live.json'):
            record=read(p)
            if is_same_live_process(record['native']):
                require(not set(v['keys']).intersection(record['keys']),'Already scheduled')
        require(pairs.q.width()==5 and not any((pairs.RAW/('W17-'+k)).exists() for k in v['keys']),
                'Gear or reservations changed')
        sys.path.insert(0,str(REPO/'tools'))
        import codex_watch as wt
        from codex_common import atomic_json
        cfg=read(wt.STATE/'watch.json')
        require(wt.status()['owner']==v['owner'],'Wrong owner')
        for field in ('paths','urgent_paths'):
            cfg[field]=sorted(set(cfg[field])|{fail.relative_to(REPO).as_posix()})
        atomic_json(wt.STATE/'watch.json',cfg)
        meta=dict(native=native,keys=v['keys'],approval=code,monitor=filehash(Path(__file__)),
                  previous_hold=filehash(root/(code+'-hold.json')))
        freeze(live,dict(meta,at=now(),pending=v['prerequisites']))
    try:
        while True:
            require(not pairs.q.stopped() and not (pairs.STATE/'STOP').exists(),'Operator hold')
            pending=waiting(v)
            atomic(live,dict(meta,at=now(),pending=pending))
            if not pending:
                break
            time.sleep(20)
        states=pairs.start(v,code)
        freeze(done,dict(meta,at=now(),states=states))
    except Exception as exc:
        freeze(fail,dict(meta,at=now(),reason=str(exc)))
        raise


if __name__=='__main__':
    try:
        pairs.q.apply_profile()
        os.environ.update(OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1',MKL_NUM_THREADS='1',
                          NUMEXPR_NUM_THREADS='1',CUDA_VISIBLE_DEVICES='')
        if sys.argv[1]=='--verify':
            print(waiting(verified_plan(sys.argv[2])))
        elif sys.argv[1]=='--resume':
            recover(sys.argv[2])
        else:
            raise ValueError('Require --verify or --resume')
    finally:
        freeze(pairs.STATE/'overhead'/(str(time.time_ns())+'.json'),
               dict(at=now(),kind='diary monitor recovery',cpu_seconds=time.process_time()))
