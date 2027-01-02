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
from . import week22_score as q, week22_oriented as ori, week22_cross as c, week22_stats as st
from .week22_bank import need, sha, read, rng
HUMAN=True
PEAK=2
FILES=q.FILES+['week22_score.py']

def dependency(name):
    d=q.LOCAL/name
    t=read(d/'BLOCK_DONE.json')
    need(t['tag']==name and not (d/'FAILED.json').exists() and t['review']==sha(d/'REVIEW.json')
         and t['usage']==sha(d/'EXECUTE_JOB_USAGE.json') and t['result']==sha(d/'RESULT.json')
         and not t['release'] and read(d/'EXECUTE_JOB_USAGE.json')['exit_code']==0,'Completion')
    return sha(d/'BLOCK_DONE.json')

def review(args):
    k,=args
    need(k in ('sun','bri'),'Compatible scales')
    return dict(source=k,registry=sha(q.REG),parent=dependency('model-'+k),angle=q.parent('ext-angle-'+k),
                cross=q.parent('ext-cross-'+k),frame=q.authorize(k))

def angle(k,x,y,ref):
    mask,sg,ix,o,f=ref
    eligible=ori.support(k,ref)
    aspects=[]
    for j in (4,5,0,1):
        a=mask[:,ix==j]
        aspects.append(np.where(a,x[:,ix==j],0.).sum(1)/a.sum(1).clip(min=1))
    e1,e2,a1,a2=aspects
    vec=np.column_stack([.5*(e1+e2),.5*(a1+a2),y[:,ori.ANCHORS[k]]])[eligible]
    theta,stability=ori.orient(vec)
    if stability<=.1:return dict(identified=False)
    r=rng('rotation',k)
    z=np.concatenate([ori.orient(vec[r.integers(len(vec),size=(25,len(vec)) )])[0]for _ in range(80)])
    limits=theta+np.quantile(ori.delta(z-theta),[.025,.975])
    return dict(identified=True,people=len(vec),angle=[float(theta),*map(float,limits)],draws=2000)

def fixture():
    return ori.fixture() and c.fixture()

def execute(d,rec):
    k=rec['args'][0]
    x,y,ref=q.project(k)
    pairs,ok=c.results(*c.halves(x,ref),y,ref)
    need(set(np.flatnonzero(ok))==q.proof.persons(k)['transfer'],'Transfer support')
    result=angle(k,x,y,ref)
    return dict(source=k,angle=result,people=len(pairs),transfer=st.summary(pairs,'transfer-'+k).tolist(),
                draws=2000,human_fold=True,release=False)
