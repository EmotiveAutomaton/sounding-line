"""Activate registered Week 8 successors when audited prerequisite files arrive.

This local service acquires no compute slots and never submits to Spark.
The existing dispatchers retain the slot, cost, memory and freeze checks.
"""
from datetime import datetime,timezone
import sys
import time
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import week8_extra_run as extra, week8_prepare_dq as dq
from tools import week8_dq_independent as independent
from tools import week8_prepare_dq_follow as follow
from runners.drive.cards import week8_diary_pool as pool,week8_bwr2a as bwr
from runners.stage14.common import atomic,filehash,freeze,now,read
from runners.stage9.process_identity import native_identity

STATE=dq.STATE
GEAR=dq.tp.gear
OPERATIONS=STATE/'successors'
FIXTURE,HISTORY,SPEECH=[dq.REG[m][0] for m in ('fixture','history','conversation')]


def done(unit):
    return GEAR.ROOT/unit/'COMPLETE.json'


def registered(unit):
    return (STATE/'reviews'/(unit+'.json')).is_file() or (GEAR.ROOT/unit).exists()


def eligibility():
    candidates={}
    if done(FIXTURE).is_file() and done(dq.SOURCE).is_file() and not registered(HISTORY):
        candidates[HISTORY]=lambda:dq.prepare('history',True)
    history_failed=(GEAR.ROOT/HISTORY/'FAILED.json').exists() and (dq.SHARED/(HISTORY+'.native.json')).is_file()
    if done(FIXTURE).is_file() and (done(HISTORY).is_file() or history_failed) and not registered(SPEECH):
        candidates[SPEECH]=lambda:dq.prepare('conversation',True)
    elif done(FIXTURE).is_file() and not registered(SPEECH) and independent.evidence():
        candidates[SPEECH]=independent.qualify
    for name in bwr.FORMS:
        if bwr.CODES.exists() and not registered(name) and not (STATE/'source-dispositions'/(name+'.json')).exists():
            candidates[name]=lambda n=name:extra.qualify(n)
    if done(pool.census.UNIT).is_file():
        for card in pool.SOURCES:
            name=card+'-verified-diary-pool'
            prerequisites=pool.requirements(card)
            if (not registered(name) and all(done(u).is_file() or (STATE/'source-dispositions'/(u+'.json')).is_file()
                                              for u in prerequisites)):
                candidates[name]=lambda n=name:extra.qualify(n)
    next_invocation=follow.plan()
    if next_invocation:
        name=next_invocation[0]
        candidates[name]=lambda n=name:follow.qualify(n)
    return candidates


def check():
    changes=[]
    for name,action in eligibility().items():
        fault=OPERATIONS/(name+'.inspection.json')
        if fault.exists():continue
        try:
            action()
            path=STATE/'reviews'/(name+'.json')
            if not path.is_file():raise ValueError('Candidate produced no reviewed admission')
            freeze(OPERATIONS/(name+'.qualified.json'),dict(unit=name,review_sha256=filehash(path)))
            changes.append(name)
        except (OSError,ValueError,KeyError,RuntimeError,AssertionError) as exc:
            freeze(fault,dict(unit=name,at=now(),exception=type(exc).__name__,reason=str(exc)))
    return changes


def serve():
    import msvcrt
    OPERATIONS.mkdir(parents=True,exist_ok=True)
    with (OPERATIONS/'owner.lock').open('a+b') as lock:
        if not lock.tell():lock.write(b'x');lock.flush()
        lock.seek(0);msvcrt.locking(lock.fileno(),msvcrt.LK_NBLCK,1)
        atomic(OPERATIONS/'OWNER.json',dict(at=now(),native=native_identity(),entry_sha256=filehash(Path(__file__))))
        while datetime.now(timezone.utc)<GEAR.FREEZE:
            try:
                check()
            except (OSError,ValueError,KeyError,RuntimeError,AssertionError) as exc:
                fault=OPERATIONS/'CHECK.inspection.json'
                if not fault.exists():
                    freeze(fault,dict(at=now(),exception=type(exc).__name__,reason=str(exc)))
            time.sleep(35)
        atomic(OPERATIONS/'FROZEN.json',dict(at=now()))


if __name__=='__main__':
    if sys.argv[1:]==['--serve']:serve()
    elif not sys.argv[1:]:print(check())
    else:raise ValueError('Unknown successor operation')
