"""Frozen measurements of voice, words and annotation language, before fitting.DESIGN CHECK (2026-12-23)
Lessons read: LESSONS sections 2 to 5 and CONTROLS sections 1 and 6.
Gates, null/alternative/direction: under both the null and the alternative,
require valid clocks, keys, sources and independent groups. Leakage biases gain in the positive
direction, while broken links can cause a false negative. Refuse both before interpretation.
Verdict bands per arm, exhaustive: refuse an invalid execution, hold an
unqualified or unsafe contrast, otherwise release only the declared scope.

"""
from pathlib import Path
import re
import numpy as np
from . import week16_speech_views as view,week17_bind as bind
from .week15 import require
from runners.stage14.common import read

ANCHORED={
 'Competence':'capable skill mastery challenge successful achievement failed struggle',
 'Status':'proud respected embarrassed recognition rank humiliated important standing',
 'Belonging':'friends welcome accepted lonely rejected company connection close',
 'Meaning':'purpose matter worth worthwhile contribution significant meaningful',
 'Body':'tired hungry comfortable pain sick physical relaxed',
 'Stress':'stressed pressure anxious worried tense uneasy overwhelmed',
 'SEEKING':'curious explore discover interested wondering search intrigued',
 'PLAY':'funny joke playing laugh silly teasing amused',
 'CARE':'support care helpful sorry compassion concern protecting',
 'LUST':'flirting attraction desire aroused intimate sexual',
 'SADNESS':'sad loss lonely disappointment upset grieving down',
 'RAGE':'angry frustrated rage furious mad annoyed indignant',
 'FEAR':'fear afraid scared nervous anxious worried threat',
 'SHAME':'ashamed embarrassed humiliated guilty awkward exposed',
 'DISGUST':'disgusting gross repulsed nasty revolting',
 'PRIDE':'proud accomplished achievement confident satisfied pleased'}
POLITE=set('please thanks thank appreciate grateful welcome kindly nice great sorry wonderful'.split())


def sources():
    t,a=bind.S.split()[1:3]
    return [bind.one(bind.S.split()[0],'assets/filelist.csv'),
            bind.folder(t)/'MANIFEST.json',bind.folder(a)/'MANIFEST_20261204_T35.json']


def inputs():
    return [Path(x.__file__) for x in (bind,view,view.h,view.audit,view.sup)]+sources()+view.model_files()


def annotation(ann,encode,axes):
    require(len(ann)>0 and all(type(a['annotation']) is str for a in ann),'Nontext annotation')
    text=' '.join(row['annotation'].strip() for row in ann)
    tokens=re.findall('[a-z]+',text.casefold())
    if not tokens:
        return None
    words=np.array([sum(w in wordset.split() for w in tokens) for wordset in ANCHORED.values()])
    y=encode(text)
    return axes@(y/np.linalg.norm(y))+words/len(tokens)


def axes(encode):
    vec=np.stack([encode(s) for s in ANCHORED.values()])
    return vec/np.linalg.norm(vec,axis=1,keepdims=True)


def acoustics(x,spans,partner,words):
    # WAV has been validated at 48 kHz and converted to 8 kHz by a
    # polyphase anti-alias filter. Frame starts are never concatenated.
    if not len(spans):
        return None
    seconds=len(x)/8000
    total,timing=view.turns(spans,partner,seconds)
    clear=total*(1-timing[1])
    if clear<=.001 or len(x)<320:
        return None
    win=np.lib.stride_tricks.sliding_window_view(x,320)[::80]
    tick=.02+np.arange(len(win))*.01
    index=np.searchsorted(spans[:,0],tick,side='right')-1
    keep=(index>=0)&(tick<spans[index,1])
    if keep.sum()<10:
        return None
    times=tick[keep]
    index=index[keep]
    a=win[keep]
    a=a-a.mean(1,keepdims=True)
    energy=np.mean(a*a,axis=1)
    active=energy>max(1.e-12,energy.max()*1.e-5)
    if active.sum()<10:
        return None
    ac=np.fft.irfft(np.abs(np.fft.rfft(a,n=640))**2,n=640)[:,:130]
    ac/=np.maximum(ac[:,0,None],1.e-16)
    peaks=(ac[:,1:-1]>ac[:,:-2])&(ac[:,1:-1]>=ac[:,2:])
    peaks[:,:15]=False
    strength=np.where(peaks,ac[:,1:-1],-1)
    lag=strength.argmax(1)+1
    voiced=(strength.max(1)>.30)&active
    if voiced.sum()<10:
        return None
    overlap=np.zeros(len(times),bool)
    if len(partner):
        prev=np.searchsorted(partner[:,0],times,side='right')-1
        overlap=(prev>=0)&(times<partner[prev,1])
    clear=.01*np.count_nonzero(voiced&~overlap)
    if clear==0:
        return None
    semitones=12*np.log2(8000/lag)
    pitch=semitones[voiced]
    power=10*np.log10(np.maximum(energy,1.e-16))
    adjacent=voiced[:-1]&voiced[1:]&(index[:-1]==index[1:])
    if not adjacent.any():
        return None
    instability=np.abs(np.diff(semitones)[adjacent])+np.abs(np.diff(power)[adjacent])/6
    end=voiced&(spans[index,1]-times<=.2)
    # Remove turn intercepts for the pooled terminal slope.
    it=index[end]
    dt=times[end]
    v=semitones[end]
    sizes=np.maximum(1,np.bincount(it,minlength=len(spans)))
    dt-=np.bincount(it,weights=dt,minlength=len(spans))[it]/sizes[it]
    if dt@dt<=1.e-10:
        return None
    slope=.2*dt@v/(dt@dt)
    spec=np.abs(np.fft.rfft(a[active]*np.hanning(320),axis=1))**2
    tilt=np.log((spec[:,1:20].sum(1)+1.e-16)/(spec[:,20:].sum(1)+1.e-16))
    warmth=np.ptp(np.percentile(power[active],[25,75]))/6+np.median(tilt)
    # An opening speaker with no previous partner ending has zero measured
    # response delay. Absence of a partner record is handled by the join.
    latency=timing[2] if np.isfinite(timing[2]) else 0.
    gaps=1-voiced.sum()*.01/max(spans[-1,1]-spans[0,0],.01)
    return np.array([np.median(pitch),np.std(pitch),slope,np.median(instability),
                     warmth,words/clear,latency,np.clip(gaps,0,1)])


def measure(doc,utterances,own,other,pcm,encode,space):
    if not utterances or not own or not doc:
        return None
    token=re.findall('[a-z]+',' '.join(v['transcript'] for v in utterances).casefold())
    if not token:
        return None
    duration=len(pcm)/8000
    spans=view.intervals(own,duration)
    other_spans=view.intervals(other,duration)
    z=acoustics(pcm,spans,other_spans,len(token))
    if z is None:
        return None
    lexical=view.lexical(utterances,duration,encode)
    politeness=sum(t in POLITE for t in token)/len(token)
    label=annotation(doc,encode,space)
    if label is None:
        return None
    require(np.isfinite(np.r_[lexical,z,label]).all(),'Invalid recording features')
    return lexical,z,label,politeness


def fixture():
    time=np.arange(16000)/8000
    tone=.65*np.sin(2*np.pi*200*time)
    spans=np.array([[.10,.95],[1.,1.86]])
    other=np.array([[0.,.05],[.96,.98]])
    a=acoustics(tone,spans,other,12)
    require(a is not None and len(a)==8 and abs(a[0]-12*np.log2(200))<.3 and abs(a[2])<.1,'Pitch fixture')
    require(acoustics(tone*0,spans,other,12) is None,'Invented silence')
    def enc(t):
        return np.ones(384)
    probe=annotation([dict(annotation='curious curious')],enc,axes(enc))
    require(probe.argmax()==list(ANCHORED).index('SEEKING'),'Lexical fixture')
    return dict(tone=True,silence=True,coordinates=len(probe))
