"""W20 CHECK20, independent implementation.
DESIGN CHECK (2026-12-29)
Lessons read: LESSONS §§2–5, CONTROLS §6.
Gates, null/alternative/direction:
Under the null of equivalent implementations differences vanish. Under
the alternative a scale, lag, coding or identity error yields a mismatch,
in either direction. Reversing coding can create false support. A misplaced
trial or incomplete sample can erase support or leak an adjacent choice.
Verdict bands per arm, exhaustive:
Require source, prior membership, bootstrap count and score dimensions to
agree exactly, and absolute numeric discrepancies strictly below 1e-8.
Any disagreement holds the row. Non-finite or partial draws are invalid.
"""
import math
import csv, hashlib, io, json, re, zipfile
from pathlib import Path
import numpy as np
from scipy import fft
from scipy.io import wavfile
from .week20_source import path,pin,entries,meta,history,controls
from .week20_gate import LOCAL,STAGE,DEF,DESIGN,need,read,sha,completed,tick,admissible
from . import week20_geometry as geometry

FILES=DEF+['week20_geometry.py','../../../docs/design/stage-15/week20/TRANSFER.md']
HUMAN=True
PEAK=6
ADAPTER='_handoffs/repo-requests/DC-20261226-R48/adapter/audio48.py'
PIN='1d2fca7f6407b9f70d84b85e02e21f51d27e8655a4ab8dbe3e80bed74cd5be42'
FIELDS=('duration_s rms_db peak_db crest_factor zcr_mean zcr_std f0_median_hz f0_iqr_hz '
        'f0_slope_hz_per_s voiced_fraction harmonicity_autocorr_max spectral_centroid_hz '
        'spectral_bandwidth_hz spectral_flatness warmth_tilt_low500_minus_high2k_db attack_rise_time_s').split()


def encode(sr,signal):
    """Independent expression of the archived clip measurement in header order."""
    need(8000<=sr<=192000 and signal.ndim in (1,2) and len(signal)>0,'Clock or channels')
    y=signal.astype(float)
    if signal.dtype.kind in 'iu':
        full=2.**(signal.itemsize*8-1)
        if signal.dtype.kind=='u':y-=full
        y/=full
    if signal.ndim==2:y=y.mean(1)
    need(np.isfinite(y).all(),'Input')
    energy=math.sqrt(np.mean(y*y));top=np.max(abs(y))
    width=round(.04*sr);hop=round(.01*sr)
    blocks=np.lib.stride_tricks.sliding_window_view(np.pad(y,(0,max(0,width-len(y)))),width)[::hop]
    zeros=np.mean(np.diff(np.signbit(blocks)),axis=1)
    level=np.sqrt(np.mean(blocks**2,axis=1))
    start=(level.argmax()-np.argmax(level>=.1*level.max()))*hop/sr if level.max()>0 else np.nan
    x=blocks-blocks.mean(1)[:,None]
    size=fft.next_fast_len(2*width-1,real=True)
    spec=abs(fft.rfft(x*np.hanning(width),size,axis=1,workers=1))**2
    p=spec.mean(0)
    hz=fft.rfftfreq(size,d=1/sr)
    center=band=geometric=tilt=np.nan
    if p.sum()>0:
        center=p@hz/p.sum()
        band=math.sqrt(p@((hz-center)**2)/p.sum())
        geometric=math.exp(np.mean(np.log(p.clip(min=1e-20))))/max(1e-20,p.mean())
        tilt=10*math.log10((p[(hz>0)&(hz<500)].sum()+1e-20)/(p[hz>2000].sum()+1e-20))
    lag=np.arange(math.ceil(sr/650)-1,math.floor(sr/65)+2)
    power=abs(fft.rfft(x,size,axis=1,workers=1))**2
    ac=fft.irfft(power,size,axis=1,workers=1)[:,lag]
    sums=np.c_[np.zeros(len(x)),np.cumsum(x*x,axis=1)]
    denom=sums[:,width-lag]*(sums[:,[-1]]-sums[:,lag])
    ac=np.clip(ac/np.sqrt(denom.clip(min=1e-24)),-1.,1.)
    maxima=(ac[:,1:-1]>ac[:,:-2]) & (ac[:,1:-1]>=ac[:,2:])
    peaks=np.where(maxima,ac[:,1:-1],-1.)
    valid=level>=max(1e-5,.01*level.max())
    maxima=peaks.max(1)
    harm=maxima[valid].max(initial=-1.)
    if harm<=-1.:harm=np.nan
    voiced=valid & (maxima>=.55)
    hits=np.flatnonzero(voiced)
    median=span=slope=np.nan
    if hits.size:
        close=peaks[hits]>=np.maximum(.55,.93*maxima[hits,None])
        j=1+close.argmax(1)
        left,mid,right=(ac[hits,j+d] for d in (-1,0,1))
        interp=lag[j]+.5*(left-right)/np.minimum(left-2*mid+right,-1e-12)
        pitches=sr/interp
        lo,median,hi=np.quantile(pitches,[.25,.5,.75]);span=hi-lo
        if len(hits)>1:
            t=(hits-hits.mean())*hop/sr
            slope=t@pitches/(t@t)
    return np.array([len(signal)/sr,20*math.log10(max(energy,1e-12)),20*math.log10(max(top,1e-12)),
                     top/energy if energy else np.nan,zeros.mean(),zeros.std(),median,span,slope,voiced.mean(),
                     harm,center,band,geometric,tilt,start])


def fixture():
    for sr in (16000,44100):
        a=np.rint(np.sin(2*math.pi*220*np.arange(sr)/sr)*16384).astype('int16')
        v=encode(sr,a)
        need(len(v)==16 and abs(v[6]-220)<1 and abs(v[11]-220)<2 and v[9]==1 and
             np.allclose(v,encode(sr,np.column_stack([a,a]))),'Tone')
        m=encode(sr,np.zeros(80,dtype=np.int16))
        need(m[9]==0 and np.isnan(m[[6,15]]).all(),'Silent clip')
    return controls()


def authorize():
    tier=read(STAGE/'R1.json')
    return tier['tier']=='R1' and tier['complete'] is True and tier['verified'] is True and controls()


def parent(k):
    need(k in geometry.SIZES,'Source')
    r=read(STAGE/'R1.json')
    row=r['sources'][k]
    a=completed('acoustic-'+k)
    b=completed('readback-'+k)
    need(row['eligible'] and row['depths']==[200,1000,2000] and row['verified']
         and row['parent']==sha(LOCAL/('acoustic-'+k)/'BLOCK_DONE.json')
         and b['eligible'] and b['source']==a['source']==k and a['draws']==2000 and
         a['candidate']==sha(LOCAL/('acoustic-'+k)/'CANDIDATE.json'),'Parent eligibility')
    return dict(source=admissible(k),parent=row['parent'],deep=sha(STAGE/'R1.json'))


def review(args):
    k,=args
    need(k!='a2' and sha(path(ADAPTER))==PIN,'Adapter identity')
    need(meta('a2','SCHEMA.json')['schema']['fields'][3:]==FIELDS,'Different feature space')
    return dict(source=parent(k),projection=parent('a2'),files=[r['sha256']for r in entries(k)])


def execute(d,rec):
    k,=rec['args']
    files={Path(row['path']).name:pin(row) for row in entries(k)
           if row['path'].endswith(('.zip','manifest.csv','.jsonl'))}
    archive,=[p for n,p in files.items() if n.endswith('.zip')]
    seen=set();a=[];b=[];kept=[];vectors=[]
    with zipfile.ZipFile(archive) as z:
        if k=='crema':
            rows=[json.loads(l) for l in files['WAV_MANIFEST.jsonl'].read_text().splitlines()]
        elif k=='ravdess':
            rows=[dict(member=m) for m in z.namelist()
                  if re.fullmatch(r'03-01-\d\d-\d\d-\d\d-\d\d-\d\d.wav',Path(m).name)]
        else:
            with files['wav_manifest.csv'].open(encoding='utf-8-sig',newline='')as f:rows=list(csv.DictReader(f))
        for i,r in enumerate(rows):
            name=r['member'];buf=z.read(name);digest=hashlib.sha256(buf).hexdigest()
            if k!='ravdess':need(digest==r.get('sha256',r.get('wav_sha256')),'Member')
            if digest in seen:continue
            seen.add(digest)
            if k=='crema':person,sentence=Path(name).stem.split('_')[:2]
            elif k=='ravdess':
                chunks=Path(name).stem.split('-');person,sentence=chunks[-1],chunks[4]
            else:person,sentence=r['speaker_token'],r.get('sentence_code','')
            a.append(person);b.append(sentence)
            sr,signal=wavfile.read(io.BytesIO(buf))
            v=encode(sr,signal)
            kept.append(np.isfinite(v).all())
            vectors.append(v)
            if i%100==0:tick(d,'common clip measurements',i)
    who=np.unique(a,return_inverse=True)[1].ravel()
    script=np.unique(b,return_inverse=True)[1].ravel()
    eligible=np.array(kept,dtype=bool)
    mask=LOCAL/('islands-'+k)/'work/support.npz'
    need(sha(mask)==completed('islands-'+k)['mask'],'Changed mask')
    with np.load(mask,allow_pickle=False)as orig:
        need(np.array_equal(who,orig['group']) and np.array_equal(script,orig['script']),'Ordering')
    u=set(who)
    passed=bool(u==set(who[eligible]) and history(u,[u] if k in ('ravdess','crema')else [],[u]))
    out=d/'work/utterance.npz'
    if passed:
        np.savez(out,actors=who[eligible],scripts=script[eligible],data=np.array(vectors)[eligible])
    return dict(source=k,rows=int(eligible.sum()),original=len(who),eligible=passed,
                release=False,human_fold=True,frame=sha(out) if passed else None)
