"""Measure the registered public Rochester comparison using the Week 11 job controls.

DESIGN CHECK (LESSONS Ãƒâ€šÃ‚Â§Ãƒâ€šÃ‚Â§3ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Å“5). A changed input or an unqualified fixture refuses
before outcomes. Budget, resource and drain stops retain the last checkpoint.
"""
import argparse
from datetime import datetime, timezone
import importlib
import os
from pathlib import Path
import sys
import time

for variable in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):
    os.environ[variable] = '2'
os.environ['CUDA_VISIBLE_DEVICES'] = ''
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from runners.drive.cards import week11_rochester_gear as gear
from runners.drive.cards.batch_runtime_v8 import measured_child, job_cpu
from runners.stage14.common import read, freeze, atomic, filehash, now
from runners.stage9.process_identity import native_identity

STATE = ROOT/'.agent-state/drive-20261209/week11'
SPEC = ROOT/'docs/design/stage-15/week11'
UNIT = 'MNP2-rochester'
ROUTE = STATE / 'route-reviews' / (UNIT + '.json')


def study(name, unit):
    if name != 'MNP2' or unit != UNIT:
        raise ValueError('Only the reviewed public Rochester source is registered')
    return importlib.import_module('runners.drive.cards.week11_mnp2')


def qualify(card, unit):
    mod = study(card,unit)
    info = mod.design(unit)
    path = STATE / 'reviews' / (unit+'.json')
    review = read(path)
    if (review['card'] != card or review['unit'] != unit or
            review['operations'] != ['execute'] or review['source'] != info['source']):
        raise ValueError('The scientific review differs from the original qualified study')
    if any(filehash(p) != digest for p,digest in review['pins'].items()):
        raise ValueError('A reviewed source has changed')
    if any(review['pins'].get(str(p)) != digest for p,digest in info['expected'].items()):
        raise ValueError('The scientific review is missing a required Rochester original')
    if mod.fixture() != review['fixture']:
        raise ValueError('The constructed study checks differ from the original review')
    if gear.requires_seal(card,unit):
        raise ValueError('The public source is assigned to the wrong host')
    for other in ['MNP2-research','MNP2-rehearsal','MNP2-rochester-other']:
        assert gear.requires_seal('MNP2',other)
    assert gear.requires_seal('TRS1','TRS1-research')
    pins = {str(Path(__file__).resolve()):filehash(Path(__file__)),
            str(Path(gear.__file__).resolve()):filehash(Path(gear.__file__)),
            str(path):filehash(path)}
    freeze(ROUTE,dict(card=card,unit=unit,source_class='P',pins=pins,
                      proof='Exact-source and original scientific fixture passed. Other MNP2 and TRS1 sources retain their sealed routing.'))
    print('Rochester host review',filehash(ROUTE))


def dispatch(card, unit, attempt):
    review_path = STATE/'reviews'/(unit+'.json')
    review = read(review_path)
    if review['card']!=card or review['unit']!=unit:
        raise ValueError('Wrong study review')
    pins = {**review['pins'],str(review_path):filehash(review_path)}
    study(card,unit)
    if attempt != UNIT or not ROUTE.is_file():
        raise ValueError('Missing Rochester host review or incorrect attempt')
    host = read(ROUTE)
    expected_host = {str(Path(__file__).resolve()):filehash(Path(__file__)),
                     str(Path(gear.__file__).resolve()):filehash(Path(gear.__file__)),
                     str(review_path):filehash(review_path)}
    if host['unit'] != unit or host['card'] != card or host['source_class'] != 'P' or host['pins'] != expected_host:
        raise ValueError('Rochester source routing does not match its reviewed programs')
    pins.update(host['pins'])
    pins[str(ROUTE)] = filehash(ROUTE)
    for parent in review.get('requires', []):
        base = gear.ROOT/parent
        terminal = read(base/'COMPLETE.json')
        original = STATE/'reviews'/(parent+'.json')
        if not terminal.get('verified') or terminal.get('review_sha256') != filehash(original):
            raise ValueError('Dependency has no matching completion: '+parent)
        for name, digest in terminal['results'].items():
            if filehash(base/name) != digest:
                raise ValueError('Dependency evidence changed: '+parent)
        pins[str(base/'COMPLETE.json')] = filehash(base/'COMPLETE.json')
    d = gear.ROOT/attempt
    cap = review['cap']
    with gear.admit(d,card=card,source=review['source'],requested=cap,peak=review['peak'],sealed=False,pins=pins):
        used = 0.
        try:
            freeze(d/'LOCAL_REVIEW.json', review)
            freeze(d/'HOST_REVIEW.json', host)
            for mode in review['operations']:
                args=[sys.executable,'-B',str(Path(__file__).resolve()),card,unit,mode,'--attempt',attempt]
                with measured_child(d,mode,args) as worker:
                    freeze(d/(mode+'_CHILD.json'),dict(native=native_identity(worker.pid),at=now()))
                    while worker.poll() is None:
                        current=job_cpu(worker)
                        if used+current+12>=cap or datetime.now(timezone.utc)>=gear.DRAIN:
                            raise TimeoutError('Row allowance or campaign drain')
                        resources=gear.resource_snapshot()
                        if resources['ram_available_GiB']<4 or resources['commit_headroom_GiB']<6 or resources['disk_free_GiB']<20:
                            atomic(d/'RESOURCE_FLOOR.json',dict(at=now(),resources=resources))
                            raise RuntimeError('Shared resource floor')
                        atomic(d/'PROGRESS.json',dict(at=now(),operation=mode,charged_cpu_seconds=used+current))
                        time.sleep(2)
                    if worker.poll()!=0:
                        raise RuntimeError(mode+' exit '+str(worker.poll()))
                used+=read(d/(mode.upper()+'_JOB_USAGE.json'))['cpu_seconds']
            if used>cap:
                raise RuntimeError('Final metered use exceeded cap')
            mod=study(card,unit)
            files=mod.check(unit,d)
            gear.settle(d,used,'Measured Windows jobs including all descendants and replay')
            freeze(d/'COMPLETE.json',dict(at=now(),card=card,unit=unit,verified=True,results=files,review_sha256=filehash(review_path)))
        except BaseException as exc:
            if not (d/'COST.json').exists():
                measured=sum(read(p)['cpu_seconds'] for p in d.glob('*_JOB_USAGE.json'))
                if measured<=cap:
                    gear.settle(d,measured,'Measured jobs through failure')
            freeze(d/'FAILED.json',dict(at=now(),card=card,unit=unit,reason=str(exc)))
            raise


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('card',choices=['MNP2'])
    parser.add_argument('unit')
    parser.add_argument('mode',choices=['qualify','dispatch','execute','verify'])
    parser.add_argument('--attempt')
    args=parser.parse_args()
    for name in [args.unit,args.attempt or args.unit]:
        if not name or not all(c.isascii() and (c.isalnum() or c in '-_') for c in name):
            raise ValueError('Invalid unit or attempt')
    attempt=args.attempt or args.unit
    if args.unit != UNIT or attempt != UNIT:
        raise ValueError('Unregistered Rochester unit or attempt')
    if args.mode=='qualify':
        qualify(args.card,args.unit)
    elif args.mode=='dispatch':
        dispatch(args.card,args.unit,attempt)
    else:
        d=gear.ROOT/attempt
        local=read(d/'LOCAL_REVIEW.json')
        if local['card']!=args.card or local['unit']!=args.unit or args.mode not in local['operations']:
            raise ValueError('Unreviewed child operation')
        study(args.card,args.unit).run(args.unit,d,args.mode)

if __name__=='__main__':
    main()
