"""Retry only the two December 16 final-check failures, with identical analysis.

DESIGN CHECK (2026-12-16)
Lessons read: LESSONS §§3–5 and CONTROLS §1. Gates, null/alternative/direction:
under the null and under the alternative a deterministic replay must give
the same full aggregate. An increase or decrease in any result would show
a changed computation. Failure direction: a successful child alone cannot
prove verification. Verdict bands per arm, exhaustive: an exact replay with
a valid meter keeps its descriptive result. Any mismatch stops the retry.
Both attempts together must remain below the initial limit.
"""
from pathlib import Path
from math import ceil
from runners.stage14.common import read,filehash
from . import week11_r44_aq2_extra as middle,week11_r44_aq3_extra as balance
from . import week11_r44_common as common

ORIGINAL={'U28-AQ2-extra-middle':middle,'U31-AQ3-extra-balance':balance}


def previous(unit):
    name=unit.removesuffix('-repair1')
    if name not in ORIGINAL or unit!=name+'-repair1':raise ValueError('Unregistered retry')
    return name,ORIGINAL[name],common.ROOT/name


def design(unit):
    name,mod,d=previous(unit)
    spec=mod.design(name)
    prev=read(d/'LOCAL_REVIEW.json')
    stop=read(d/'FAILED.json')
    usage=read(d/'EXECUTE_JOB_USAGE.json')
    cost=read(d/'COST.json')
    if (stop['unit']!=name or stop['reason']!=f"module '{mod.__name__}' has no attribute 'check'"
            or usage['exit_code']!=0 or not usage['includes_all_descendants_and_exited_processes']
            or usage['cpu_seconds']!=cost['charged_cpu_seconds'] or cost['reservation_sha256']!=filehash(d/'RESERVATION.json')
            or (d/'COMPLETE.json').exists()):
        raise ValueError('Not the measured final-check failure')
    if prev['cap']!=spec['cap'] or prev['requires']!=spec['requires']:raise ValueError('Original bounds changed')
    pins=spec['expected'].copy()
    p=Path(mod.__file__)
    pins[p]=filehash(p)
    for path,h in pins.items():
        if prev['pins'][str(path)]!=h:raise ValueError('Changed source or analysis')
    common.check(name,d)
    for label in ('RESERVATION','LOCAL_REVIEW','COST','EXECUTE_JOB_USAGE','FAILED','execute_SUMMARY'):
        path=d/(label+'.json')
        pins[path]=filehash(path)
    return common.design_for(spec['source'],spec['requires'],pins,cap=spec['cap']-ceil(usage['cpu_seconds']),peak=spec['peak'])


def identical(prior,replay,name,unit):
    return prior['unit']==name and replay==dict(prior,unit=unit)


def fixture():
    old=dict(unit='before',value=0)
    assert identical(old,dict(unit='after',value=0),'before','after')
    assert not identical(old,dict(unit='after',value=1),'before','after')
    assert not identical(old,old,'before','after')
    assert callable(check) and callable(common.check)
    return dict(replay=True,mutated_rejected=True,wrong_identity_rejected=True,
                middle=middle.fixture(),balance=balance.fixture())


def run(unit,directory,mode):
    _,mod,_=previous(unit)
    mod.run(unit,directory,mode)


def check(unit,directory):
    name,_,d=previous(unit)
    files=common.check(unit,directory)
    if not identical(read(d/'execute_SUMMARY.json'),read(directory/'execute_SUMMARY.json'),name,unit):
        raise ValueError('Replayed aggregate differs')
    cost=sum(read(p/'EXECUTE_JOB_USAGE.json')['cpu_seconds'] for p in (d,directory))
    if cost>read(d/'LOCAL_REVIEW.json')['cap']:raise ValueError('Combined cost exceeds initial cap')
    return files
