"""Do the passing controls hold over one thousand panels?
DESIGN CHECK (2026-12-23)
Lessons read: LESSONS sections 2 through 5 and CONTROLS section 1.
Gates, null/alternative/direction: a broken join under the null can cause a false positive.
Reversed key order under the alternative risks a false negative.
The failure direction for a lower bound that is too high is false retention.
Check source pins, timing, labels and invented positive cases.
Verdict bands per arm, exhaustive: reject bad keys, withhold thin or
undocumented contrasts, otherwise report descriptions with no decision.
"""
from pathlib import Path
import numpy as np
import pandas as pd
from . import week16 as w, week16_reserve as ctl
from .week15 import require,digest
from runners.stage14.common import filehash,read,REPO,freeze,atomic,now

UNIT="R4-DEEP-BANKS"

import importlib
import math
import psutil
import time
from . import week16_bank as bank,week15_f22_precision as history
from . import week15_r4_overlay as overlay,week14_history as original,week15_f22_banks as old
from . import week15 as earlier

PARTS=tuple(UNIT+'-part'+str(i) for i in range(5))
BANKS=('WASH-1-cal','WASH-3-cal','PERSON-1-cal','ROOM-1-cal','REPAIR-1-cal','PERSON-2-cal')
LIMIT=('Calibration is a property of a particular simulation. The enlarged bank cannot replace a failed '
       'initial control or change a registered position. The game rerun holds the original selected models '
       'fixed. Both earlier history comparisons remain quarantined.')


def module(name):
    return importlib.import_module('runners.drive.cards.week16_'+name.lower().replace('-','_'))


def stripe(code):
    return range(200+PARTS.index(code),1000,len(PARTS))


def original_bank(name):
    home=w.completed(name)
    ref=read(home/'RESERVATION.json')['review']
    review=w.STATE/'reviews'/ref['review']
    term=read(home/'COMPLETE.json')
    require(filehash(review)==term['review']==ref['hash'] and term['unit']=='W16-'+name,
            'Bank review identity')
    return home,review,term['review']


def inputs(u):
    code=u.removeprefix('W16-')
    require(code in (*PARTS,UNIT),'Not an R4 task')
    paths=ctl.inputs(UNIT,'W16-'+UNIT)+[Path(bank.__file__),w.DESIGN/'CALIBRATION.md',
            REPO/'tools/week16_deep.py',REPO/'docs/exchange/r48/W15-F22-OVERLAY-precision.csv',
            Path(history.__file__),Path(original.__file__),Path(overlay.__file__)]
    passing=set()
    for name in w.CALS:
        home,review,_=original_bank(name)
        paths.extend([home/'COMPLETE.json',home/'RESULT.json',home/'CHECKS.json',review])
        if read(home/'RESULT.json')['qualified']:
            passing.add(name)
            pins=read(review)['pins']
            op=module(name)
            files=[Path(op.__file__),Path(bank.__file__),w.DESIGN/'CALIBRATION.md',*op.inputs('W16-'+name)]
            require(all(filehash(p)==pins[str(p.resolve())] for p in files),'Parent calibration changed')
            paths.extend(files)
    require(passing==set(BANKS),'Bank qualification roster')
    if code in (UNIT,PARTS[0]):
        paths.extend([Path(m.__file__) for m in (history,overlay,original,old,earlier)])
        paths.extend(history.inputs())
    if code==UNIT:
        for part in PARTS:
            d=w.completed(part)
            key=read(d/'RESERVATION.json')['review']
            rev=w.STATE/'reviews'/key['review']
            require(filehash(rev)==key['hash']==read(d/'COMPLETE.json')['review'] and
                    read(rev)['pins'][str(Path(__file__).resolve())]==filehash(Path(__file__)),
                    'Different partition implementation')
            paths.append(rev)
    return paths


def fixture(u):
    ids=[i for p in PARTS for i in stripe(p)]
    require(sorted(ids)==list(range(200,1000)) and len(ids)==len(set(ids)),'Coverage')
    for i in (50,51):
        rows=[{'a':bank.observed(0,k<i),'b':bank.observed(.1,k<800)} for k in range(1000)]
        require(bank.summarize(rows,['a'],['b'],{'a':10},0)['qualified']==(i==50),'Scaled cutoff')
    require(all(module(k).fixture('W16-'+k) for k in BANKS),'Panel fixtures')
    return dict(coverage=len(ids),original=bank.fixture(),history=history.fixture(u),boundary=True)


def read_panel(path,token,i,op):
    rec=read(path)
    data=rec['result']
    require(rec['i']==i and rec['token']==token and rec['checksum']==digest(data)
            and set(data)==set(op.NULLS)|set(op.DOSES)
            and all(type(v['call']) is bool and math.isfinite(v['point']) for v in data.values()),
            'Invalid cell')
    return data


def partition(code,d,token,replay):
    ordinals=stripe(code)
    counts=[]
    total=0
    for name in BANKS:
        op=module(name)
        if not replay:
            ctx=op.prepare()
        for i in ordinals:
            p=d/f'cell-{name}-{i:04d}.json'
            if not replay:
                cpu=time.process_time()
                wall=time.perf_counter()
                value=op.panel(i,ctx)
                freeze(p,dict(i=i,token=token,checksum=digest(value),result=value,
                              cpu=time.process_time()-cpu,wall=time.perf_counter()-wall,
                              rss=psutil.Process().memory_info().rss))
            read_panel(p,token,i,op)
            total+=1
            if not replay and (total%20==0 or name=='PERSON-2-cal'):
                atomic(d/'STAGE.json',dict(stage=name,at=now(),completed=total,target=960,ordinal=i))
        counts.append(dict(bank=name,n=len(ordinals)))
    if code==PARTS[0]:
        if not replay:
            atomic(d/'STAGE.json',dict(stage='raw history',at=now(),completed=total,target=960))
        audit=history.assemble('F22-OVERLAY-precision',d,token,replay)
        import json
        audit=json.loads(json.dumps(audit,allow_nan=False))
        if not replay:
            freeze(d/'cell-history.json',dict(token=token,value=audit,checksum=digest(audit)))
        require(read(d/'cell-history.json')==dict(token=token,value=audit,checksum=digest(audit)),
                'History replay mismatch')
    return dict(sample=total,rows=counts,limit=LIMIT,part=code)


def combine(d,token,replay):
    parts={part:w.completed(part) for part in PARTS}
    keys={p:read(home/'COMPLETE.json')['review'] for p,home in parts.items()}
    for p,home in parts.items():
        require(read(home/'RESULT.json')==partition(p,home,keys[p],True),'Partition replay')
    banks=[]
    for name in BANKS:
        op=module(name)
        src,_,oldkey=original_bank(name)
        panels=[read_panel(src/f'cell-{i:04d}.json',oldkey,i,op) for i in range(200)]
        prior=read(src/'RESULT.json')
        def summarize():
            return bank.summarize(panels,op.NULLS,op.DOSES,op.NULLS,op.SENSITIVITY)
        require(all(v==prior[k] for k,v in summarize().items()) and prior['qualified'],'Original bank mismatch')
        for i in range(200,1000):
            p=PARTS[(i-200)%len(PARTS)]
            panels.append(read_panel(parts[p]/f'cell-{name}-{i:04d}.json',keys[p],i,op))
        value=dict(bank=name,**summarize())
        path=d/('cell-'+name+'.json')
        if not replay:
            freeze(path,dict(token=token,checksum=digest(value),value=value))
        require(read(path)==dict(token=token,checksum=digest(value),value=value),'Joined result')
        banks.append(value)
    audit=read(parts[PARTS[0]]/'cell-history.json')['value']
    if not replay:
        freeze(d/'cell-history.json',dict(token=token,checksum=digest(audit),value=audit))
    require(read(d/'cell-history.json')==dict(token=token,checksum=digest(audit),value=audit),'History summary')
    return dict(sample=6000,rows=banks,history=audit,limit=LIMIT,retain=False)


def assemble(u,d,token,replay=False):
    code=u.removeprefix('W16-')
    if code==UNIT:
        return combine(d,token,replay)
    return partition(code,d,token,replay)
