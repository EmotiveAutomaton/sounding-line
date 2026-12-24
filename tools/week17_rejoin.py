"""Review and run only the DERIVE-2 reduction, then recheck prior pair approvals.
DESIGN CHECK (2026-12-24)
Lessons read: LESSONS sections 2 to 5 and CONTROLS sections 1 and 6.
Gates, null/alternative/direction: partial banks can hide false positive calls
under the null or falsely depress recovery under the alternative. Verify full
coverage before reduction. Retain all held comparisons.
Verdict bands per arm, exhaustive: invalid input holds the join. A verified
join admits only the previous routes that also pass their own gates.
"""
import os
from pathlib import Path
import sys
import time
from runners.stage14.common import REPO,read,freeze,filehash,now,atomic
from runners.drive.cards.week15 import require,digest
from runners.drive.cards import week17_rejoin as op,week17 as w
from runners.stage9.process_identity import native_identity,is_same_live_process
from tools import week17_restore as r
from tools import week17_block as b

OLD_BLOCK = w.STATE/'blocks'/'1798115521775780200'


def register():
    b.UNITS[op.UNIT] = ('rejoin',list(w.BINDS),3,60)
    # The metered child must select this reduction-only module too.
    r.CMD = [sys.executable,'-B','-m','tools.week17_rejoin']


def verify():
    failed = read(OLD_BLOCK/'BLOCK_DONE.json')
    require(failed['plan']==filehash(OLD_BLOCK/'PLAN.json') and failed['states']==dict(
        {u:'complete' for u in op.PARTS},**{op.UNIT:'held'}) and (OLD_BLOCK/'JOIN-hold.json').exists()
        and not is_same_live_process(read(OLD_BLOCK/'PLAN.json')['owner']), 'Review first block')
    require(not any(w.RAW.glob(op.UNIT+'-repair*')), 'A join was already reserved')
    require(sum(len(v['tests']) for _,v,_ in op.collect())==12000, 'Incomplete bank')
    item = b.review(op.UNIT)
    proof = b.validate(item)
    require(proof['attempt']==op.UNIT+'-repair1' and proof['pins'][str(Path(__file__).resolve())]==
            filehash(Path(__file__)), 'Unexpected review')
    return item


def join(approved):
    item = verify()
    require(item['hash']==approved,'Approval changed')
    folder = w.STATE/'blocks'/str(time.time_ns())
    owner = native_identity()
    freeze(folder/'PLAN.json',dict(at=now(),items=[item],planned=b.q.width(),approval=approved,
           design=filehash(w.DESIGN/'DERIVE_JOIN.md'),owner=owner,handoff=w.poll(),
           join=op.UNIT,previous=filehash(OLD_BLOCK/'BLOCK_DONE.json')))
    r.reserve(folder,[item])
    states = {op.UNIT:'ready'}
    atomic(folder/'STATUS.json',dict(native=owner,at=now(),states=states))
    try:
        states[op.UNIT] = 'complete' if r.execute(item) else 'failed'
        if states[op.UNIT]=='complete':
            op.terminal(op.UNIT)
    except Exception as exc:
        states[op.UNIT] = 'held'
        freeze(folder/'JOIN-hold.json',dict(at=now(),reason=str(exc)))
        raise
    finally:
        freeze(folder/'BLOCK_DONE.json',dict(block=folder.name,states=states,at=now(),
               plan=filehash(folder/'PLAN.json')))
    require(states[op.UNIT]=='complete','Join failed')
    from runners.drive.cards import week17_gate as gate
    require(set(w.LEADS)<=set(gate.barrier()),'Missing leads')
    print('Verified complete bank and six control decisions',folder.name,flush=True)


def admit(code):
    from tools import week17_restore_pairs as prior
    from runners.drive.cards import week17_gate as gate
    d = op.terminal(op.UNIT)
    folder = w.STATE/'blocks'/read(d/'RESERVATION.json')['block']
    done = read(folder/'BLOCK_DONE.json')
    require(done['states']=={op.UNIT:'complete'} and done['plan']==filehash(folder/'PLAN.json')
            and read(folder/'PLAN.json')['previous']==filehash(OLD_BLOCK/'BLOCK_DONE.json'),'Unverified join')
    driver,v = prior.check(code)
    key = v['keys'][0]
    old = read(prior.ROOT/(code+'-restart-hold.json'))
    require(old['block']==OLD_BLOCK.name and old['reason']=='Incomplete continuation'
            and not is_same_live_process(old['native']) and old['keys']==v['keys'], 'Check old supervisor')
    held = key in ('PERSON-1','WASH-1')
    require(gate.barrier()[key]['passed']==(not held), 'Changed gate')
    sys.path.insert(0,str(REPO/'tools'))
    import codex_watch as wt
    from codex_common import atomic_json
    require(wt.status()['owner']==v['owner'],'Wrong owner')
    live,hold,exitfile=[prior.ROOT/(code+'-joined-'+s+'.json') for s in ('live','hold','exit')]
    meta = dict(native=native_identity(),keys=v['keys'],approval=code,monitor=filehash(Path(__file__)),
                block=folder.name,hold_only=held)
    with b.q.K.admission_lock(b.q.R.OLD_SLOTS):
        require(not any(p.exists() for p in [live,hold,exitfile]) and b.q.width()==5
                and not b.q.stopped() and not (w.STATE/'STOP').exists(),'Gear or duplicate')
        for path in prior.ROOT.glob('*-live.json'):
            rec = prior.stable(path)
            if set(rec['keys']) & set(v['keys']):
                require(not is_same_live_process(rec['native']), 'Already monitored')
        cfg=read(wt.STATE/'watch.json')
        for field in ('paths','urgent_paths'):
            cfg[field]=sorted(set(cfg[field])|{hold.relative_to(REPO).as_posix()})
        atomic_json(wt.STATE/'watch.json',cfg)
        freeze(live,dict(meta,at=now(),pending=[]))
    try:
        states = driver.admit(v) if held else driver.start(v,code)
        freeze(exitfile,dict(meta,at=now(),states=states))
    except Exception as exc:
        freeze(hold,dict(meta,at=now(),reason=str(exc)))
        raise


if __name__=='__main__':
    try:
        b.q.apply_profile()
        os.environ.update(OPENBLAS_NUM_THREADS='1',MKL_NUM_THREADS='1',NUMEXPR_NUM_THREADS='1',
                          OMP_NUM_THREADS='1',CUDA_VISIBLE_DEVICES='')
        mode = sys.argv[1]
        if mode=='--admit':
            admit(sys.argv[2])
        else:
            register()
            if mode=='--verify':
                print(verify()['hash'])
            elif mode=='--join':
                join(sys.argv[2])
            elif mode=='--child':
                unit,name = sys.argv[2:]
                require(unit==op.UNIT and name==unit+'-repair1','Unknown reduction')
                b.child(unit,w.RAW/name)
            else:
                raise ValueError('Unknown mode')
    finally:
        if '--child' not in sys.argv:
            freeze(w.STATE/'overhead'/(str(time.time_ns())+'.json'),
                   dict(at=now(),kind='reduction or pair supervision',cpu_seconds=time.process_time()))
