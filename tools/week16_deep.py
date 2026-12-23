"""Launch one reviewed R4 block, then join only after every internal part verifies.
DESIGN CHECK (2026-12-23)
Lessons read: LESSONS sections 2 through 5 and CONTROLS section 1.
Gates, null/alternative/direction: a broken join under the null can cause a false positive.
Reversed key order under the alternative risks a false negative.
The failure direction for a lower bound that is too high is false retention.
Check source pins, timing, labels and invented positive cases.
Verdict bands per arm, exhaustive: reject bad keys, withhold thin or
undocumented contrasts, otherwise report descriptions with no decision.
"""
from runners.drive.cards import week16 as w,week16_r4_deep_banks as op
from runners.drive.cards.week15 import require
from . import week16_block as b
import time


def run():
    require(tuple(b.PARTS)==op.PARTS and b.q.width()<=5,'Worker plan')
    missing=[k for k in op.PARTS if not any(w.RAW.glob('W16-'+k+'*/COMPLETE.json'))]
    if missing:
        b.arm(['W16-'+p for p in missing])
    for p in op.PARTS:
        w.completed(p)
    b.arm(['W16-'+op.UNIT])


if __name__=='__main__':
    try:
        run()
    finally:
        b.freeze(w.STATE/'overhead'/(str(time.time_ns())+'.json'),
                 dict(at=b.now(),cpu_seconds=time.process_time(),kind='supervision or verification'))
