"""R2. Whole naturalistic recording inventory, paired VAD and acoustic coverage.
DESIGN CHECK (2026-12-27)
Lessons read: LESSONS sections 2 to 5 and CONTROLS sections 1 and 6.
Gates, null/alternative/direction: under the null partner leakage can bias
coverage in the positive direction. Under the alternative missing activity
lowers usable support. Keep empty recordings and remove contested frames.
Verdict bands per arm, exhaustive: reject changed bytes or a bad assignment,
count unsupported clocks, preserve every pair and review aggregate checks only.
"""
from collections import Counter, defaultdict
from hashlib import sha256
from io import BytesIO
from pathlib import Path
import struct
import numpy as np
from scipy.io import wavfile
from scipy.signal import resample_poly

from runners.stage14.common import read, now, freeze, atomic, filehash
from . import week17_r2_base as base, week17_r2_signal as signal
from . import week17_prompt_keys as prompts, week17_seamless_timing as timing
from .week15 import require, digest

view = timing.view
UNITS = ['W17-R2-naturalistic-'+str(j) for j in range(1,6)]
PARENTS = base.PARENTS + ['SOCIAL-1']
RAM, FORECAST, CHUNK = 6, 35000, 64


def partition(keys):
    pairs = defaultdict(list)
    for key in keys:
        session, _, _ = prompts.join(key)
        pairs[session].append(key)
    ordered = []
    for session in sorted(pairs):
        pair = tuple(sorted(pairs[session]))
        require(len(pair)==2 and prompts.join(pair[0])[2]!=prompts.join(pair[1])[2], 'Unpaired side')
        ordered.append(pair)
    return [ordered[k::len(UNITS)] for k in range(len(UNITS))]


def index(file,kind):
    out = {}
    for record in read(file)['files']:
        p = Path(record['path'])
        if p.parts[2:4] != ('raw','naturalistic') or p.parent.name != kind:
            continue
        require(p.parts[:2]==('open',file.parent.name) and view.sup.safe(record['path'])
                and p.suffix==('.wav' if kind=='audio' else '.jsonl')
                and len(record['sha256'])==64 and p.stem not in out, 'Changed naturalistic manifest')
        out[p.stem] = record
    return out


def layout(u):
    _,_,text,audio = prompts.source_paths()
    a,v = index(audio,'audio'),index(text,'vad')
    require(len(a)==93620 and set(a)==set(v) and sum(z['bytes'] for z in a.values())==3718219503560,
            'Incomplete naturalistic pairing')
    work = partition(a)
    require([len(b) for b in work]==[9362]*5, 'Partition size')
    selected = work[UNITS.index(u)]
    return (selected, {k:a[k] for p in selected for k in p},
            {k:v[k] for p in selected for k in p}, audio.parent.resolve(),text.parent.resolve())


def inputs(u):
    require(u in UNITS, 'Unknown partition')
    return [*base.pins('R2_SEAMLESS.md'),*prompts.source_paths(),
            *(Path(m.__file__) for m in (signal,prompts,prompts.graph,prompts.bind,
                                          timing,view,view.h,view.audit,view.sup)),
            Path(view.__file__).with_name('week16_inventory.py')]


def samples(data):
    # A valid RIFF container may carry no samples. Preserve that disposition.
    raw = BytesIO(data)
    if len(data)<19258:
        riff,extent,tag=struct.unpack('<4sI4s',raw.read(12))
        require(riff==b'RIFF' and tag==b'WAVE' and extent+8==len(data),'Short WAV extent')
        while raw.tell()+8<=len(data):
            kind,n=struct.unpack('<4sI',raw.read(8))
            require(raw.tell()+n<=len(data),'Short WAV bounds')
            if kind==b'data' and n==0:
                hz,y=wavfile.read(BytesIO(data))
                require(hz==48000 and y.ndim==1 and len(y)==0,'Invalid empty channel')
                return 0,None,None
            raw.seek(n+(n&1),1)
        raw.seek(0)
    else:
        fmt=view.h.metadata(raw,len(data))
        require(fmt in ((3,1,48000,32),(1,1,48000,16)),'Waveform format')
        raw.seek(0)
    rate,y=wavfile.read(raw)
    require(rate==48000 and y.ndim==1 and y.dtype in (np.dtype('int16'),np.dtype('float32')),
            'Native rate or format')
    if not len(y):
        return 0,None,None
    if y.dtype==np.dtype('int16'):
        clipped=np.flatnonzero((y==-32768)|(y==32767))//6
        y=y.astype(np.float32)/32768.
    else:
        require(np.isfinite(y).all(),'Nonfinite WAV')
        clipped=np.flatnonzero((y<=-1)|(y>=1))//6
    return len(y),resample_poly(y,1,6).astype(float),clipped


def channel(root,item):
    path = (root/Path(*Path(item['path']).parts[2:])).resolve()
    require(path.is_relative_to(root) and path.stat().st_size==item['bytes']<=874368058,
            'Invalid source extent')
    data = path.read_bytes()
    require(len(data)==item['bytes'] and sha256(data).hexdigest()==item['sha256'],'Audio checksum')
    return samples(data)


def analyze(signals, audio):
    counts=Counter(sides=2,empty=sum(not n for _,n in signals.values()),
                   no_activity=sum(not v for v,_ in signals.values()))
    if counts['empty'] or counts['no_activity']:
        counts['unsupported_pairs']=1
        return counts
    for rows,n in signals.values():
        if any(not (-.1<=a['start']<=a['end']<=n/48000+.25) for a in rows):
            counts['clock_excluded']=1
            return counts
    spans,raw=timing.turns(signals,'pair',0)
    if not spans:
        counts['unsupported_pairs']=1
        return counts
    for j,(x,clip) in audio.items():
        require(len(x)==(signals[j][1]+5)//6,'Resampling clock')
        times=[((s.start+5)//6,s.stop//6) for s in spans if s.person==j and (s.start+5)//6<s.stop//6]
        mask=[(s[3]//6,(s[6]+5)//6) for s in raw if s[2]!=j]
        counts.update(signal.measure(x,times,mask,clip))
    return counts


def fixture(u):
    require(u in UNITS,'Unknown group')
    raw=BytesIO()
    wavfile.write(raw,48000,np.zeros(0,dtype=np.float32))
    require(samples(raw.getvalue())[0]==0,'Empty channel')
    x=np.cos(np.arange(16000)*.2)
    pair={0:([dict(start=0.,end=1.)],96000),1:([dict(start=1.,end=2.)],96000)}
    wave={j:(x,[]) for j in pair}
    require(analyze(pair,wave)['active_spans']==2 and
            analyze({0:pair[0],1:pair[0]},wave)['active']==0 and
            analyze({0:pair[0],1:([],96000)},wave)['unsupported_pairs']==1,'VAD boundaries')
    return dict(empty=True,overlap=True,signal=signal.fixture())


def measure(batch,a,v,aroot,vroot):
    counts = Counter()
    for pair in batch:
        signals, audio = {}, {}
        for j,key in enumerate(pair):
            rows = view.lines(view.payload(vroot,v[key]))
            n,x,clips=channel(aroot,a[key])
            signals[j]=(rows,n)
            audio[j]=(x,clips)
        counts.update(analyze(signals,audio))
        del x,clips,audio
    return dict(counts)


def assemble(u,d,token,replay=False):
    work,a,v,aroot,vroot=layout(u)
    total = Counter()
    cells=0
    for start in range(0,len(work),CHUNK):
        batch=work[start:start+CHUNK]
        signature=digest([[a[k]['sha256'],v[k]['sha256']] for pair in batch for k in pair])
        p=d/f'cell-{start:05d}.json'
        if not replay:
            counts=measure(batch,a,v,aroot,vroot)
            body=dict(token=token,offset=start,source=signature,totals=counts)
            freeze(p,dict(body=body,checksum=digest(body)))
        receipt=read(p)
        body=receipt['body']
        require(body['token']==token and body['source']==signature and body['offset']==start
                and receipt['checksum']==digest(body),'Changed chunk')
        c=Counter(body['totals'])
        require(c['sides']==2*len(batch)==c['signals']+2*(c['unsupported_pairs']+c['clock_excluded'])
                and 0<=c['triples']<=c['active']<=c['candidate']
                and c['active_spans']<=c['spans'],'Lost sides or frames')
        total.update(c)
        cells+=1
        atomic(d/'WORK.json',dict(at=now(),checked=total['sides'],planned=2*len(work),replay=replay))
    require(len(list(d.glob('cell-*.json')))==cells and total['sides']==18724,'Incomplete partition')
    return dict(unit=u,sample=total['sides'],rows=[dict(checked=True,release=False)],
                summary=dict(total),limit='Recordings can repeat. No outcome, rank or speaker claim.')
