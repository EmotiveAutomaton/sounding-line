"""Restore the five existing prerequisite monitors after workstation restart.

Each approval remains immutable. No lead dispatch through this wrapper until
the continuation and all sixteen calibration receipts have been validated.
"""
import os
from pathlib import Path
import sys
import time
from runners.drive.cards import week17 as w, week17_restore as repair
from runners.drive.cards.week15 import require, digest
from runners.stage14.common import read, now, REPO, filehash, atomic, freeze
from runners.stage9.process_identity import native_identity, is_same_live_process
from tools import week17_block as block

ROOT = w.STATE/'stage3'
q = block.q


def stable(path):
    for delay in range(1,8):
        try:
            return read(path)
        except PermissionError:
            if delay==7:
                raise
            time.sleep(.15*delay)


def waiting(folder):
    plan = read(folder/'PLAN.json')
    require(plan.get('join')==repair.UNIT and plan['approval']==digest(
        read(repair.ROOT/(plan['approval']+'.json'))), 'Unexpected recovery plan')
    done = folder/'BLOCK_DONE.json'
    if not done.exists():
        state = stable(folder/'STATUS.json')
        require(state['native']==plan['owner'] and (is_same_live_process(plan['owner']) or done.exists()),
                'Lost continuation supervisor')
        require(set(state['states'].values())<={'running','ready','complete'}, 'Continuation needs review')
        return True
    receipt = read(done)
    require(receipt['block']==folder.name and receipt['plan']==filehash(folder/'PLAN.json')
            and receipt['states'].get(repair.UNIT)=='complete'
            and set(receipt['states'].values())=={'complete'}, 'Incomplete continuation')
    require(repair.terminal(repair.UNIT)==w.completed('DERIVE-2-cal'), 'Unverified continuation')
    return False

def check(code):
    require(len(code)==64 and all(x in '0123456789abcdef' for x in code),'Unknown review')
    v = read(ROOT/(code+'.json'))
    key = v['keys'][0]
    old = read(ROOT/(code+'-live.json'))
    require(v['keys']==old['keys']==[key,'CHECK17-'+key] and v['prerequisites']==w.CALS and
            digest(v)==code and v['owner']==read(w.STATE/'T0.json')['owner'] and
            not is_same_live_process(old['native']) and not any(ROOT.glob(code+'*-exit.json')),
            'Inspect prior approvals or live process')
    if key=='DERIVE-1':
        from tools import week17_stage3 as driver
        current = driver.cohort(v['keys'])
    elif key in {'NONFUNG-1','SOCIAL-2'}:
        from tools import week17_pairs as driver
        current = driver.cohort(v['keys'])
    elif key=='PERSON-1':
        from tools import week17_forward as driver
        current = driver.check(key)
    elif key=='WASH-1':
        from tools import week17_refusals as driver
        current = driver.snapshot()
    else:
        raise ValueError('Pair outside this restoration')
    require(current==v, 'Prospective review changed')
    return driver,v


def resume(code,folder):
    driver,v = check(code)
    key = v['keys'][0]
    prefix = ROOT/(code+'-restart-')
    live,fail,done = [Path(str(prefix)+suffix+'.json') for suffix in ('live','hold','exit')]
    native = native_identity()
    sys.path.insert(0,str(REPO/'tools'))
    import codex_watch as wt
    from codex_common import atomic_json
    require(wt.status()['owner']==v['owner'],'Wrong watcher')
    with q.K.admission_lock(q.R.OLD_SLOTS):
        require(not any(p.exists() for p in [live,fail,done]), 'Check earlier restoration')
        for path in ROOT.glob('*-live.json'):
            other = stable(path)
            if set(v['keys']).intersection(other['keys']):
                require(not is_same_live_process(other['native']), 'Active dispatcher')
        require(q.width()==5 and not q.stopped() and not (w.STATE/'STOP').exists() and
                not any((w.RAW/('W17-'+k)).exists() for k in v['keys']), 'Reservation or gear')
        cfg = read(wt.STATE/'watch.json')
        for field in ('paths','urgent_paths'):
            cfg[field]=sorted(set(cfg[field])|{fail.relative_to(REPO).as_posix()})
        atomic_json(wt.STATE/'watch.json',cfg)
        meta = dict(native=native,keys=v['keys'],approval=code,monitor=filehash(Path(__file__)),
                    block=folder.name,hold_only=key in ('WASH-1','PERSON-1'),incident=repair.INCIDENT)
        freeze(live,dict(meta,at=now(),pending=['DERIVE-2-cal']))
    try:
        while waiting(folder):
            require(q.width()==5 and not q.stopped() and not (w.STATE/'STOP').exists(),'Operator hold')
            atomic(live,dict(meta,at=now(),pending=['DERIVE-2-cal']))
            time.sleep(20)
        from runners.drive.cards import week17_gate as gate
        require(meta['monitor']==filehash(Path(__file__)) and check(code)[1]==v, 'Monitor changed')
        require(gate.barrier()[key]['passed']==(not meta['hold_only']), 'Control route changed')
        atomic(live,dict(meta,at=now(),pending=[]))
        states = driver.admit(v) if meta['hold_only'] else driver.start(v,code)
        freeze(done,dict(meta,at=now(),states=states))
    except Exception as exc:
        freeze(fail,dict(meta,at=now(),reason=str(exc)))
        raise


if __name__=='__main__':
    try:
        q.apply_profile()
        os.environ.update(OPENBLAS_NUM_THREADS='1',MKL_NUM_THREADS='1',NUMEXPR_NUM_THREADS='1',
                          OMP_NUM_THREADS='1',CUDA_VISIBLE_DEVICES='')
        mode,code,identifier = sys.argv[1:]
        require(identifier.isdigit(),'Block identifier')
        folder = w.STATE/'blocks'/identifier
        if mode=='--verify':
            print(check(code)[1]['keys'],waiting(folder),flush=True)
        elif mode=='--after':
            resume(code,folder)
        else:
            raise ValueError('Require --verify or --after')
    finally:
        freeze(w.STATE/'overhead'/(str(time.time_ns())+'.json'),
               dict(at=now(),kind='prospective monitor restart',cpu_seconds=time.process_time()))
