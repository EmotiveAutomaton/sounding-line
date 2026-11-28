"""Measure supplemental Week 8 units using the original admission and Windows job controls.

The original launcher is pinned by unsubmitted reviews. This entry has a closed
list of supplemental units and records its own immutable source and fixture.
"""
import argparse
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import week8_run as base
from runners.stage14.common import atomic, filehash, freeze, now, read
from runners.drive.cards import week8_catalogue as catalogue
from runners.drive.cards import week8_floor_recovery as recovery

ENTRY=Path(__file__).resolve()
UNITS={'NKY1-bwr2a-daily-needs':'NKY1','SAD1-bwr2a-scheduled-occasions':'SAD1',
       **{c+'-verified-diary-pool':c for c in ('SAD1','PBK2','NKY1')},
       **{u:v[0] for u,v in catalogue.UNITS.items()}, **recovery.CARDS}


def module(unit):
    if unit in recovery.CARDS:return recovery
    if unit in catalogue.UNITS:return catalogue
    if unit.endswith('-verified-diary-pool'):
        from runners.drive.cards import week8_diary_pool as study
    else:
        from runners.drive.cards import week8_bwr2a as study
    return study


def qualify(unit):
    study=module(unit)
    spec=study.design(unit)
    paths=[*spec['inputs'],Path(study.__file__),ENTRY,Path(base.__file__),Path(base.gear.__file__),
           base.gear.AUTHORITY,base.gear.ADDENDUM]
    pins={str(p):filehash(p) for p in paths}
    if any(pins.get(str(p))!=digest for p,digest in spec['expected'].items()):
        raise ValueError('Supplemental source binding differs')
    proof=catalogue.fixture_for(unit) if unit in catalogue.UNITS else study.fixture()
    review=dict(unit=unit,card=UNITS[unit],cap=spec['cap'],peak=spec['peak'],source=spec['source'],
                pins=pins,operations=['execute','verify'],fixture=proof,entry='week8_extra_run')
    ref=base.STATE/'reviews'/(unit+'.json')
    freeze(ref,review)
    print(unit,'qualified',filehash(ref))


def measured(unit,mode,d,spent,cap):
    cmd=[sys.executable,'-B',str(ENTRY),unit,mode]
    with base.measured_child(d,mode,cmd) as worker:
        freeze(d/(mode+'_CHILD.json'),dict(native=base.native_identity(worker.pid),at=now()))
        while worker.poll() is None:
            used=spent+base.job_cpu(worker)
            if used+12>=cap or datetime.now(timezone.utc)>=base.gear.DRAIN:
                raise TimeoutError('Row allowance or campaign drain')
            mem=base.gear.resource_snapshot()
            if mem['ram_available_GiB']<4 or mem['commit_headroom_GiB']<6 or mem['disk_free_GiB']<20:
                raise RuntimeError('Shared resource floor')
            atomic(d/'PROGRESS.json',dict(at=now(),operation=mode,charged_cpu_seconds=used))
            time.sleep(2)
        if worker.poll()!=0:raise RuntimeError(mode+' exit '+str(worker.poll()))
    return read(d/(mode.upper()+'_JOB_USAGE.json'))['cpu_seconds']


def dispatch(unit):
    ref=base.STATE/'reviews'/(unit+'.json')
    q=read(ref)
    if (q['unit'],q['card'],q['operations'],q['entry'])!=(unit,UNITS[unit],['execute','verify'],'week8_extra_run'):
        raise ValueError('Supplemental review differs')
    if q['pins'].get(str(ENTRY))!=filehash(ENTRY) or not q.get('fixture'):
        raise ValueError('Supplemental entry or fixture differs')
    pins={**q['pins'],str(ref):filehash(ref)}
    d=base.gear.ROOT/unit
    with base.gear.admit(d,card=q['card'],source=q['source'],requested=q['cap'],peak=q['peak'],sealed=False,pins=pins):
        try:
            freeze(d/'LOCAL_REVIEW.json',q)
            total=0.
            for mode in q['operations']:
                total+=measured(unit,mode,d,total,q['cap'])
            if total>q['cap']:raise RuntimeError('Final metered work past allowance')
            study=module(unit)
            sums=study.check(unit,d)
            basis = ('Measured recovery operations, including descendants. Prior work charged separately.'
                     if unit in recovery.CARDS else 'Measured original and independent replay including all descendants')
            base.gear.settle(d,total,basis)
            freeze(d/'COMPLETE.json',dict(at=now(),unit=unit,card=q['card'],verified=True,results=sums,review_sha256=filehash(ref)))
        except BaseException as exc:
            used=sum(read(p)['cpu_seconds'] for p in d.glob('*_JOB_USAGE.json'))
            if not (d/'COST.json').exists() and used<=q['cap']:
                base.gear.settle(d,used,'Measured jobs through failure')
            freeze(d/'FAILED.json',dict(at=now(),unit=unit,card=q['card'],reason=str(exc)))
            raise


def main():
    p=argparse.ArgumentParser()
    p.add_argument('unit',choices=UNITS)
    p.add_argument('operation',choices=['qualify','dispatch','execute','verify'])
    args=p.parse_args()
    if args.operation=='qualify':return qualify(args.unit)
    if args.operation=='dispatch':return dispatch(args.unit)
    study=module(args.unit)
    d=base.gear.ROOT/args.unit
    review=read(d/'LOCAL_REVIEW.json')
    if (review['unit']!=args.unit or review['card']!=UNITS[args.unit] or args.operation not in review['operations']
            or review['pins'].get(str(ENTRY))!=filehash(ENTRY)):
        raise ValueError('Unreviewed supplement operation')
    study.run(args.unit,d,args.operation)


if __name__=='__main__':
    main()
