"""Residual speech and transcript interaction recovery.
DESIGN CHECK (2026-12-22)
Lessons read: LESSONS sections 3 to 5 and CONTROLS section 1.
Gates, null/alternative/direction: under the null and under the alternative
require complete records and intact clusters. Failure in either direction
can create a false positive by leakage or a false negative by mispairing.
Verdict bands per arm, exhaustive: withhold unsupported or ambiguous fields,
quarantine failed checks, otherwise apply the prespecified false-call and sensitivity bands.
"""
import numpy as np
import sys
from . import week16_bank as b
from .week15 import require


def assemble(u,d,token,replay=False):
    return b.run(u,d,token,replay,sys.modules[__name__])


def fixture(u):
    r=np.random.default_rng(1)
    x=np.c_[np.ones(80),r.normal(size=(80,5))]
    v=center(r.normal(size=(80,16)),np.repeat(np.arange(20),4))
    y=project(x,v,np.arange(80)<60)
    require(abs(x[:60].T@y[:60,6:22]).max()<1e-9,'Training projection')
    require(abs(v.reshape(20,4,16).mean(1)).max()<1.e-12,'Speaker centering')
    return b.fixture()


from pathlib import Path
from . import week16_bind_speech as speech
from . import week16_support as s
from . import week16 as reg
import pandas as pd
import hashlib

QUESTION='Can an apparent vocal contribution arise from speaker timbre alone?'
METHOD='On the first-party component layout, residualize sixteen centered acoustic terms against the training transcript basis. Add the residuals and their interactions with transcript valence. Tune ridge by whole-component validation and compare held Gaussian log scores.'
LIMIT='Invented signals test the channel comparison on a fixed layout. They do not validate a decoder of private speech or the annotation target.'
NULLS={'transcript and noise':10,'timbre':10,'correlated errors':10,'smooth covariance':10}
DOSES={'plant .10':.10,'plant .25':.25,'plant .45':.45}
SENSITIVITY=2


def inputs(u):
    return [Path(speech.__file__),Path(s.__file__),speech.files()[0],s.manifest(speech.KEYS[1])[0]]


def prepare():
    keys=pd.read_csv(speech.files()[0],usecols=['file_id'],dtype=str).file_id
    components=speech.components(keys)
    idx=sorted(speech.members(speech.KEYS[1])['1P-IS'])
    people,sp=np.unique(['|'.join(speech.parse(x)[2]) for x in idx],return_inverse=True)
    dyad,dy=np.unique(['|'.join(speech.parse(x)[0]) for x in idx],return_inverse=True)
    groups=['|'.join(components[x]) for x in idx]
    fold=np.array([int(hashlib.sha256(('W16|1P-IS|'+x).encode()).hexdigest(),16)%5 for x in groups])
    require(len(idx)==491 and len(people)==132 and len(np.unique(fold))==5,'Speech fold drift')
    return sp,dy,fold


def center(v,sp):
    means=np.zeros((int(sp.max())+1,v.shape[1]))
    np.add.at(means,sp,v)
    return v-(means/np.bincount(sp)[:,None])[sp]


def project(text,voice,tr):
    residual=voice-text@np.linalg.lstsq(text[tr],voice[tr],rcond=None)[0]
    return np.column_stack([text,residual,residual*text[:,1,None]])


def ridge_score(x,y,tr,test,a):
    z=x[tr]
    r=np.eye(x.shape[1])*a
    r[0,0]=0
    beta=np.linalg.solve(z.T@z+r,z.T@y[tr])
    var=max(1.e-6,np.mean((y[tr]-z@beta)**2))
    return -.5*(np.log(2*np.pi*var)+(y[test]-x[test]@beta)**2/var)


def compare(text,voice,y,fold):
    scores=np.empty((len(fold),2))
    grid=(1.,20.,100.,400.)
    for h in range(5):
        hold=fold==h
        valid=fold==((h+1)%5)
        train=~(hold|valid)
        for arm in range(2):
            z=project(text,voice,train) if arm else text
            alpha=max(grid,key=lambda a:ridge_score(z,y,train,valid,a).mean())
            z=project(text,voice,~hold) if arm else text
            scores[hold,arm]=ridge_score(z,y,~hold,hold,alpha)
    return scores[:,1]-scores[:,0]


def panel(i,ctx):
    sp,dy,fold=ctx
    m=len(fold)
    r=b.stream('speech','signal',i)
    x=np.column_stack([np.ones(m),r.normal(size=(m,12))])
    audio=r.normal(size=(m,16))
    typ=r.choice([-1.,1.],size=int(sp.max())+1)[sp]
    audio[:,0]+=160+50*typ
    v=center(audio,sp)
    state=(v[:,1]+x[:,1]*v[:,3])/np.sqrt(2)
    innovation=r.normal(size=m)
    base=.45*x[:,1]-.3*x[:,3]+.2*x[:,7]
    out={}
    for key,d in {**dict.fromkeys(NULLS,0.),**DOSES}.items():
        y=base+innovation+d*state
        if key=='timbre':
            y=y*np.sqrt(.84)/np.std(y)+.4*typ
        if key=='correlated errors':
            y=base+np.sqrt(.99)*innovation-.1*audio[:,4]
        if key=='smooth covariance':
            y=base+.7*innovation+np.sqrt(.51)*r.normal(size=int(dy.max())+1)[dy]
        gain=compare(x,v,y,fold)
        est=b.paired(gain,dy,b.stream('speech','dyads',i))
        out[key]=b.observed(est['point'],est['point']>=.005 and (d==0 or est['lo']>0))
    return out
