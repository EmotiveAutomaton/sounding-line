"""Finish the admitted five-part R4 block after a known recoverable training refusal.
DESIGN CHECK (2026-12-23)
Lessons read: LESSONS sections 2 through 5 and CONTROLS section 1.
Gates, null/alternative/direction: a broken join under the null can cause a false positive.
Reversed key order under the alternative risks a false negative.
The failure direction for a lower bound that is too high is false retention.
Check source pins, timing, labels and invented positive cases.
Verdict bands per arm, exhaustive: reject bad keys, withhold thin or
undocumented contrasts, otherwise report descriptions with no decision.
"""
import argparse
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from tools import week16_block as job
from runners.drive.cards import week16_r4_resume as resume
from runners.stage14.common import filehash,read,freeze,atomic,now,REPO
from runners.drive.cards.week15 import require


def stopped():
    return job.q.stopped() or (job.STATE/'STOP').exists()


def recover(unit):
    # Ordinary arm() owns review, native identities, measurement, leases and delivery.
    resume.provenance(unit)
    require(not stopped() and not (job.RAW/(unit+'-repair1')).exists(),'Prior retry or stop')
    job.arm([unit])


def inspect(unit):
    first=job.RAW/unit
    repair=job.RAW/(unit+'-repair1')
    if repair.exists():
        require((first/'FAILED.json').exists(),'Unexplained retry')
        if (repair/'FAILED.json').exists():
            return 'inspect failure'
        return 'complete' if (repair/'COMPLETE.json').exists() else 'retry'
    if (first/'COMPLETE.json').exists():
        return 'complete'
    if (first/'FAILED.json').exists():
        return 'check'
    return 'original'


def main(block):
    require(block.isdecimal(),'Block ID')
    parent=job.STATE/'blocks'/block
    plan=read(parent/'PLAN.json')
    tasks=['W16-'+p for p in job.PARTS]
    require([x['unit'] for x in plan['items']]==tasks and all(
        item['attempt']==u and read(job.RAW/u/'RESERVATION.json')['block']==block
        for item,u in zip(plan['items'],tasks,strict=True)),'Different parent')
    expected=[Path(__file__),Path(job.__file__),Path(resume.__file__),Path(resume.deep.__file__),
              job.reg.DESIGN/'R4_RECOVERY.md',parent/'PLAN.json']
    originals={k:filehash(k) for k in expected}
    root=parent/'recovery'
    root.mkdir(exist_ok=False)
    freeze(root/'OWNER.json',dict(at=now(),native=job.native_identity(),
           pins={str(k):h for k,h in originals.items()}))
    owner=read(parent/'STATUS.json')['native']
    active={}
    with ThreadPoolExecutor(max_workers=5) as pool:
        while True:
            require(not stopped(),'Operator stop')
            for u,future in active.items():
                if future.done():
                    future.result()
            states={k:inspect(k) for k in tasks}
            atomic(root/'STATUS.json',dict(at=now(),states=states))
            require('inspect failure' not in states.values(),'Inspect a failed retry')
            for u,state in states.items():
                if state=='check' and u not in active:
                    require(all(filehash(k)==v for k,v in originals.items()),'Repair implementation changed')
                    active[u]=pool.submit(recover,u)
            if all(s=='complete' for s in states.values()):
                # The first supervisor tries to join on exit. Give it sole
                # ownership as long as its exact native process remains live.
                if (job.RAW/('W16-'+job.DEEP)).exists():
                    return
                if not job.is_same_live_process(owner):
                    require((parent/'BLOCK_DONE.json').exists() and
                            all(filehash(k)==v for k,v in originals.items()),'Unresolved initial block')
                    for part in job.PARTS:
                        job.reg.completed(part)
                    job.arm(['W16-'+job.DEEP])
                    return
            time.sleep(15)


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('block')
    try:
        main(parser.parse_args().block)
    finally:
        freeze(job.STATE/'overhead'/(str(time.time_ns())+'.json'),
               dict(at=now(),cpu_seconds=time.process_time(),kind='supervision or verification'))
