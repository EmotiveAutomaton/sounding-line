"""RAVDESS paired views for SPEECH-2. Only the key audit runs before Holm.
DESIGN CHECK (2026-12-22)
Lessons read: LESSONS sections 2 through 5 and CONTROLS section 1.
Gates, null/alternative/direction: under the null mixing scripts or actors
can bias the gain in the positive direction. Under the alternative a
misjoined recording can bias it in the negative direction.
Verdict bands per arm, exhaustive: hold mismatches, skip failed estimators,
describe eligible views only. No independent valence and arousal baseline.
"""
from hashlib import sha256
from io import BytesIO
from pathlib import Path
from zipfile import ZipFile

import numpy as np
from openpyxl import load_workbook
from scipy.io import wavfile
from scipy.signal import resample_poly

from runners.stage14.common import read
from . import week16 as w, week16_audit as audit, week16_support as support
from . import week16_channel_rank as channel, week7_lgh1_sound_v1 as sound
from .week15 import digest, require


KEY='ravdess-audio-validation'
FIELDS=('Filename','Modality','Channel','Emotion','Intensity','Statement','Repetition','Actor')
RATINGS=('PropCorr','UHR','Intensity(Med)','Intensity(M)','Intensity(SD)',
         'Genuineness(Med)','Genuineness(M)','Genuineness(SD)')
SCRIPTS=('Kids','Dogs')
EMOTIONS=('Neutral','Calm','Happy','Sad','Angry','Fearful','Disgust','Surprise')


def sources():
    return [audit.source(KEY,pattern) for pattern in ('Audio_Speech*.zip','*.xlsx')]


def inputs():
    files=sources()
    calibration=w.completed('SPEECH-2-cal')
    return [Path(m.__file__) for m in (sound,channel,channel.rank,channel.bank,channel.calibration)]+[
        Path(__file__),w.DESIGN/'SPEECH_2_RANK.md',*support.pinned([KEY],files),
        *audit.registered('SPEECH-bind',files),*(calibration/f for f in
        ('RESULT.json','CHECKS.json','COMPLETE.json'))]


def expected():
    """The complete design, independent of the observed files and measures."""
    for actor in range(1,25):
        for s,statement in enumerate(SCRIPTS,1):
            for e,emotion in enumerate(EMOTIONS,1):
                for i,intensity in enumerate(('Normal','Strong'),1):
                    if e==1 and i==2:
                        continue
                    for r in (1,2):
                        key=f'03-01-{e:02d}-{i:02d}-{s:02d}-{r:02d}-{actor:02d}.wav'
                        yield key,('AO','Speech',emotion,intensity,statement,f'R{r}',f'A{actor}')


def actor_plan():
    hashes={i:sha256(f'W16|RAVDESS|{i:02d}'.encode()).hexdigest() for i in range(1,25)}
    return {i:int(h,16)%5 for i,h in hashes.items()}


def verify_plan(plan,bound):
    require(set(plan)==set(range(1,25)),'Incomplete actor roster')
    entries=sorted((sha256(f'W16|RAVDESS|{i:02d}'.encode()).hexdigest(),f,60)
                   for i,f in plan.items())
    require(digest(entries)==bound['partition'],'Actor assignment drift')


def join(names,records,bound):
    """Match all seven fields and both original key sets before feature extraction."""
    design=dict(expected())
    clips={}
    for path in names:
        if not support.safe(path) or not path.lower().endswith('.wav'):
            continue
        key=Path(path).name
        require(key in design and key not in clips,'Unknown or duplicate recording')
        clips[key]=path
    seen=set()
    for row in records:
        require(len(row)==8,'Expected only binding columns')
        if row[1]!='AO':
            continue
        key=row[0]
        require(key not in seen and design.get(key)==tuple(row[1:]),'Validation key mismatch')
        seen.add(key)
    require(seen==clips.keys()==design.keys(),'Incomplete recording coverage')
    actors=[Path(k).stem.split('-')[-1] for k in clips]
    require(support.count('RAVDESS.actors',actors)==bound,'Changed actor partition')
    verify_plan(actor_plan(),bound)
    return clips


def key_audit(archive,sheet,bound):
    header=next(sheet.iter_rows(min_row=2,max_row=2,max_col=16,values_only=True))
    require(header==FIELDS+RATINGS,'Validation header changed')
    return join(archive.namelist(),sheet.iter_rows(min_row=3,max_col=8,values_only=True),bound)


def binding():
    rows=read(w.completed('SPEECH-bind')/'RESULT.json')['rows']
    matches=[row for row in rows if row['field']=='RAVDESS.actors']
    require(len(matches)==1,'Missing or repeated actor record')
    return matches[0]


def preflight():
    """Read only the ZIP directory, column names and the eight validation key columns."""
    wav,table=sources()
    audit.registered('SPEECH-bind',[wav,table])
    book=load_workbook(table,read_only=True,data_only=True,keep_links=False)
    try:
        with ZipFile(wav) as archive:
            clips=key_audit(archive,book['Speech'],binding())
        plan=actor_plan()
        return dict(actors=len(plan),occupied=len(set(plan.values())),clips=len(clips),
                    scripts=len(SCRIPTS))
    finally:
        book.close()


def acoustics(payload):
    """One mono WAV in memory. Missing pitch is distinct from a failed recording."""
    rate,samples=wavfile.read(BytesIO(payload))
    return waveform(rate,samples)


def acted_recording(payload):
    """The pinned acted corpus contains both single and duplicated mono tracks."""
    rate,x=wavfile.read(BytesIO(payload))
    require(rate==48000 and x.dtype==np.int16 and x.ndim in (1,2),'Changed acted format')
    duplicate=x.ndim==2
    if duplicate:
        require(x.shape[1]==2 and np.array_equal(x[:,0],x[:,1]),'Different acted channels')
        x=x[:,0]
    return waveform(rate,x),duplicate


def waveform(rate,samples,*,stereo=False,float_peak=1.):
    """Check each channel before any authorized mix to mono."""
    valid=samples.ndim==1 or (stereo and samples.ndim==2 and samples.shape[1]==2)
    require(8000<=rate<=96000 and valid and len(samples)>=rate/10,
            'Invalid waveform dimensions')
    x=samples.astype(float)
    if samples.dtype.kind=='i':
        x/=2**(8*samples.itemsize-1)
    elif samples.dtype==np.uint8:
        x=(x-128)/128
    else:
        require(samples.dtype.kind=='f','Unknown waveform encoding')
    bound=float_peak if samples.dtype.kind=='f' else 1.
    require(1.<=bound<=17/16 and np.isfinite(x).all() and np.max(np.abs(x))<=bound,
            'Invalid waveform amplitude')
    if x.ndim==2:
        x=x.mean(axis=1)
    require(np.std(x)>1e-10,'Silent recording')
    x=resample_poly(x,8000,rate)
    require(np.std(x)>1e-10,'Silent recording')
    def db(a):
        return 20*np.log10(max(1e-12,np.sqrt(np.mean(a*a))))
    duration=len(x)/8000
    half=len(x)//2
    lengths=np.arange(0,len(x),80)
    levels=np.sqrt(np.add.reduceat(x*x,lengths)/np.diff(np.r_[lengths,len(x)]))
    active=np.mean((levels>=.1*levels.max())&(levels>1e-12))
    pitch,voiced=sound._pitch_and_fraction(x,8000)
    require(voiced is not None and np.isfinite(voiced),'No active frames')
    features=(duration,db(x),db(x[half:])-db(x[:half]),sound._bursts(x,8000)/duration,active,voiced)
    if len(pitch)<10:
        return features
    quartiles=np.quantile(12*np.log2(pitch),[.25,.5,.75])
    return (*features,quartiles[1],quartiles[2]-quartiles[0])


def centered(values,actors):
    """Use common support and center only within wholly held or wholly training actors."""
    require(len(values)==len(actors)>0 and all(len(x) in (6,8) and np.isfinite(x).all()
            for x in values),'Acoustic support')
    width=min(map(len,values))
    x=np.array([v[:width] for v in values],float)
    for a in np.unique(actors):
        x[actors==a]-=x[actors==a].mean(axis=0)
    return x


def compare_scripts(controls,features,responses):
    design=dict(expected())
    require(design.keys()==features.keys()==responses.keys(),'Incomplete paired views')
    plan=actor_plan()
    result={}
    for script in SCRIPTS:
        keys=[k for k,v in design.items() if v[4]==script]
        actors=np.array([int(design[k][-1][1:]) for k in keys])
        folds=np.array([plan[a] for a in actors])
        x=centered([features[k] for k in keys],actors)
        y=np.array([responses[k] for k in keys],float)
        require(y.shape==(720,5),'Missing validation columns')
        fit=channel.compare(controls,x,y,actors,folds,actors,cluster_plan=plan)
        require(fit['people']==24 and not fit['retain'],'Unexpected acted-speech status')
        # Keep the assignments, predictions and individual gains inside this worker.
        result[script]=dict(clips=len(keys),actors=fit['people'],features=x.shape[1],
            rank2=fit['comparisons']['rank2'],supported=sorted(set.intersection(
                *map(set,fit['supported']))),selected=sorted(set(fit['selected'])),
            valence_arousal='unavailable',retain=False)
    return result


def validation(records):
    result={}
    for row in records:
        if row[1]!='AO':
            continue
        values=tuple(row[j] for j in (8,11,12,14,15))
        require(row[0] not in result and all(audit.valid(v) for v in values)
                and 0<=values[0]<=1 and min(values[2],values[4])>=0,'Invalid validation ratings')
        result[row[0]]=values
    return result


def describe():
    """For the admitted Wave 3 worker only. Never read the outcome view in preflight."""
    w.completed(w.HOLM)
    directory=w.completed('SPEECH-2-cal')
    cal=channel.calibration
    receipt=read(directory/'COMPLETE.json')
    replay=cal.assemble('SPEECH-2-cal',directory,receipt['review'],replay=True)
    require(replay['rows']==read(directory/'RESULT.json')['rows'] and
            channel.eligible(replay['rows'])['canonical views'],'Ineligible calibration')
    wav,table=sources()
    audit.registered('SPEECH-bind',[wav,table])
    book=load_workbook(table,read_only=True,data_only=True,keep_links=False)
    try:
        sheet=book['Speech']
        with ZipFile(wav) as archive:
            clips=key_audit(archive,sheet,binding())
            features={}
            duplicates=0
            for key,path in clips.items():
                require(0<archive.getinfo(path).file_size<=10*1024**2,'Waveform size')
                features[key],duplicate=acted_recording(archive.read(path))
                duplicates+=int(duplicate)
            require(duplicates==5 and len(features)==1440,'Changed acted recording inventory')
        y=validation(sheet.iter_rows(min_row=3,max_col=16,values_only=True))
        return compare_scripts(replay['rows'],features,y)
    finally:
        book.close()
