"""DERIVE-candor. Full-duration acoustic feature and repeat-call support.
DESIGN CHECK (2026-12-25)
Lessons read: LESSONS sections 2 to 5 and CONTROLS sections 1 and 6.
Gates, null/alternative/direction: zeroing missing pitch may increase apparent
group separation under a null. Under an alternative, singleton centering
deletes the signal. Preserve the mask and require repeated usable speakers.
Verdict bands per arm, exhaustive: stop on custody, schema or clock drift.
Hold unsupported scopes and report no response information or fitted value.
"""
from collections import defaultdict,Counter
from pathlib import Path
import os
import numpy as np
from runners.stage14.common import REPO,now,atomic,freeze,read,filehash
from .week15 import require,digest
from . import week17_video_support as v,week17_observed_bank as controls

w,c,clock=v.w,v.c,v.clock
PARENTS=[w.HOLM,'DERIVE-bind','DERIVE-1-cal','SOCIAL-bind']
UNITS=['W17-DERIVE-candor-acoustic-coverage']
MEMORY,FORECAST=6,360
DOC=w.DESIGN/'CALL_VOICE.md'
CHANNELS=['f0','jitter','log_energy','shimmer','onset_strength','is_speaking']
ENDPOINTS=['pre_affect','affect','arousal','how_enjoyable','i_like_you','you_like_me',
           'i_think_your_status','you_think_my_status']


def sources():
    return v.inputs(v.UNITS[0])+[DOC,Path(v.__file__),Path(controls.__file__),
            REPO/'tests/test_week17_derive_table.py',controls.metadata()]


def inputs(u):
    require(u in UNITS,'Unknown acoustic scope')
    return sources()


def ready():
    c.home()
    require(v.gate.audit('DERIVE-1')['passed'],'Speech calibration')
    v.graph.host.terminal(v.graph.CLOCK)
    v.auth.engineering(v.graph.UNIT)
    v.auth.engineering(clock.UNITS[0])
    require(filehash(controls.metadata())==read(w.STATE/'reviews'/read(w.RAW/controls.UNITS[0]/
           'RESERVATION.json')['review']['review'])['pins'][str(controls.metadata().resolve())],
           'Provider clarification changed')


def voice(x):
    require(x.ndim==2 and x.shape[1]==6 and np.isin(x[:,5],[0,1]).all() and not np.isinf(x).any(),
            'Measurement encoding')
    if not len(x):
        return
    own=x[x[:,5]==1]
    columns=[a[np.isfinite(a)] for a in own[:,:5].T]
    f,j,e,s,z=columns
    f=f[f>0]
    if min(map(len,(f,j,e,s,z)))<2:
        return
    pitch=12*np.log2(f)
    def width(t):
        lo,hi=np.percentile(t,[25,75])
        return hi-lo
    return np.array([np.median(pitch),width(pitch),pitch.std(),np.median(j),
                     np.median(s),width(e),np.median(z),x[:,5].mean()])


def features(meter,d):
    import pyarrow as pa
    import pyarrow.parquet as pq
    import pyarrow.compute as pc
    c.home()
    root=Path(os.environ['SOUNDING_LINE_DATA_ROOT'])
    data=v.checked(root,meter,'private/candor-w16-acoustics/prosody_seconds.parquet',clock.AUDIO)
    parts=defaultdict(list)
    with pq.ParquetFile(pa.BufferReader(data)) as raw:
        require(raw.metadata.num_rows==7118942,'Edition support')
        stream=controls.Validated(raw)
        names=clock.TIMES+CHANNELS
        for i,batch in enumerate(stream.iter_batches(columns=names,batch_size=65536,use_threads=False)):
            if i%10==0:
                atomic(d/'WORK.json',dict(at=now(),part=i,stage='channel support'))
            require(batch.schema.names==names and not any(a.null_count for a in batch.columns[:3]),'Clock keys')
            a,b=[pc.dictionary_encode(batch.column(i)) for i in (0,1)]
            stamp=clock.seconds(batch.column(2))
            width=len(b.dictionary)
            k=a.indices.to_numpy().astype(np.int64)*width+b.indices.to_numpy()
            order=np.argsort(k,kind='stable')
            block=np.column_stack([stamp]+[pc.cast(q,pa.float64()).to_numpy(zero_copy_only=False)
                                    for q in batch.columns[3:]])
            for row in np.split(order,1+np.flatnonzero(np.diff(k[order]))):
                j,h=divmod(int(k[row[0]]),width)
                pair=a.dictionary[j].as_py(),b.dictionary[h].as_py()
                parts[pair].append(block[row])
    output={}
    for pair in sorted(parts):
        x=np.vstack(parts[pair])
        require(len(np.unique(x[:,0]))==len(x),'Repeated second')
        output[pair]=voice(x[:,1:])
    return output


def audit(d):
    import pyarrow as pa
    import pyarrow.parquet as pq
    root=Path(os.environ['SOUNDING_LINE_DATA_ROOT'])
    meter=v.wc.sealed.ReadBudget(root,maximum=v.wc.sealed.MAX_READ_BYTES//2)
    data=v.checked(root,meter,'private/candor/processed/surveys/survey.parquet',c.EDITION)
    with pq.ParquetFile(pa.BufferReader(data)) as raw:
        require(set(ENDPOINTS)<=set(raw.schema_arrow.names),'Survey descriptors')
        keys=raw.read(columns=clock.KEYS,use_threads=False)
        pairs=list(zip(*(a.to_pylist() for a in keys.columns),strict=True))
    require(c.structure(pairs)==read(c.SHAPE)['sizes'],'Survey key support')
    groups,folds,_=v.graph.link([(i,k,a,int(a>b),int(a<b)) for i,(k,a,b) in enumerate(pairs)])
    cues=features(meter,d)
    require(set(cues)=={(k,a) for k,a,b in pairs},'Voice linkage')
    eligible=[(k,a) for (k,a),x in cues.items() if x is not None]
    count=Counter(a for k,a in eligible)
    repeat=[(k,a) for k,a in eligible if count[a]>=2]
    require(all(np.isfinite(cues[k,a]).all() for k,a in eligible),'Invalid summary')
    return dict(charged=meter.charged,release=False,
        connected=len({groups[k] for k,a in repeat})>=11,people=len({a for k,a in repeat})>=11,
        folds=len({folds[k] for k,a in repeat})==5,support=len(repeat)>=250,
        aligned=True,low_resolution=True)


def fixture(u):
    require(u in UNITS,'Scope')
    a=np.array([[100,1,4,1,3,1],[200,2,7,3,4,1],[np.nan,3,1,np.nan,5,1],
                [999,9,9,9,9,0]],float)
    x=voice(a)
    require(x.shape==(8,) and np.allclose(x[[1,2,3,4,5,6,7]],[6,6,2,2,3,4,.75]),'Scale')
    require(voice(a[1:]) is None,'Pitch support')
    return dict(features=8,coverage=True,release=False)


def assemble(u,d,token,replay=False):
    require(u in UNITS,'Scope')
    path=d/'cell-voice-support.json'
    if not replay:
        try:
            data=audit(d)
            require(audit(d)==data,'Voice support drift')
        except Exception:
            raise ValueError('Private acoustic support held. Check source, fields and alignment on W.') from None
        freeze(path,dict(review=token,data=data,sha=digest(data)))
    row=read(path)
    x=row['data']
    require(row['review']==token and row['sha']==digest(x) and not x['release'] and
            0<2*x['charged']<=v.wc.sealed.MAX_READ_BYTES,'Coverage')
    return dict(unit=u,sample=1,rows=[dict(charged=2*x['charged'],passes=2,release=False)],
        limit='Full-call acoustic support and survey keys on W. No outcome or embedding.')
