"""Replay the independent SPSS walk after normalizing numeric missing values.
DESIGN CHECK (2026-12-24)
Lessons read: LESSONS sections 2 to 5 and CONTROLS sections 1 and 6.
Gates, null/alternative/direction: zero imputation can create a false positive
under the null or falsely depress recovery under the alternative. Missing
terms must remove only the linked contrast requiring them. Preserve time gaps.
Verdict bands per arm, exhaustive: reject ambiguous keys or nonnumeric types,
hold unsupported terms and require independent agreement before release.
"""
from pathlib import Path
import numpy as np
from runners.stage14.common import REPO,freeze,read
from . import week17_check_nonfung_1 as first, week17 as w
from .week15 import digest,require


def inputs(u):
    return [*first.inputs(u),Path(first.__file__),REPO/'tools/week17_diary_retry.py',
            REPO/'tests/test_week17_diary_retry.py',w.DESIGN/'NONFUNG_READER_REPAIR.md',
            *(w.RAW/u/(s+'.json') for s in ['COST','RESERVATION','FAILED','EXECUTE_JOB_USAGE'])]


def normalize(rows):
    for row in rows:
        for field,value in row.items():
            if field in ('id','couple'):
                require(str(value).strip().lower() not in ('','none','nan','null'), 'Missing key')
            elif value is None and field!='trial':
                row[field] = np.nan
            else:
                require(isinstance(value,(int,float,np.number)), 'Unexpected numeric type')
                if field=='trial':
                    require(np.isfinite(value),'Missing trial')


def missing_fixture():
    origin=dict(id='1',couple='4',trial=1,hassle_a=1,angr=4,down=3,MoNA=1,nerv=2,MOclose=3,speak=0)
    cases=[origin,dict(origin,trial=2,speak=None),dict(origin,trial=4)]
    normalize(cases)
    tables=first.collect('couple',cases)
    require(len(tables['MOclose'])==1 and not tables['speak'],'Scope or gap')
    cases[1]['speak']=0
    require(len(first.collect('couple',cases)['speak'])==1,'Zero dropped')
    cases[0]['angr']=None
    normalize(cases)
    require(not any(first.collect('couple',cases).values()),'Missing source retained')
    return dict(kept_other=True,zero_preserved=True,gap_preserved=True)


def fixture(u):
    return dict(previous=first.fixture(u),missing=missing_fixture())


def records():
    data=first.records()
    normalize(data['couple'])
    return data


def assemble(u,d,token,replay=False):
    require(u=='W17-CHECK17-NONFUNG-1' and first.m.gate.barrier()['NONFUNG-1']['passed'],'Calibration')
    if not replay:
        rows=first.trial(records())
        freeze(d/'cell-separate.json',dict(review=token,rows=rows,identity=digest(rows)))
    return first.assemble(u,d,token,replay=True)
