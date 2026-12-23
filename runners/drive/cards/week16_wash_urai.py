"""Pupil response and serial choice
DESIGN CHECK (2026-12-23)
Lessons read: LESSONS sections 2 through 5 and CONTROLS section 1.
Gates, null/alternative/direction: a broken join under the null can cause a false positive.
Reversed key order under the alternative risks a false negative.
The failure direction for a lower bound that is too high is false retention.
Check source pins, timing, labels and invented positive cases.
Verdict bands per arm, exhaustive: reject bad keys, withhold thin or
undocumented contrasts, otherwise report descriptions with no decision.
"""
import numpy as np
import pandas as pd

from . import week16_r46 as core
from .week15 import require

UNIT='WASH-urai'
LIMIT='A pupil association in a perceptual task cannot identify norepinephrine, establish a causal reset or measure Meaning.'


def inputs(u):
    require(u=='W16-'+UNIT,'Wrong operator')
    return core.inputs(u)


LABELS=('feedback_pupil · oriented repeat slope','feedback_pupil · repeat slope',
        'feedback_pupil · unadjusted slope','baseline_pupil · oriented repeat slope',
        'History direction agrees across halves')


def links(df):
    keys=['subjnr','sessionnr','blocknr']
    require(not df.duplicated(keys+['trialnr']).any(),'Duplicate ordinal')
    a=df.groupby(keys,sort=False).trialnr.diff()
    require(a.dropna().gt(0).all(),'Order drift')
    idx=np.flatnonzero(a.to_numpy()==1)
    rt=df.rt.to_numpy()
    return idx[(rt[idx]>0)&(rt[idx-1]>0)]


def fit(y,controls,pupil,base):
    x=np.column_stack((controls,base))
    a=np.column_stack((x,pupil))
    b,_,rank,_=np.linalg.lstsq(a,y,rcond=None)
    require(rank==a.shape[1],'Aliased history')
    res=pupil-x@np.linalg.lstsq(x,pupil,rcond=None)[0]
    require(abs(res@y/(res@res)-b[-1])<1.e-8,'Residual contrast')
    return b


def fixture(u):
    tiny=pd.DataFrame(dict(subjnr=[1]*5,sessionnr=[1]*5,blocknr=[1,1,1,2,2],trialnr=[1,2,4,1,2]))
    tiny['rt']=1.
    require(links(tiny).tolist()==[1,4],'Gap leakage')
    tiny.loc[0,'rt']=0
    tiny.loc[4,'rt']=-1
    require(not len(links(tiny)),'Invalid response clock')
    g=core.rng(UNIT)
    for _ in range(200):
        a,b,c=g.normal(size=(3,70))
        p=a+c
        for strength in (0,.15,-.15):
            y=.6+.03*a+.02*b+strength*p
            coef=fit(y,np.column_stack((np.ones(len(a)),a)),p,b)
            require(abs(coef[-1]-strength)<1.e-9,'Nuisance separation')
    return dict(gaps=True,confounded_null=200,bidirectional=200)


def one(table):
    i=links(table)
    j=i-1
    z=lambda name:table[name].to_numpy(float)
    def pupil(name):
        v=table.groupby('sessionnr')[name]
        return ((table[name]-v.transform('mean'))/v.transform('std')).to_numpy()[j]
    y=(z('resp')[i]==z('resp')[j]).astype(float)
    session=z('sessionnr')[i]
    prev=z('resp')[j]
    signed=z('stim')*z('coherence')
    motion=z('int2motion')-z('int1motion')
    feedback,base,decision=map(pupil,['feedback_pupil','baseline_pupil','decision_pupil'])
    parts=[]
    for parity in (0,1):
        m=session%2==parity
        require(m.sum()>100 and len(np.unique(session[m]))>=2,'Session split')
        centered=np.column_stack([prev,z('correct')[j],np.log(z('rt')[j]),z('trialnr')[i],decision])[m]
        centered-=centered.mean(axis=0)
        x=np.column_stack((pd.get_dummies(session[m],dtype=float).to_numpy(),centered,
                          (signed[i]*prev)[m],(signed[j]*prev)[m],(motion[i]*prev)[m],(motion[j]*prev)[m]))
        b=fit(y[m],x,feedback[m],base[m])
        history=b[:len(np.unique(session[m]))].mean()-.5
        simple=np.polyfit(feedback[m],y[m],1)[0]
        parts.append([np.sign(history),b[-1],simple,b[-2]])
    a,b=parts
    return [(a[0]*b[1]+b[0]*a[1])/2,(a[1]+b[1])/2,(a[2]+b[2])/2,
            (a[0]*b[3]+b[0]*a[3])/2,float(a[0]==b[0])],len(i)


def compute(data):
    p,=data['urai-pupil-uncertainty']
    t=pd.read_csv(p)
    require(len(t)==67175 and t.subjnr.nunique()==27 and np.isfinite(t.to_numpy()).all()
            and (t.rt<=0).sum()==581 and set(t.resp)=={-1,1} and set(t.stim)=={-1,1}
            and (t.stim.eq(t.resp)==t.correct).all(),'Trial coding')
    rows,n=zip(*(one(v) for _,v in t.groupby('subjnr')))
    return core.averages(UNIT,rows,LABELS,sum(n))


def assemble(u,d,token,replay=False):
    return core.run(u,d,token,replay,{'history':compute},LABELS,LIMIT)
