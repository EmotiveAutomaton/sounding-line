"""Gear 2 dispatch after the complete R3 reconciliation.
DESIGN CHECK (2026-12-28)
Lessons read: LESSONS sections 2 to 5 and CONTROLS sections 1 and 6.
Gates, null/alternative/direction: under the null unchanged receipts yield the
original paired status. Under the alternative missing charges or a changed
parent can bias selection in either direction. Check the complete R3 inventory,
not a partial exit. Rebuild all five gates before assigning an extension.
Verdict bands per arm, exhaustive: withhold admission on drift. Preserve
rejected controls as refusals. Allow only registered descriptions otherwise.
"""
import argparse
import time
from pathlib import Path

from tools import week17_recover as dispatch, week17_r3 as previous
from runners.drive.cards import week17_r4 as ext
from runners.drive.cards.week15 import digest,require
from runners.stage14.common import atomic,freeze,now,read,filehash
from runners.stage9.process_identity import native_identity

w,q,b,r = previous.w,previous.q,previous.b,previous.r
PRIOR = '0c6e6d83288a6f541777f039eb0bd6821da07d6b24574f2c23d806a20180892f'
JOBS = ['W17-'+k for k in w.EXTRA]+[ext.JOIN]


def configure():
    dispatch.configure()
    require(set(JOBS[:-1])==set(ext.UNITS) and len(JOBS)==6,'R4 roster')
    for u,peak,cpu in zip(JOBS,(10,4,2,4,2,3),(1800,900,1200,900,600,300),strict=True):
        deps = w.EXTRA if u==ext.JOIN else [w.RESERVE[2]]
        b.UNITS[u]=('r4',deps,peak,cpu)


def verified(u):
    d=r.finished(u)
    plan=w.STATE/'blocks'/read(d/'RESERVATION.json')['block']
    block=read(plan/'BLOCK_DONE.json')
    items=read(plan/'PLAN.json')
    require(block['states'][u]=='complete' and block['plan']==filehash(plan/'PLAN.json')
            and items['approval']==digest(items['items']) and
            read(d/'RESERVATION.json')['review'] in items['items'],'Invalid terminal '+u)
    return d


def handoff():
    previous.safe()
    previous.check(dispatch.KEY)
    done=read(dispatch.ROOT/PRIOR/'DONE.json')
    require(done['plan']==PRIOR==digest(read(dispatch.ROOT/(PRIOR+'.json'))),'Wrong R3 recovery')
    top=verified(r.R3)
    require(done['terminal']==filehash(top/'COMPLETE.json'),'Incomplete R3')
    for u in [r.SITE_JOIN,r.R3]:
        d=verified(u)
        require(read(d/'RESULT.json')==r.assemble(u,d,read(d/'COMPLETE.json')['review'],True),
                'Rebuild mismatch')
    proofs=read(top/'cell-proof.json')['data']['parts']
    require(len(proofs)==len(r.ALL)==163 and set(proofs)==set(r.ALL),'R3 roster')
    for u in r.ALL:
        require(filehash(verified(u)/'COMPLETE.json')==proofs[u],'Altered R3 receipt')
    return done['terminal']


def design():
    terminal=handoff()
    return dict(parent=terminal,source=PRIOR,original=dispatch.KEY,r47=previous.R47,
                pins={u:digest(b.pins(u)) for u in JOBS[:-1]},
                fixtures={u:ext.fixture(u) for u in JOBS},
                gates={p:ext.gate_review(p) for p in ext.HELD.union(ext.UNITS.values())},
                jobs=JOBS,gear=2,threads=1,gpu=False,ceiling=None,deadline=None)


def prepare():
    spec=design()
    key=digest(spec)
    f=ext.CHAIN/(key+'.json')
    if not f.exists():
        freeze(f,spec)
    require(read(f)==spec,'R4 design mismatch')
    print(key,flush=True)


def admit(names,key,spec):
    previous.safe()
    previous.check(dispatch.KEY)
    require(names and set(names)<=set(JOBS) and len(set(names))==len(names),'Duplicate')
    items=[b.review(u) for u in names]
    for item in items:
        job=read(w.STATE/'reviews'/item['review'])
        u=item['unit']
        require(job['fixture']==spec['fixtures'][u] and
                (u==ext.JOIN or digest(job['pins'])==spec['pins'][u]),'Changed admission')
    folder=w.STATE/'blocks'/str(time.time_ns())
    owner=native_identity()
    with q.K.admission_lock(q.R.OLD_SLOTS):
        previous.safe()
        require(all(not (w.RAW/i['attempt']).exists() for i in items),'Duplicate attempt')
        freeze(folder/'PLAN.json',dict(at=now(),owner=owner,items=items,planned=len(items),
               approval=digest(items),conditional=key,receipt=previous.R47))
        b.watch_paths(folder,items)
        for i in items:
            d=w.RAW/i['attempt']
            d.mkdir(exist_ok=False)
            freeze(d/'RESERVATION.json',dict(unit=i['unit'],campaign='W17',block=folder.name,
                   review=i,at=now(),stage='queue',threads=1,cap=None,deadline=None))
    return folder,items


def serve(key):
    spec=design()
    require(key==digest(spec) and spec==read(ext.CHAIN/(key+'.json')),'R4 review changed')
    home=ext.CHAIN/key
    me=dispatch.control(home)
    try:
        for names in [JOBS[:-1],[ext.JOIN]]:
            todo=[]
            for u in names:
                if any(p.parent.name==u or p.parent.name.removeprefix(u+'-repair').isdigit()
                       for p in w.RAW.glob(u+'*/COMPLETE.json')):
                    verified(u)
                else:
                    todo.append(u)
            if todo:
                atomic(home/'STATUS.json',dict(at=now(),native=me,phase=todo))
                dispatch.dispatch(*admit(todo,key,spec),module='tools.week17_r4')
            for u in names:
                d=verified(u)
                require(read(d/'RESULT.json')==ext.assemble(u,d,read(d/'COMPLETE.json')['review'],True),
                        'R4 replay failed')
        freeze(home/'DONE.json',dict(plan=key,at=now(),native=me,
               terminal=filehash(verified(ext.JOIN)/'COMPLETE.json')))
        atomic(home/'STATUS.json',dict(at=now(),native=me,phase='await R4 filing'))
    except BaseException as exc:
        freeze(home/'FAILED.json',dict(at=now(),native=me,plan=key,kind=type(exc).__name__))
        raise


def main():
    parser=argparse.ArgumentParser()
    mode=parser.add_mutually_exclusive_group(required=True)
    mode.add_argument('--prepare',action='store_true')
    mode.add_argument('--serve')
    mode.add_argument('--child')
    args=parser.parse_args()
    q.apply_profile()
    configure()
    if args.child:
        name,=[u for u in JOBS if args.child in (u,u+'-repair1',u+'-repair2')]
        b.child(name,w.RAW/args.child)
        return
    try:
        prepare() if args.prepare else serve(args.serve)
    finally:
        freeze(w.STATE/'overhead'/(str(time.time_ns())+'.json'),
               dict(at=now(),kind='R4 control recount, extensions and join',cpu_seconds=time.process_time()))


if __name__=='__main__':
    main()
