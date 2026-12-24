"""DERIVE-1 voice against text. Real design keys and artificial observations only.
DESIGN CHECK (2026-12-23)
Lessons read: LESSONS sections 2 to 5 and CONTROLS sections 1 and 6.
Gates, null/alternative/direction: under both the null and the alternative,
require valid clocks, keys, sources and independent groups. Leakage biases gain in the positive
direction, while broken links can cause a false negative. Refuse both before interpretation.
Verdict bands per arm, exhaustive: refuse an invalid execution, hold an
unqualified or unsafe contrast, otherwise release only the declared scope.

"""
from collections import Counter
from hashlib import sha256
from pathlib import Path
import numpy as np
from . import week17_ridge as m,week17_bank as b,week17_bind as bb
from .week15 import require
from . import week16_bind_speech as s
from runners.stage14.common import read
WORLDS=[('text',0),('timbre',0),('small',.10),('target',.25),('large',.45)]
LIMIT='Constructed sides on the connected first-party layout. Calibration cannot establish vocal meaning in conversation.'


def inputs(u):
    return b.bound_inputs(m.__file__,[bb.__file__,s.__file__,bb.one('seamless-interaction-tables','assets/filelist.csv'),
        bb.folder('seamless-interaction-transcript-vad-annotations')/'MANIFEST.json'])


def layout():
    import pandas as pd
    keys=pd.read_csv(inputs(None)[-2],usecols=['file_id'],dtype=str).file_id
    links=s.components(keys)
    idx=sorted({p.stem for p in (Path(row['path']) for row in read(inputs(None)[-1])['files'])
                if p.parent.name=='1P-IS' and p.stem in links})
    sp=np.unique(['|'.join(s.parse(k)[2]) for k in idx],return_inverse=True)[1]
    groups=[links[k] for k in idx]
    c=Counter(groups)
    match=b.row('DERIVE','Seamless 1P-IS')
    require(bb.roster(c)['fold_hash']==match['fold_hash'] and match['people']==len(set(sp)) and
            len(idx)==match['manifest_matches'] and match['eligible'],'Inconsistent side shape')
    split=bb.alloc(c)[0]
    fold=np.array([split[k] for k in groups])
    raw=['|'.join(k) for k in groups]
    original=np.array([int(sha256(('W16|1P-IS|'+k).encode()).hexdigest(),16)%5 for k in raw])
    cluster=np.unique(raw,return_inverse=True)[1]
    require(len(set(original))>=3 and len(set(fold))==5,'Insufficient folds')
    return sp,cluster,fold,original


def fixture(u):
    r=np.random.default_rng(23)
    n=100
    x=r.normal(size=(n,21))
    v=r.normal(size=(n,8))
    y=r.normal(size=(n,3))
    sp=np.repeat(np.arange(25),4)
    fold=sp%5
    t=fold!=0
    a,z=m.speech_features(x,m.center(v,sp),y,t)
    require(np.abs(a[t].T@z[t]).max()<1.e-8,'Not orthogonal on training')
    g,_,_,_,_=m.speech(x,v*0,y,sp,sp,fold)
    require(np.array_equal(g,np.zeros(n)),'Nested equality')
    y2=y.copy()
    y2[~t]+=300
    one=m.speech(x,v,y,sp,sp,fold)
    two=m.speech(x,v,y2,sp,sp,fold)
    require(all(np.array_equal(one[i][~t],two[i][~t]) for i in [1,2,3]),'Outer leakage')
    planted=m.speech(x,v,10*m.center(v,sp)[:,:3]+y*.01,sp,sp,fold)
    require(planted[0].mean()>.10,'Absent known answer')
    return dict(orthogonal=True,zero=True,isolated=True,plant=True,alpha_pairs=36)


def panel(shape,label,dose,i,r):
    sp,cluster,fold,old=shape
    n=len(sp)
    timbre=r.normal(size=(sp.max()+1,1))[sp]
    x=r.normal(size=(n,21))
    noises=r.standard_t(5,size=(n,10))*np.sqrt(.6)
    v=.8*noises[:,:8]+.4*noises[:,8,None]+.2*noises[:,9,None]+.15*x[:,:8]
    if label=='timbre':
        v+=timbre
    target=.35*x[:,:4]+.2*x[:,2,None]+r.normal(size=(n,4))
    if label=='timbre':
        target+=.4*timbre
    if dose:
        z=m.center(v,sp)
        signal=(z@np.array([[1,1,-1,1],[-1,1,1,1],[1,-1,1,1],[1,1,1,-1]]*2)+
                .4*z[:,[0,1,0,1]]*x[:,2,None])
        target+=dose*signal/signal.std(0)
    gains,_,_,shared,tune=m.speech(x,v,target,sp,cluster,fold)
    lo=np.quantile(b.resample(r,gains,cluster),.025)
    legacy=m.speech(x,v,target,sp,cluster,old)[0]
    return dict(call=bool(gains.mean()>=.005 and (not dose or lo>0)),gain=float(gains.mean()),lower=float(lo),
                threshold_only=int(gains.mean()>=.005),legacy_gain=float(legacy.mean()),
                legacy_folds=len(set(old)),variance=float(shared.mean()),omitted=sum(j==0 for a,b0,j in tune))


def assemble(u,d,token,replay=False):
    shape=None if replay else layout()
    return b.run(u,d,token,replay,WORLDS,lambda *args:panel(shape,*args),
      lambda rows:b.gate(rows,pool=18,thresholds={3:150,4:185}),LIMIT)
