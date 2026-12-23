"""Shared custody and restart checks for the second December 23 instruction.
DESIGN CHECK (2026-12-23)
Lessons read: LESSONS sections 2 through 5 and CONTROLS section 1.
Gates, null/alternative/direction: a broken join under the null can cause a false positive.
Reversed key order under the alternative risks a false negative.
The failure direction for a lower bound that is too high is false retention.
Check source pins, timing, labels and invented positive cases.
Verdict bands per arm, exhaustive: reject bad keys, withhold thin or
undocumented contrasts, otherwise report descriptions with no decision.
"""
import os
from pathlib import Path
import numpy as np
from . import week16 as w,week16_r46 as core
from .week15 import require,digest
from .week16_inventory import safe
from runners.stage14.common import REPO,read,filehash,atomic,freeze,now

rng=core.rng
entry=core.entry
averages=core.averages


def root():
    base=Path(os.environ['SOUNDING_LINE_DATA_ROOT'])
    require(base.is_absolute(),'Archive root')
    return base.resolve(strict=True)


def archive(key):
    require(safe(key),'Invalid archive key')
    p=root()/'open'/key
    require(p.is_dir() and p==p.resolve(strict=True),'Archive moved')
    return p


def checked(home,rec):
    p=root()/rec['path']
    require(safe(rec['path']) and p.is_relative_to(home) and p.resolve(strict=True)==p
            and p.stat().st_size==rec['bytes'] and filehash(p)==rec['sha256'],'Payload changed')
    return p


def inputs(unit,u):
    require(unit in w.BEFORE_ATTENTION and u=='W16-'+unit,'Operator mismatch')
    return [Path(__file__),Path(core.__file__),Path(__file__).with_name('week16_inventory.py'),
            w.DESIGN/(unit+'.md')]


def assemble(unit,d,token,replay,cells,limit):
    rows=[]
    diagnostics={}
    for name,func in cells.items():
        path=d/('cell-'+name+'.json')
        if not replay:
            atomic(d/'STAGE.json',dict(stage=name,at=now(),completed=len(diagnostics)))
            estimates=func()
            require(estimates,'No supported contrasts')
            core.validate(estimates,{r['label'] for r in estimates})
            check=core.panel_check([unit,name],min(estimates[0]['clusters'],512))
            value=dict(rows=estimates,check=check)
            freeze(path,dict(token=token,value=value,sha=digest(value)))
        record=read(path)
        value=record['value']
        require(record['sha']==digest(value) and record['token']==token,'Checkpoint change')
        if replay:
            require(core.panel_check([unit,name],min(value['rows'][0]['clusters'],512))==value['check'],
                    'Panel replay')
        diagnostics[name]=value['check']
        rows.extend(value['rows'])
    core.validate(rows,{r['label'] for r in rows})
    return dict(sample=2000,rows=rows,panels=diagnostics,limit=limit,retain=False)
