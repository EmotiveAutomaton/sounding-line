"""Qualify ICSI within-turn pitch without ratings, responses or context assignments.
DESIGN CHECK (2026-12-24)
Lessons read: LESSONS sections 2 to 5 and CONTROLS sections 1 and 6.
Gates, null/alternative/direction: cross-talk under the null can increase
apparent variation. Under the alternative, a one-frame boundary error can
lower coverage. Check both autocorrelation calculations and interval joins.
Verdict bands per arm, exhaustive: refuse bad clocks and disagreement, retain
verified coverage for review only. No silence, effect, or listener judgment.
"""
from collections import Counter
from fractions import Fraction
from math import ceil, floor, isclose
from pathlib import PurePosixPath
from xml.etree import ElementTree as ET
import numpy as np
from scipy.signal import resample_poly
from . import week17_pointers as ptr, week17_pitch as lead, week17_pitch_audit as audit
from .week15 import require

HZ=16000
HOP=160
FRAME=640


def lags(samples):
    """FFT and direct time-domain autocorrelation. Use only a clear common peak."""
    x=samples-samples.mean(axis=1,keepdims=True)
    spec=np.fft.rfft(x,n=640)
    left=np.fft.irfft(np.abs(spec)**2,n=640)[:,:130]
    right=np.array([np.correlate(row,row,mode='full')[319:449] for row in x])
    require(np.isfinite(left).all() and np.allclose(left,right,atol=2e-12,rtol=1e-10),'Correlation disagreement')
    left/=np.maximum(left[:,0,None],1e-16)
    right/=np.maximum(right[:,0,None],1e-16)
    choices=(left[:,16:129]>left[:,15:128]) & (left[:,16:129]>=left[:,17:130])
    scores=np.where(choices,left[:,16:129],-1)
    a=np.where(scores.max(1)>.30,scores.argmax(1)+16,0)
    peak=(right[:,16:129]-right[:,15:128]>0)&(right[:,17:130]-right[:,16:129]<=0)
    rows,cols=np.where(peak & (right[:,16:129]>.30))
    top=np.zeros(len(x))
    np.maximum.at(top,rows,right[rows,cols+16])
    ids=np.where(right[rows,cols+16]==top[rows])[0]
    b=np.full(len(x),129)
    np.minimum.at(b,rows[ids],cols[ids]+16)
    b[b==129]=0
    require(np.array_equal(a,b),'Peak or voicing disagreement')
    return a


def extract(pcm,rate,spans,omit):
    require(rate==HZ and pcm.dtype==np.dtype('<i2') and pcm.ndim==1,'Source PCM')
    starts=[]
    for a,b in spans:
        if b-a>=FRAME:
            starts.extend(range((a+HOP-1)//HOP*HOP,b-FRAME+1,HOP))
    if not starts:
        return []
    ticks=np.unique(starts)
    require(ticks[0]>=0 and ticks[-1]+FRAME<=len(pcm),'Frame outside recording')
    # The polyphase filter reaches 20 input samples on either side.
    mask=np.ones(len(ticks),dtype=bool)
    for a,b in omit:
        mask &= (ticks+FRAME+20<=a)|(ticks-20>=b)
    ticks=ticks[mask]
    if not len(ticks):
        return []
    x=resample_poly(pcm.astype(np.float64)/32768.,1,2)
    view=np.lib.stride_tricks.sliding_window_view(x,320)
    original=np.lib.stride_tricks.sliding_window_view(pcm,FRAME)
    energies=[]
    for j in range(0,len(ticks),1024):
        i=ticks[j:j+1024]
        windows=view[i//2]
        e=np.var(windows,axis=1)
        raw=original[i]
        e[np.any((raw==32767)|(raw==-32768),axis=1)]=0
        energies.extend(e)
    active=ticks[np.asarray(energies)>max(1e-12,1e-5*max(energies))]
    out=[]
    for j in range(0,len(active),1024):
        t=active[j:j+1024]
        periods=lags(view[t//2])
        out.extend((int(i),8000./lag) for i,lag in zip(t,periods) if lag)
    return out


def intervals(bundle,track,person,length):
    """Recover the usable clock within one act. Hold non-unique membership."""
    tag=PurePosixPath(track).name
    path='ICSI/DialogueActs/'+tag.removesuffix('.words.xml')+'.dialogue-acts.xml'
    if path not in bundle.namelist():
        return [],[]
    nodes,index=ptr.load_track(bundle.read(track))
    keys=sorted(index.items())
    freq=Counter()
    acts=[]
    for act in ET.fromstring(bundle.read(path)):
        if act.tag.split('}')[-1]!='dialogueact':
            continue
        refs=[n.get('href','') for n in act if n.tag.split('}')[-1]=='child']
        ids=ptr.group(refs,tag,index)
        require(ids==ptr.check_links(refs,tag,keys),'Endpoint disagreement')
        if ids:
            freq.update(ids)
            if act.get('participant')==person:
                acts.append(ids)
    full=[]
    occupied=[]
    for n in nodes:
        if n.tag.split('}')[-1]=='w' and ptr.clock([n]):
            occupied.append((floor(HZ*Fraction(n.get('starttime'))),ceil(HZ*Fraction(n.get('endtime')))))
    for ids in acts:
        if any(freq[k]!=1 for k in ids) or not ptr.clock(nodes[k] for k in ids):
            continue
        tokens=[nodes[k] for k in ids if nodes[k].tag.split('}')[-1]=='w']
        a=ceil(HZ*Fraction(tokens[0].get('starttime')))
        b=floor(HZ*max(Fraction(t.get('endtime')) for t in tokens))
        if 0<=a<b<=length:
            full.append((a,b))
    return full,occupied


def verify(spans,frames):
    contexts={(s.session,s.sequence):None for s in spans}
    a=lead.join(spans,frames,contexts)
    b=audit.reconstruct(spans,frames,contexts)
    require(len(a)==len(b)==len(spans),'Lost turn')
    for x,y in zip(a,b):
        require(x[:6]==y[:6] and len(x)==len(y)==9,'Ownership mismatch')
        for left,right in zip(x[6:],y[6:]):
            require((left is None and right is None) or
                   (left is not None and right is not None and isclose(left,right,abs_tol=1e-9,rel_tol=1e-10)),
                    'Different pitch reductions')
    return len(a),sum(row[5] for row in a),sum(row[7] is not None for row in a)


def redactions(data):
    from decimal import Decimal, ROUND_FLOOR, ROUND_CEILING
    result={}
    for text in data.decode('latin1').splitlines():
        row=text.strip()
        if not row or row.startswith('#'):
            continue
        key,x,y=row.split()
        a,b=floor(Fraction(x)*HZ),ceil(Fraction(y)*HZ)
        require(0<=a<b and a==int((Decimal(x)*HZ).to_integral_value(rounding=ROUND_FLOOR))
                and b==int((Decimal(y)*HZ).to_integral_value(rounding=ROUND_CEILING)),'Mask clock')
        result.setdefault(key,[]).append((a,b))
    require(result,'Missing tone masks')
    return result


def uncontested(frames,other):
    """Subtract word overlaps even when the other act has incomplete timing."""
    from bisect import bisect_left,bisect_right
    left=sorted(x for x,y in other)
    right=sorted(y for x,y in other)
    union=[]
    for lo,hi in sorted(other):
        if union and lo<=union[-1][1]:
            union[-1]=(union[-1][0],max(union[-1][1],hi))
        else:
            union.append((lo,hi))
    i=0
    for start,hz in frames:
        while i<len(union) and union[i][1]<=start:
            i+=1
        clear=i==len(union) or union[i][0]>=start+FRAME
        require(clear==(bisect_left(left,start+FRAME)==bisect_right(right,start)),'Other speech overlap')
        if clear:
            yield start,hz
