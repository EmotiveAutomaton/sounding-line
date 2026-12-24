"""Independent SOCIAL-1 numerical checks. No primary estimation imports.
DESIGN CHECK (2026-12-23)
Lessons read: LESSONS sections 2 to 5 and CONTROLS sections 1 and 6.
Gates, null/alternative/direction: under the null, training leakage can create a false
positive. Under the alternative, a broken join or an omitted cluster can hide a gain
in either direction. Verify support, fold separation, control decisions and replay.
Verdict bands per arm, exhaustive: hold an invalid control, mark inadequate support,
otherwise require independent agreement and the six-place Holm check before a reading.
"""
from fractions import Fraction
from math import log
import numpy as np
from .week15 import require


def costs(fit,held):
    seen={a.session for a in fit}
    speakers={a.speaker for a in fit}
    require(seen and held and all(t.speaker not in speakers and t.session not in seen for t in held),
            'Speaker or meeting crossover')
    frequency={}
    history={}
    for row in fit:
        last='<s>'
        for word,_,_ in row.words:
            if word in {'um','uh'}:
                continue
            frequency[word]=frequency.get(word,0)+1
            successors=history.setdefault(last,{})
            successors[word]=successors.get(word,0)+1
            last=word
    n=sum(frequency.values())+len(frequency)+1
    require(n>1,'Zero words')
    def value(left,next_word):
        dist=history.get(left,{})
        return log(sum(dist.values())+5)-log(dist.get(next_word,0)+5*(1+frequency.get(next_word,0))/n)
    return value


def scan(row,fn,omit):
    words=[]
    out=[]
    for i,(key,start,stop) in enumerate(row.words):
        require(np.isfinite([start,stop]).all() and stop>start,'Bad clock')
        if key not in omit and key not in {'um','uh'} and words and start>=words[-1][-1]:
            last,t,u=words[-1]
            if last in {'um','uh'}:
                if len(words)>1 and words[-2][-1]<=t and words[-2][0] not in ('uh','um'):
                    elapsed=Fraction(str(u))-Fraction(str(t))
                    out.append((i,last,float(elapsed),fn(words[-2][0],key)))
            else:
                gap=Fraction(str(start))-Fraction(str(u))
                out.append((i,'rushed' if 20*gap<3 else 'silence',float(gap),fn(last,key)))
        words.append((key,start,stop))
    return out


def matches(seq,cut):
    require(np.isfinite(cut),'Training threshold')
    times={k:Fraction(str(r.seconds)) for k,r in enumerate(seq) if r.marker in ('uh','um','silence')}
    require(all(v>0 for v in times.values()),'Invalid duration')
    seen=set()
    answer=[]
    for i,row in enumerate(seq):
        if row.marker not in ('um','uh'):
            continue
        options=[]
        for j,candidate in enumerate(seq):
            if j in seen or candidate.marker!='silence':
                continue
            if (row.speaker,row.context,row.fold,row.surprise>cut)!=(
                    candidate.speaker,candidate.context,candidate.fold,candidate.surprise>cut):
                continue
            ratio=times[j]/times[i]
            if Fraction(4,5)<=ratio<=Fraction(5,4):
                options.append((ratio if ratio>=1 else 1/ratio,j))
        if options:
            j=min(options)[1]
            seen.add(j)
            answer.append((i,j))
    return answer


def residual(x,y,cov,who,room,keys):
    n=len(x)
    people,g=np.unique(who,return_inverse=True)
    require(len(people)>=11 and len(set(room))>=11 and set(room)<=set(keys),'Insufficient independent units')
    matrix=np.c_[x,y,cov].astype(float)
    counts=np.bincount(g)
    for col in matrix.T:
        col-=np.bincount(g,col)[g]/counts[g]
    b=matrix[:,2:]
    v=matrix[:,:2]-b@(np.linalg.pinv(b,rcond=1.e-10)@matrix[:,:2])
    ix=np.searchsorted(keys,room)
    out=np.zeros((2,len(keys)))
    np.add.at(out[0],ix,v[:,0]*v[:,1])
    np.add.at(out[1],ix,v[:,0]**2)
    require(np.isfinite(out).all() and (out[1]>1.e-12).sum()>=11,'Singular effect')
    return out


def verify(marker,y,c,who,g,keys):
    require(set(marker)=={'um','uh','silence'},'Missing comparison')
    return [residual(np.equal(marker,k),y,np.c_[c,np.equal(marker,r)],who,g,keys)
            for k,r in [('um','uh'),('uh','um')]]


def summarize(contributions,seed):
    arr=np.stack(contributions)
    require(len(arr)==6 and arr.shape[1]==2,'Arms')
    n=arr.shape[-1]
    r=np.random.default_rng(seed)
    def statistic(weights):
        numer,denom=(arr@weights).T
        require(np.all(denom>0),'Empty draw')
        b=numer/denom
        return (b[0]+b[1]-b[2]-b[3])/2,b[4],b[5]
    estimate=statistic(np.ones(n))
    trials=np.array([statistic(np.bincount(r.integers(n,size=n),minlength=n)) for _ in range(2000)])
    return [(x,trial) for x,trial in zip(estimate,trials.T)]
