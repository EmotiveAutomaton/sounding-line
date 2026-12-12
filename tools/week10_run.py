"""Run a reviewed local Week 10 unit and its replay in measured Windows jobs.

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
from runners.drive.cards import week10_gear as gear
from runners.drive.cards.batch_runtime_v8 import measured_child, job_cpu
from runners.stage14.common import read, freeze, atomic, filehash, now
from runners.stage9.process_identity import native_identity

STATE = ROOT/'.agent-state/drive-20261205/week10'
SPEC = ROOT/'docs/design/stage-15/week10'
MODULES = {name:'week10_'+name.lower() for name in gear.CARDS}


def study(name, unit):
    if (name, unit) == ("LAT1", "LAT1-0044-utc"):
        return importlib.import_module("runners.drive.cards.week10_lat_0044")
    if (name == "HLF2" and unit in {"HLF2-OWN1-half0", "HLF2-OWN1-half1"}) or (name, unit) == ("NUL11", "NUL11-OWN1-traces"):
        return importlib.import_module("runners.drive.cards.week10_own1")
    if name == "LAT1" and unit in {"LAT1-0028-released-codes", "LAT1-0028-released-codes-repair1"}:
        return importlib.import_module("runners.drive.cards.week10_lat_0028_codes")
    if (name, unit) in {("THM1", "THM1-sides"), ("NUL11", "NUL11-THM1-warm")}:
        return importlib.import_module("runners.drive.cards.week10_thm_sides")
    if name == "LAT1" and unit in {"LAT1-0022", "LAT1-0061"}:
        return importlib.import_module("runners.drive.cards.week10_lat_crosswalk")
    if name == "LAT1" and unit == "LAT1-0076":
        return importlib.import_module("runners.drive.cards.week10_lat_0076")
    if name == "LAT1" and unit in {"LAT1-0033", "LAT1-0049", "LAT1-0055"}:
        return importlib.import_module("runners.drive.cards.week10_lat_followup")
    if name == "LAT1" and unit == "LAT1-0015":
        return importlib.import_module("runners.drive.cards.week10_lat_0015")
    if name == "LAT1" and unit == "LAT1-0028":
        return importlib.import_module("runners.drive.cards.week10_lat_0028")
    if name == "LAT1" and unit == "LAT1-0037":
        return importlib.import_module("runners.drive.cards.week10_lat_0037")
    if name == "LAT1" and unit in {
        "LAT1-0003", "LAT1-0004", "LAT1-0010", "LAT1-0014", "LAT1-0023", "LAT1-0035",
        "LAT1-0042", "LAT1-0043", "LAT1-0050", "LAT1-0051", "LAT1-0066", "LAT1-0073",
    }:
        return importlib.import_module("runners.drive.cards.week10_lat_census")
    if name == "LAT1" and unit == "LAT1-0001":
        return importlib.import_module("runners.drive.cards.week10_lat_0001")
    if name == "LAT1" and unit == "LAT1-0060":
        return importlib.import_module("runners.drive.cards.week10_lat_0060")
    if name == "TRD1" and unit == "TRD1-slopes":
        return importlib.import_module("runners.drive.cards.week10_trd1_slopes")
    if name in {"HLF2", "NUL11"} and unit.startswith(name + "-TRD1-"):
        return importlib.import_module("runners.drive.cards.week10_trd1_checks")
    if name == "SEN2" and unit == "SEN2-PID1-0039-prompts":
        return importlib.import_module("runners.drive.cards.week10_prompt_clock")
    if name == "CAL1" and unit in {"CAL1-PID1-0057", "CAL1-PID1-support"}:
        return importlib.import_module("runners.drive.cards.week10_pid_short_cal")
    if name == "LEK1" and unit == "LEK1-game":
        return importlib.import_module("runners.drive.cards.week10_lek_game")
    if name=="CAL1" and unit.startswith("CAL1-THM1-"):
        return importlib.import_module("runners.drive.cards.week10_thm_cal")
    if name=="SEN2" and unit.startswith("SEN2-THM1-"):
        return importlib.import_module("runners.drive.cards.week10_thm1")
    if name=="SEN2" and unit in ("SEN2-TUS1-any-company", "SEN2-BRS1-three-words"):
        return importlib.import_module("runners.drive.cards.week10_sen2_activity_writing")
    if name in {"HLF2","NUL11"} and unit.startswith(name+"-SNS1-"):
        return importlib.import_module("runners.drive.cards.week10_sns_checks")
    if name in {"SEN2","HLF2","NUL11"} and unit.startswith(name+"-GAP1-"):
        return importlib.import_module("runners.drive.cards.week10_gap_checks")
    if name=="CAL1" and unit.startswith("CAL1-SNS1-"):
        return importlib.import_module("runners.drive.cards.week10_sns_cal")
    if name=="CAL1" and unit=="TXT1-cal":
        return importlib.import_module("runners.drive.cards.week10_txt_cal")
    if name=="PID1" and unit in {"PID1-"+m for m in ("0056","0057","0063","0064","0070","0072")}:
        return importlib.import_module("runners.drive.cards.week10_pid_shelf")
    if name=="GEN1" and unit=="GEN1-rate":
        return importlib.import_module("runners.drive.cards.week10_gen_rate")
    return importlib.import_module('runners.drive.cards.'+MODULES[name])


def capacity(cap, peak):
    mem = gear.resource_snapshot()
    return (mem['disk_free_GiB'] >= 20 and mem['ram_available_GiB'] >= 6
            and mem['commit_headroom_GiB'] >= 8 and peak + 8 <= min(mem['ram_available_GiB'],mem['commit_headroom_GiB']))


def qualify(card, unit):
    mod = study(card,unit)
    info = mod.design(unit)
    pins = {str(p):filehash(p) for p in [*info['inputs'], Path(mod.__file__), Path(__file__).resolve(),
            Path(gear.__file__), Path(gear.__file__).with_name("week10_gear.py"), gear.AUTHORITY, gear.BUNDLE]}
    for path, expected in info.get('expected',{}).items():
        if pins.get(str(path)) != expected:
            raise ValueError('Existing reviewed input changed: '+str(path))
    proof = mod.fixture()
    review = dict(card=card,unit=unit,source=info['source'],peak=info['peak'],cap=info['cap'],
                  operations=info['operations'],pins=pins,fixture=proof,requires=info.get('requires',[]))
    path = STATE/'reviews'/(unit+'.json')
    path.parent.mkdir(exist_ok=True,parents=True)
    freeze(path,review)
    print(card,unit,'qualified',filehash(path))


def dispatch(card, unit, attempt):
    review_path = STATE/'reviews'/(unit+'.json')
    review = read(review_path)
    if review['card']!=card or review['unit']!=unit:
        raise ValueError('Wrong study review')
    pins = {**review['pins'],str(review_path):filehash(review_path)}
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
    parser.add_argument('card',choices=MODULES)
    parser.add_argument('unit')
    parser.add_argument('mode',choices=['qualify','dispatch','execute','verify'])
    parser.add_argument('--attempt')
    args=parser.parse_args()
    for name in [args.unit,args.attempt or args.unit]:
        if not name or not all(c.isascii() and (c.isalnum() or c in '-_') for c in name):
            raise ValueError('Invalid unit or attempt')
    attempt=args.attempt or args.unit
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
