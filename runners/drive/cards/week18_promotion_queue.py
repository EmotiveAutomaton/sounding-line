"""Workstation-only structural continuation. Wait for the core intake and honor prior leases.
DESIGN CHECK (2026-12-26)
Lessons read: LESSONS §§2–5 and CONTROLS §6.
Gates, null/alternative/direction: under the null, duplication can inflate precision.
Under the alternative, conflating an aggregate and a list can erase disagreement.
The failure direction is false support from repeated copies or lost genuine variation.
Reject changed files in either world and hold unmatched contributors.
Verdict bands per arm, exhaustive: missing provenance or failed support holds
that branch. Failed control bars scoring. Success still needs independent replay.
"""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import sys
import time
from runners.drive.cards import week18_queue as w
from runners.drive.cards import week18_a1 as july
from runners.drive.cards import week18_promotions as p

D=w.STORE/'promotions'
MOD='runners.drive.cards.week18_promotion_queue'
BATCH=w.STORE/'BIND_BATCH.json'
ROOM='ROOMS-multiparty-r48'


def pins():
    files=[Path(__file__),Path(p.__file__),Path(july.__file__),Path(july.lease.__file__),
           p.b.D/'R48_PROMOTIONS.md',july.D/'REVIEW.json',w.STORE/'REVIEW.json']
    return {str(f.resolve().relative_to(w.REPO)):w.filehash(f) for f in files}


def review():
    w.check_stop()
    w.require(w.os.name=='nt' and w.q.width()==5,'Workstation Gear 2')
    w.require(w.pins()==w.read(w.STORE/'REVIEW.json')['pins'],'Core binder drift')
    sources=p.review()
    w.require(p.review(sources)==sources,'Metadata readback')
    r=dict(at=w.now(),pins=pins(),fixture=p.fixture(),slots=list(p.GROUPS),
           sources=sources,index=p.INDEX,gpu=False,threads=1,human=False,
           deadline=None,ceiling=None,stop_ladder=None)
    D.mkdir(exist_ok=True)
    w.freeze(D/'REVIEW.json',r)
    print(w.filehash(D/'REVIEW.json'))


def check(key,metadata=False):
    w.check_stop()
    w.require(w.filehash(D/'REVIEW.json')==key,'Unrecognized review')
    r=w.read(D/'REVIEW.json')
    w.require(w.pins()==w.read(w.STORE/'REVIEW.json')['pins'],'Core source drift')
    w.require(r['pins']==pins() and r['fixture']==p.fixture() and r['slots']==list(p.GROUPS),'Pinned inputs')
    if metadata:
        p.review(r['sources'])
    return r


def july_source():
    end=w.read(july.D/'EXIT.json')
    output=july.OUT/'STRUCTURE.json'
    usage=july.OUT/'EXECUTE_JOB_USAGE.json'
    start=w.read(july.OUT/'START.json')
    w.require(start['review']==w.filehash(july.D/'REVIEW.json') and not end['release'] and
              end['structure']==w.filehash(output) and end['usage']==w.filehash(usage) and
              w.read(usage)['exit_code']==0,'A1 parent')
    s=w.read(output)
    w.require(s['sequence'] and s['edition']==july.SLUG and s['rows']==89288421 and
              not s['pool'] and not s['human_fold'],'A1 support')
    return dict(parent=w.filehash(july.D/'EXIT.json'),sequence=True,prior_ply_eval=False)


def child(key,u):
    d=D/u
    start=w.read(d/'START.json')
    w.require(start['review']==key and start['card']=='W18-'+u+'-bind' and
              w.is_same_live_process(start['native']) and
              any(f.name==start['slot'] and w.read(f).get('attempt_root')==str(d) and
                  w.read(f)['native']==start['native'] for f in w.q.R.lease_paths()),'Lease')
    w.q.apply_profile()
    w.freeze(d/'PROFILE.json',dict(native=w.native_identity(),at=w.now(),gpu=False,threads=1))
    r=check(key,metadata=True)
    result={}
    for slot in p.GROUPS[u]:
        value=july_source() if slot=='A1' else p.audit(slot,r['sources'][slot])
        w.freeze(d/(slot+'.json'),value)
        result[slot]=w.filehash(d/(slot+'.json'))
    check(key,metadata=True)
    w.freeze(d/'STRUCTURE.json',dict(unit=start['card'],sources=result,human_fold=False,
             release=False,review=key,at=w.now()))


def run(key,u,lease):
    d=D/u
    try:
        with w.q.K.measured_child(d,'execute',[sys.executable,'-B','-m',MOD,'child',key,u]) as c:
            ident=w.native_identity(c.pid)
            while c.poll() is None:
                w.check_stop()
                snap=w.q.old.resource_snapshot()
                w.require(snap['disk_free_GiB']>=20 and snap['ram_available_GiB']>=4 and
                          snap['commit_headroom_GiB']>=6,'Hardware floor')
                w.atomic(d/'PROGRESS.json',dict(at=w.now(),native=ident,cpu=w.q.K.job_cpu(c)))
                time.sleep(2)
            w.require(c.poll()==0,'Child audit')
        a=w.read(d/'STRUCTURE.json')
        m=w.read(d/'EXECUTE_JOB_USAGE.json')
        w.require(a['unit']=='W18-'+u+'-bind' and not a['human_fold'] and not a['release'] and
                  a['review']==key and m['exit_code']==0 and m['cpu_seconds']>0,'Exit accounting')
        w.require(a['sources']=={k:w.filehash(d/(k+'.json')) for k in p.GROUPS[u]},'Source checks')
        w.freeze(d/'EXIT.json',dict(at=w.now(),usage=w.filehash(d/'EXECUTE_JOB_USAGE.json'),
                 structure=w.filehash(d/'STRUCTURE.json'),review=key,release=False))
        return 'structural audit'
    except Exception as exc:
        w.freeze(d/'FAILED.json',dict(at=w.now(),reason=type(exc).__name__,unit=u))
        return 'inspection required'
    finally:
        w.q.old.release_slot(*lease)


def serve(key):
    check(key,metadata=True)
    me=w.native_identity()
    w.freeze(D/'LAUNCH.json',dict(at=w.now(),native=me,review=key))
    todo=list(p.GROUPS)
    state={u:'queued behind core binds' for u in todo}
    jobs={}
    try:
        with ThreadPoolExecutor(max_workers=4) as pool:
            while todo or jobs:
                w.check_stop()
                for u,job in list(jobs.items()):
                    if job.done():
                        state[u]=job.result()
                        del jobs[u]
                pending=w.prior()
                if BATCH.exists():
                    w.require(set(w.read(BATCH)['state'])==set(w.b.ORDER),'Incomplete core inventory')
                    for u in todo.copy():
                        if u==ROOM and not (july.D/'EXIT.json').is_file():
                            if (july.D/'FAILED.json').exists():
                                state[u]='A1 inspection required'
                                todo.remove(u)
                                continue
                            w.require(w.is_same_live_process(w.read(july.D/'LAUNCH.json')['native']),'A1 owner')
                            state[u]='waiting for A1'
                            continue
                        state[u]='waiting for shared slot'
                        if pending:
                            continue
                        check(key)
                        slot=w.claim(D/u,u,key)
                        if slot:
                            try:
                                jobs[u]=pool.submit(run,key,u,slot)
                            except BaseException:
                                w.q.old.release_slot(*slot)
                                raise
                            todo.remove(u)
                            state[u]='running'
                else:
                    w.require(w.is_same_live_process(w.read(w.STORE/'LAUNCH.json')['native']),'Core binder absent')
                w.atomic(D/'STATUS.json',dict(at=w.now(),native=me,older_waiting=pending,
                         state=state,review=key))
                if todo or jobs:
                    time.sleep(30 if pending>=5 and not jobs else 4)
        w.freeze(D/'BIND_BATCH.json',dict(at=w.now(),state=state,release=False))
    except Exception as exc:
        w.freeze(D/'FAILED.json',dict(at=w.now(),reason=type(exc).__name__))
        raise


if __name__=='__main__':
    if sys.argv[1:]==['review']:
        review()
    elif len(sys.argv)==3 and sys.argv[1]=='serve':
        serve(sys.argv[2])
    elif len(sys.argv)==4 and sys.argv[1]=='child' and sys.argv[3] in p.GROUPS:
        child(sys.argv[2],sys.argv[3])
    else:
        raise SystemExit(2)
