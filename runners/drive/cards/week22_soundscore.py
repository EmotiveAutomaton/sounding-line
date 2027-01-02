"""Stage 15 Week 22, OS–OX. Stage 1. Local candidates only.
DESIGN CHECK (2027-01-01)
Lessons read: LESSONS §§2–5, CONTROLS §6.
Gates, null/alternative/direction:
Under the null leakage inflates apparent detection in either direction.
Under the alternative missing support attenuates true effects towards zero.
Demand low false calls and high recovery separately before using a test.
Verdict bands per arm, exhaustive:
Withhold incomplete coverage, more than 10 calls per null or 18 combined,
or fewer than 185 mid-dose detections. Controls never grant release.
"""
import numpy as np
from . import week22_score as q, week22_acoustic as audio, week22_stats as st, week20_source as src
from .week22_bank import need,sha,read,rng,STAGE
HUMAN=True
PEAK=2
FILES=q.FILES+['week22_score.py']
NAMES={'positive':['cosine gap','accuracy gap'],'rest':['calm minus neutral','active minus calm'],
       'spoken':['disgust minus neutral','balanced accuracy','anger minus disgust','fear minus disgust','happy minus disgust']}
def review(args):
    k,arm=args
    need(k in ('ravdess','crema','c3b') and arm in audio.ARMS[k],'Audio scope')
    frame=q.authorize(k)
    need(arm in frame['history'],'Ineligible arm')
    return dict(registry=sha(q.REG),source=k,arm=arm,parent=q.parent('layout-'+k+'-'+arm),
                layout=audio.review(args),frame=frame,replicates=2000)

def signal(k,keep):
    p=src.LOCAL/('frame-'+k)/'work/frame.npz'
    need(sha(p)==src.completed('frame-'+k)['frame'],'Waveform digest')
    with np.load(p,allow_pickle=False) as f:
        idx=f['clip']
        x=f['features']
        z=f['formants']
        dt=f['offset']
    # Equal weights for clips. dB from the mean-square of window RMS proxies.
    # Island density measures voiced coverage, not a linguistic syllable count.
    n=np.bincount(idx,minlength=len(keep))
    pos=np.flatnonzero(keep)
    need(n[pos].min()>0 and x.shape==(len(idx),16) and z.shape==(len(idx),4),'Window coverage')
    def avg(v):return np.bincount(idx,weights=v,minlength=len(keep))[pos]/n[pos]
    db=10*np.log10(avg(np.exp(2*x[:,6])))
    first=np.full(len(keep),np.inf)
    last=np.zeros(len(keep))
    np.minimum.at(first,idx,dt)
    np.maximum.at(last,idx,dt)
    density=16000*n[pos]/(4000+last[pos]-first[pos])
    values=np.column_stack([db,density,avg(x[:,12]-x[:,13]),avg(z[:,0]),avg(z[:,1]),avg(x[:,15]-x[:,13])])
    need(np.isfinite(values).all(),'Invalid voice features')
    return values

def fixture():
    return audio.fixture()

def execute(d,rec):
    k,arm=rec['args']
    q.authorize(k)
    take,g,j,levels,frame=audio.frame(k,arm,rec['parameters']['layout'])
    need(frame==q.proof.final('layout-'+k+'-'+arm)['metadata']['support'] and frame['history'],'Actor sets')
    x=signal(k,take)
    folds=st.folds(g,k)
    vals=audio.measures(arm,g,folds,x,j)
    return dict(source=k,arm=arm,people=len(vals),clips=len(g),names=NAMES[arm],
                candidate=st.summary(vals,k+'-'+arm).tolist(),draws=2000,human_fold=True,release=False)
