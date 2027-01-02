"""One workstation-only continuation of ROOMS-2-bind. No study scoring.
DESIGN CHECK (2026-12-26)
Lessons read: LESSONS §§2, 3 and 5 and CONTROLS §6.
Gates, null/alternative/direction: under the null leakage or reuse can give a false gain.
Under the alternative a broken join or collapsed fit can erase the planted gain.
Test each control in its own direction, exhaust the bank and preserve failures.
Verdict bands per arm, exhaustive: missing support holds that arm, a failed control
voids its dependent comparison, otherwise require independent verification before release.
"""
import sys
import time
from pathlib import Path

from runners.drive.cards import week18_queue as w
from runners.drive.cards import week18_clock as c

D=w.STORE/'clock'
JOB=D/'attempt01'
MOD='runners.drive.cards.week18_clock_queue'
PREVIOUS=w.STORE/'BIND_BATCH.json'


def freeze_review():
    w.check_stop()
    w.require(w.pins()==w.read(w.STORE/'REVIEW.json')['pins'],'Binder drift')
    return dict(controller=w.filehash(Path(__file__)),reader=w.filehash(Path(c.__file__)),
                protocol=w.filehash(w.b.D/'ROOMS-2_CLOCK.md'),sources=c.sources(),
                bind=w.filehash(w.STORE/'REVIEW.json'),input_manifest=c.ROOT_SHA,
                retrieval=w.filehash(c.HOUSE/'RETRIEVAL_CHECK.json'),
                threads=1,scoring=False,publication=False,fixture=c.fixture())


def verify_parent():
    x=w.read(PREVIOUS)['state']
    w.require(set(x)==set(w.b.ORDER) and x['ROOMS-2']=='structural audit','Parent check')
    r=w.STORE/'ROOMS-2'
    end=w.read(r/'EXIT.json')
    w.require(end['structure']==w.filehash(r/'STRUCTURE.json') and end['human'] is False and
              end['usage']==w.filehash(r/'EXECUTE_JOB_USAGE.json'),'Parent receipts')
    w.require(w.read(r/'STRUCTURE.json')['unit']=='W18-ROOMS-2-bind','Parent unit')


def validate(key):
    w.require(key==w.filehash(D/'REVIEW.json') and
              freeze_review()==w.read(D/'REVIEW.json'),'Review drift')


def child(key):
    record=w.read(JOB/'START.json')
    w.require(record['review']==key and w.is_same_live_process(record['native']),'Owner')
    w.require(any((f.name==record['slot'] and w.read(f)['native']==record['native'] and
                   w.read(f)['attempt_root']==str(JOB)) for f in w.q.R.lease_paths()),'Lease')
    w.q.apply_profile()
    validate(key)
    verify_parent()
    w.freeze(JOB/'PROFILE.json',dict(native=w.native_identity(),threads=1,gpu=False,at=w.now()))
    res=c.audit(JOB)
    validate(key)
    w.freeze(JOB/'STRUCTURE.json',res)
    w.require(w.read(JOB/'STRUCTURE.json')==res and not res['release'],'Record integrity')


def serve(key):
    validate(key)
    native=w.native_identity()
    w.freeze(D/'LAUNCH.json',dict(native=native,at=w.now(),review=key))
    lease=None
    try:
        while not lease:
            w.check_stop()
            if PREVIOUS.exists():
                verify_parent()
                if w.prior()==0:
                    validate(key)
                    lease=w.claim(JOB,'ROOMS-2-clock',key)
                phase='waiting for unreserved slot'
            else:
                w.require(w.is_same_live_process(w.read(w.STORE/'LAUNCH.json')['native']),'Binder absent')
                phase='waiting for structural batch'
            if not lease:
                w.atomic(D/'STATUS.json',dict(native=native,at=w.now(),phase=phase))
                time.sleep(30)
        with w.q.K.measured_child(JOB,'execute',[sys.executable,'-B','-m',MOD,'child',key]) as p:
            while p.poll() is None:
                w.check_stop()
                snap=w.q.old.resource_snapshot()
                w.require(snap['disk_free_GiB']>=20 and snap['ram_available_GiB']>=4 and
                          snap['commit_headroom_GiB']>=6,'Hardware floor')
                w.atomic(D/'STATUS.json',dict(native=native,at=w.now(),phase='scan',cpu=w.q.K.job_cpu(p)))
                time.sleep(2)
            w.require(p.poll()==0,'Clock audit exit')
        w.freeze(D/'EXIT.json',dict(at=w.now(),structure=w.filehash(JOB/'STRUCTURE.json'),
                 usage=w.filehash(JOB/'EXECUTE_JOB_USAGE.json'),release=False))
        w.atomic(D/'STATUS.json',dict(native=native,at=w.now(),phase='structural audit'))
    except Exception as e:
        w.freeze(D/'FAILED.json',dict(at=w.now(),reason=type(e).__name__))
        raise
    finally:
        if lease:
            w.q.old.release_slot(*lease)


if __name__=='__main__':
    if sys.argv[1:]==['review']:
        r=freeze_review()
        D.mkdir(exist_ok=True)
        w.freeze(D/'REVIEW.json',r)
        print(w.filehash(D/'REVIEW.json'))
    elif len(sys.argv)==3 and sys.argv[1]=='serve':
        serve(sys.argv[2])
    elif len(sys.argv)==3 and sys.argv[1]=='child':
        child(sys.argv[2])
    else:
        raise SystemExit(2)
