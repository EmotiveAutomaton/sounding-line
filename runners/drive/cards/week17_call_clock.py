"""Workstation time grid only. No survey responses or measurements.
DESIGN CHECK (2026-12-25)
Lessons read: LESSONS sections 2 to 5 and CONTROLS sections 1 and 6.
Gates, null/alternative/direction: under the null, bridging a missing
second can inflate synchrony. Under the alternative an incorrect lag can
lower transfer. Match exact seconds and verify both directions.
Verdict bands per arm, exhaustive: refuse drift or disagreement. Hold
incomplete coverage. Keep only a private eligibility flag on full coverage.
"""
from collections import defaultdict
from hashlib import sha256
from pathlib import Path
import os
import numpy as np
from runners.stage14.common import REPO,read,filehash,freeze
from .week15 import require
from . import week17_call_control as c
from tools import week17_call_review as review

w=c.w
PARENTS=c.PARENTS
MEMORY,FORECAST=6,180
UNITS=['W17-DERIVE-2-call4-alignment']
DOC=w.DESIGN/'CALL_CLOCK.md'
HAND=REPO/'tools/week17_call_successor.py'
TEST=REPO/'tests/test_week17_call_clock.py'
AUDIO='ba302eef601500294c50a1947451e1f89c6f79892edaf4fd38994769cb10494b'
KEYS=['conversation_id','user_id','partner_id']
TIMES=['conversation_id','user_id','timedelta']


def sources():
    return c.inputs(c.UNITS[0])+[DOC,HAND,TEST,REPO/'tests/test_week17_call_review.py',
           w.DESIGN/'REVIEW_CALL.md']+[Path(m.__file__) for m in
           (c,review,review.prior,review.prior.hand,review.prior.old)]


def inputs(u):
    require(u in UNITS,'Unknown alignment')
    return sources()+[w.RAW/k/f for k in c.UNITS for f in
            ('CHECKS.json','RESULT.json','COST.json','COMPLETE.json','RESERVATION.json')]


def ready():
    item=review.inspect()
    require(any(item['eligible'].values()) and not item['release'],'No eligible clock')
    return item['eligible']


def seconds(col):
    """Accept integer second offsets or typed durations only. No inferred scaling."""
    import pyarrow as pa
    require(not col.null_count,'Missing time')
    arr=col.to_numpy(zero_copy_only=False)
    if pa.types.is_string(col.type) or pa.types.is_large_string(col.type):
        import pandas as pd
        series=pd.Series(arr)
        require(series.str.fullmatch(r'(?:0 days? )?\d\d:\d\d:\d\d(?:\.0+)?').all(),'Duration format')
        arr=pd.to_timedelta(series,errors='raise').to_numpy()
    if np.issubdtype(arr.dtype,np.timedelta64):
        t=arr.astype('timedelta64[s]')
        require((arr==t).all(),'Off-grid duration')
        vals=t.astype(np.int64)
    else:
        require(pa.types.is_integer(col.type) or pa.types.is_floating(col.type),'Time units')
        require(np.isfinite(arr).all() and (arr==np.floor(arr)).all(),'Off-grid offset')
        vals=arr.astype(np.int64)
    require(((vals>=0)&(vals<2**61)).all(),'Time domain')
    return vals


def origin(left,right):
    """First common 21-second run. Verify with a second, offset-based check."""
    a,b=map(np.sort,(left,right))
    require(all(len(x) and np.all(np.diff(x)>0) for x in (a,b)),'Duplicate or empty side')
    common=np.intersect1d(a,b,assume_unique=True)
    matches=np.flatnonzero(common[20:]-common[:max(len(common)-20,0)]==20)
    first=int(common[matches[0]]) if len(matches) else None
    other=set(b.tolist())
    prior=-2
    count=0
    second=None
    for stamp in a.tolist():
        if stamp not in other:
            continue
        count=count+1 if stamp==prior+1 else 1
        if count==21:
            second=stamp-20
            break
        prior=stamp
    require(first==second,'Timing disagreement')
    return first


def fixture(u):
    import pyarrow as pa
    require(u in UNITS,'Clock part')
    times=seconds(pa.array(list(range(25))))
    require(origin(times,times[2:])==2 and origin(times,np.delete(times,5)) is None,'Missing seconds')
    return dict(ticks=21,history=16,horizons=[1,5],private=True,release=False)


def decode(stream,expected=7118942):
    """Keep side keys and integer seconds only, with bounded batch conversion."""
    import pyarrow.compute as pc
    parts=defaultdict(list)
    require(stream.metadata.num_rows==expected and set(TIMES)<=set(stream.schema_arrow.names),'Clock schema')
    for batch in stream.iter_batches(columns=TIMES,batch_size=65536,use_threads=False):
        require(batch.schema.names==TIMES and not any(x.null_count for x in batch.columns),'Keys')
        a,b=[pc.dictionary_encode(batch.column(i)) for i in (0,1)]
        dates=seconds(batch.column(2))
        width=len(b.dictionary)
        key=a.indices.to_numpy().astype(np.int64)*width+b.indices.to_numpy()
        order=np.argsort(key,kind='stable')
        chunks=np.split(order,1+np.flatnonzero(np.diff(key[order])))
        for section in chunks:
            i,j=divmod(int(key[section[0]]),width)
            pair=a.dictionary[i].as_py(),b.dictionary[j].as_py()
            parts[pair].append(dates[section])
    return {k:np.concatenate(v) for k,v in parts.items()}


def aligned(pairs,parts):
    require({(k,a) for k,a,b in pairs}==set(parts),'Different sides')
    masks=[origin(parts[k,a],parts[k,b]) is not None for k,a,b in pairs if a<b]
    require(2*len(masks)==len(pairs),'One pair per call')
    return all(masks)


def check():
    import pyarrow as pa
    import pyarrow.parquet as pq
    c.home()
    root=Path(os.environ['SOUNDING_LINE_DATA_ROOT'])
    require(root.is_absolute(),'Source root')
    meter=c.graph.sealed.ReadBudget(root,maximum=c.graph.sealed.MAX_READ_BYTES//2)
    def authenticated(relative,h):
        body=meter.reserve(root/'private'/relative).read_bytes()
        require(sha256(body).hexdigest()==h,'Source edition')
        return pa.BufferReader(body)
    try:
        with pq.ParquetFile(authenticated('candor/processed/surveys/survey.parquet',c.EDITION)) as f:
            frame=f.read(columns=KEYS,use_threads=False)
            require(frame.column_names==KEYS and not any(col.null_count for col in frame.columns),'Survey keys')
            pairs=list(zip(*(col.to_pylist() for col in frame.columns),strict=True))
            require(c.structure(pairs)==read(c.SHAPE)['sizes'],'Different components')
        with pq.ParquetFile(authenticated('candor-w16-acoustics/prosody_seconds.parquet',AUDIO)) as f:
            ok=aligned(pairs,decode(f))
    except Exception:
        raise ValueError('Private alignment held. Review layout, key coverage and time units locally.') from None
    return dict(aligned=ok,charged=meter.charged,release=False)


def assemble(u,d,token,replay=False):
    require(u in UNITS,'Unknown job')
    data=check()
    require(0<2*data['charged']<=c.graph.sealed.MAX_READ_BYTES,'Read allowance')
    cell=dict(unit=u,review=token,**data)
    if not replay:
        freeze(d/'cell-alignment.json',cell)
    require(read(d/'cell-alignment.json')==cell,'Clock replay')
    return dict(unit=u,sample=1,rows=[dict(checked=True,release=False)],
        limit='Home-only measurement support. No responses, acoustic values or public tests.')
