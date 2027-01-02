"""W-only identity and clock-preserving 250 ms features. No alignment or ratings.
DESIGN CHECK (2026-12-30)
Lessons read: LESSONS §§2–5 and CONTROLS §6.
Gates, null/alternative/direction:
Under the null the two calculations agree. Under the alternative, leakage
or duplication inflates support, missing speakers or a sign change can
erase real signal. Require a corruption witness for both directions.
Verdict bands per arm, exhaustive:
Pass only for exact membership and finite differences strictly below 1e-8.
All other outcomes hold the affected check. No release or admission follows.
"""
import hashlib
import numpy as np
from pathlib import Path
from scipy.io import wavfile
from .week7_icsi_recordings import decode_sphere
from .week21_run import REPO
from . import week20_bursts as burst
from . import week21_bank as bank
from . import week21_bind as bind
from .week21_run import need,read,sha,freeze,atomic,now,LOCAL
FILES=bank.FILES+['week20_bursts.py','week21_bind.py','week7_icsi_recordings.py','../../../docs/design/stage-15/week21/HEADSETS.md']
DECODER=REPO/'.agent-state/drive-20261115/week7-phase1/icsi-decoder/sph2pipe.exe'
EXPECTED='cc9cd514a31122f2dbba6f7b18c3aa6f6e55819ee64c7e61ad8edef5e32ede35'
PEAK=4
HUMAN=False
SIZE={'icsi':468,'ami':288}

def members(k):
    src=bind.base_sources(k)[0]
    need(src['status']==('held' if k=='icsi' else 'needs-curator'),'Changed edition')
    records=[e for e in src['local_files'] if e.get('assigned_in_annotation_metadata') is True]
    required=set(src['coverage']['required_channel_paths'])
    need(len(records)==len(set(i['path'] for i in records))==SIZE[k] and all(
        '/'.join(Path(e['path']).parts[-2:]) in required and e['path'].startswith('open/'+k+'-close-talk/') for e in records),'Official channels only')
    return records

def review(args):
    k,idx=args
    need(k in SIZE and str(int(idx))==idx and 0<=int(idx)<3,'Shard')
    if k=='icsi':need(sha(DECODER)==EXPECTED,'SPHERE decoder')
    records=members(k)[int(idx)::3]
    return dict(source=k,count=len(records),inventory=hashlib.sha256(''.join(x['sha256'] for x in records).encode()).hexdigest(),
                binding=sha(LOCAL/'bind-voice/BLOCK_DONE.json'),align=False)

def fixture():
    return bool(burst.fixture() and not burst.windows(16000,np.zeros(8000)) and
        all(sorted(x for part in range(3) for x in range(part,n,3))==list(range(n)) for n in SIZE.values()))

def windows(rate,x,dest):
    frames=len(x);ch=1 if x.ndim==1 else x.shape[1]
    need(rate>=8000 and rate%8==0 and ch in (1,2) and frames>0,'Wave header')
    if ch!=1:return dict(status='stereo_hold',frames=frames,channels=ch,rate=rate)
    offsets=[];values=[];forms=[]
    for begin in range(0,frames,rate*30):
        sig=x[begin:begin+rate*30+rate//4]
        need(np.isfinite(sig).all(),'Nonfinite signal')
        for start,features,z in burst.windows(rate,sig):
            if start>=16000*30:continue
            offset=begin*16000//rate+int(start)
            need((offset+4000)*rate<=frames*16000+rate,'Truncated island')
            offsets.append(offset);values.append(features);forms.append(z)
    need(not offsets or (np.diff(offsets)>0).all(),'Duplicate tick')
    np.savez_compressed(dest,offset=np.asarray(offsets,dtype=np.int64),
               features=np.asarray(values,dtype=np.float32).reshape(-1,16),
               formants=np.asarray(forms,dtype=np.float32).reshape(-1,4))
    return dict(status='clock_unjoined',frames=frames,rate=rate,channels=ch,
                ticks=len(offsets),product=sha(dest))

def execute(d,rec):
    k,idx=rec['args']
    records=members(k)
    receipts=[]
    for ix in range(int(idx),len(records),3):
        e=records[ix];out=d/'work'/f'{ix:05}.npz'
        if k=='icsi':
            need(sha(DECODER)==EXPECTED,'Decoder drift')
            x,rate=decode_sphere(bind.prior.path(e['path']),e,DECODER)
        else:
            rate,x=wavfile.read(bind.prior.pin(e))
        proof=windows(rate,x,out)
        del x
        proof.update(index=ix,input=e['sha256'])
        freeze(out.with_suffix('.json'),proof)
        receipts.append(sha(out.with_suffix('.json')))
        atomic(d/'STEP.json',dict(at=now(),completed=len(receipts),expected=rec['parameters']['count']))
    return dict(source=k,receipt_pins=receipts,clock_joined=False,release=False,human_fold=False)
