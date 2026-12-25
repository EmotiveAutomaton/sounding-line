"""Home-only DERIVE-2 call control review. Does not start or release anything.
DESIGN CHECK (2026-12-25)
Lessons read: LESSONS sections 2 to 5 and CONTROLS sections 1 and 6.
Gates, null/alternative/direction: under the null count false positive gains
under both weightings. Under the alternative record missing monotonicity
or reversed time localization before looking at any human targets.
Verdict bands per arm, exhaustive: reject broken pairing, drop null failures,
record dose and horizon diagnostics, retain only eligible descriptive routes.
"""
from pathlib import Path
import time
import numpy as np

from runners.stage14.common import now,freeze,read,filehash
from runners.drive.cards.week15 import digest,require
from tools import week17_dyad_review as prior,week17_call_slots as slots

op=slots.register('call_control')
w=op.w


def summarize(rows):
    require(set(rows)==set(op.GRID),'Incomplete bank')
    keys={}
    grid={}
    for u,(h,label,dose) in op.GRID.items():
        r=rows[u]
        tag=label.split('-')[1]
        key=r['histories']
        require(r['h']==h and r['world']==label and r['methods']==list(op.METHODS)
                and r['panels']==200 and len(key)==64 and keys.setdefault(tag,key)==key,
                'Different prefix, axis order or world')
        for k in ('mean','equal','calls','balanced'):
            vals=r[k]
            binary=k in ('calls','balanced')
            require(len(vals)==len(op.METHODS)+(not binary) and np.isfinite(vals).all()
                    and (not binary or all(type(n) is int and 0<=n<=200 for n in vals)),'Invalid vector')
        grid[h,tag,dose]=r
    require(len(set(keys.values()))==6,'Reused histories')
    keep={}
    response={}
    for h in (1,5):
        keep[str(h)]=[j for i,j in enumerate(op.METHODS) if all(
             grid[h,tag,0.][col][i]<=10 for col in ('calls','balanced') for tag in ('smooth','axes'))]
    for rank in ('k4','k8','k10','k14'):
        response[rank]={}
        for col in ('mean','equal'):
            z=np.array([[grid[h,rank,d][col][1:] for d in (.35,.85)] for h in (1,5)])
            response[rank][col]=dict(high_minus_low=(z[:,1]-z[:,0]).tolist(),
               late_minus_early=(z[1]-z[0]).tolist())
    return dict(eligible=keep,diagnostics=response,methods=list(op.METHODS),release=False)


def inspect():
    op.home()
    evidence=prior.verify(op)
    op.ready()
    rows={}
    for u in op.UNITS:
        d=w.RAW/u
        item=read(d/'RESERVATION.json')['review']
        slots.b.validate(item)
        actual=op.assemble(u,d,item['hash'],replay=True)
        require(actual==read(d/'RESULT.json'),'Bank replay')
        rows[u]=actual['rows'][0]
    result=summarize(rows)
    folder=w.STATE/'blocks'/read(w.RAW/op.UNITS[0]/'RESERVATION.json')['block']
    return dict(block=folder.name,terminal=filehash(folder/'BLOCK_DONE.json'),evidence=evidence,
                review=filehash(Path(__file__)),**result)


if __name__=='__main__':
    try:
        slots.q.apply_profile()
        data=inspect()
        path=w.STATE/'inspections'/('call-verified-'+data['block']+'.json')
        if not path.exists():
            freeze(path,data)
        require(read(path)==data,'Earlier review differs')
        print('Call control receipts verified locally',len(data['evidence']))
    finally:
        freeze(w.STATE/'overhead'/(str(time.time_ns())+'.json'),
               dict(at=now(),kind='Call control verification',cpu_seconds=time.process_time()))
