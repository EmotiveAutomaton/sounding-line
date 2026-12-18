"""HARD · reconstruct two paired contrasts from live clips and annotations.

DESIGN CHECK. LESSONS sections 3–5, CONTROLS section 1. Check paired
support, the four-semitone fixture and an unvoiced example before release.
Identical deterministic estimates must round to the same third decimal.
Either direction of disagreement is reported. No split applies a margin.
"""
from pathlib import Path
from zipfile import ZipFile
from io import BytesIO
from math import gcd
import numpy as np
from scipy.signal import resample_poly
from scipy.io.wavfile import read as wave
from . import week7_crv1_pitch as archive
from . import week7_lgh1_sound_v1 as archive_dep
from runners.stage14.common import read,atomic,now


def expected(review):
    saved=read(review)['pins']
    return {Path(p):saved[str(Path(p))] for p in (archive.__file__,archive_dep.__file__)}


def pitch(samples):
    if len(samples)<320:return []
    # Forty-millisecond windows, advancing ten milliseconds.
    frames=np.lib.stride_tricks.sliding_window_view(samples,320)[::80]
    volume=np.linalg.norm(frames,axis=1)/np.sqrt(320.)
    frames=frames[volume>=max(1e-12,volume.max()*.01)]
    frequencies=[]
    for start in range(0,len(frames),256):
        a=frames[start:start+256]
        a=a-a.mean(axis=1,keepdims=True)
        spec=np.fft.rfft(a,640,axis=1)
        acf=np.fft.irfft(spec*np.conjugate(spec),axis=1)[:,:136]
        energy=np.c_[np.zeros(len(a)),np.cumsum(a*a,axis=1)]
        overlap=np.sqrt(np.maximum(0.,energy[:,320:184:-1]*(energy[:,[-1]]-energy[:,:136])))
        curve=np.divide(acf,overlap,out=np.zeros_like(acf),where=overlap>0)
        center=curve[:,13:135]
        peaks=(center>=curve[:,12:134])&(center>curve[:,14:136])&(center>=.65)
        best=np.where(peaks,center,0).max(axis=1)
        active=np.flatnonzero(best>0)
        idx=13+(peaks&(center>=.95*best[:,None])).argmax(1)[active]
        low,top,high=[curve[active,idx+n] for n in (-1,0,1)]
        den=low+high-2*top
        frac=np.divide(.5*(low-high),den,out=np.zeros_like(top),where=den!=0)
        frequencies.extend(8000/(idx+np.clip(frac,-.5,.5)))
    return frequencies


def clip(hz,raw,labels):
    end,spans=labels
    if abs(hz*end-len(raw))>1.0001:return None
    y=raw.astype(np.float64)
    if raw.dtype==np.uint8:y-=128.
    if y.ndim==2:y=y.mean(axis=1)
    if y.ndim!=1 or not np.isfinite(y).all():raise ValueError('Wave input failed')
    g=gcd(hz,8000)
    values=[]
    for left,right in spans:
        z=y[int(left*hz):int(right*hz)]
        if len(z)*25<hz:continue
        values.extend(pitch(resample_poly(z,8000//g,hz//g)))
    if len(values)<10:return None
    q1,med,q3=np.quantile(12*np.log2(values),[.25,.5,.75])
    return np.array([med,q3-q1])


def fixture():
    t=np.arange(8000)/8000.
    labels=(1.,[(0.,1.)])
    a,b=[clip(8000,np.sin(2*np.pi*200*2**(n/12)*t),labels) for n in (0,4)]
    assert abs(b[0]-a[0]-4)<.01 and abs(b[1]-a[1])<.01
    assert clip(8000,np.zeros_like(t),labels) is None
    assert clip(8000,t,(.8,[(0.,.8)])) is None
    return dict(known_semitones=4,missing_pitch=True,bad_clock=True)

def run(bound,u,d,half,classify,summary):
    name,leg,fit,ref,pins,_,_=bound
    path,=[p for p in pins if p.name=='IDS-corpus-raw.zip']
    grid,=[p for p in pins if p.name=='IDS-textGrids.zip']
    scores={}
    with ZipFile(path) as raw, ZipFile(grid) as marks:
        sounds=archive.audio_members(raw,path)
        labels=archive.inventory(marks,'.textgrid')
        if set(sounds)!=set(labels):raise ValueError('Unpaired annotation inventory')
        for i,key in enumerate(sorted({code[:-1] for code in sounds}),1):
            pair=[]
            for side in ('B','D'):
                code=key+side
                if code not in sounds:break
                rate,recording=wave(BytesIO(raw.read(sounds[code])))
                value=clip(rate,recording,archive.annotation(marks.read(labels[code])))
                if value is None:break
                pair.append(value[fit['component']])
            if len(pair)==2:scores[key]=pair[0]-pair[1]
            if i%10==0:atomic(d/'COVERAGE.json',dict(at=now(),checked=i))
    if len(scores)!=ref['people'] or len(scores)*2!=ref['observations']:
        raise ValueError('Different paired roster size')
    old=ref['estimate']
    vals=[dict(label='Filed estimate',val=old,n=len(scores),iv=ref['interval'],obs=len(scores)*2)]
    if leg=='replay':
        x=np.array(list(scores.values()))
        estimate=x.mean()
        boot=np.random.default_rng(452).choice(x,(2000,len(x)),replace=True).mean(1)
        vals.append(dict(label='Independent replay',val=estimate,n=len(x),obs=2*len(x),iv=np.quantile(boot,[.025,.975])))
        decision='reproduces' if classify(estimate,old,False) else 'differs'
        basis='Compare the rounded points at three decimal places. The 95% interval comes from 2,000 new draws of speakers.'
    elif leg=='halves':
        for part in (0,1):
            y=[v for key,v in scores.items() if half(key)==part]
            if not y:raise ValueError('Empty speaker split')
            vals.append(dict(label='Speaker half '+str(part),val=np.mean(y),n=len(y),obs=2*len(y)))
        decision='sign kept' if all(np.sign(v['val'])==np.sign(old) for v in vals) else 'sign changed'
        basis='Only the sign in each hash-defined half is compared.'
    else:raise ValueError('Not a longitudinal panel')
    summary(d,u,source=fit['source'],sample='Speakers with both valid recordings and at least ten voiced frames per recording.',
            method='Use the archived ZIP and annotation readers. Estimate fundamental frequency again in 40 ms frames using normalized autocorrelation. Average speaker differences in '+ref['name']+' for infant-directed minus adult-directed speech.',
            decision=decision,basis=basis,quantities=vals,
            limit='The recordings share the original order and annotation. A replay cannot separate addressee from order.')
