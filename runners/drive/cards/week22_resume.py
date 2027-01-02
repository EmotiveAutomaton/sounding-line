"""Stage 15 Week 22, OS–OX. Blinded controls only.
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
from collections import Counter
import numpy as np
from . import week22_deep as deep, week22_stats as st
from .week22_voice import SPEECH,BURST,POSITIVE,features,volume,boundary,compare
from .week22_bank import need,rng,read,sha,freeze,atomic,now
from tools import week22_depth_recovery as evidence

HUMAN=False
PEAK=deep.PEAK
FILES=deep.FILES+['week22_deep.py']
SEAL_HASH='59a89e0298429100d6e7c18ed494809d3a9026ae49a31cf1d8794f52dbd7b923'

def review(args):
    need(args==['0'] and sha(evidence.SEAL)==SEAL_HASH,'Recovery manifest')
    prefix=read(evidence.SEAL)
    parent=evidence.W/evidence.OLD
    original=read(parent/'REVIEW.json')
    need(sha(parent/'REVIEW.json')==evidence.TRIGGER and original['parameters']==deep.review(args)
         and not original['human_fold'] and original['module']=='deep','Original review')
    need(all(sha(evidence.ROOT/k)==h for k,h in prefix['files'].items()),'Original exit')
    return dict(**original['parameters'],preserved=SEAL_HASH,prior=prefix['indices'],remaining=13000,
                first=evidence.STOP,repair='OW synthetic gap only. Retain first clip of otherwise empty actor class.')

def gap_mask(g,j,u,n):
    cells=4*g+j
    keep=u>.04
    support=np.bincount(cells[keep],minlength=4*n)
    missing=np.flatnonzero(support==0)
    if missing.size:
        # Protect only unsupported cells. Never consult features, labels of
        # the experimental worlds or test results and never draw new uniforms.
        codes,first=np.unique(cells,return_index=True)
        need(np.array_equal(codes,np.arange(4*n)),'Incomplete original strata')
        keep[first[missing]]=True
    need(np.bincount(cells[keep],minlength=4*n).min()>0,'Incomplete support')
    return keep,int(missing.size)

def artificial_voice(i,arm,repairs):
    r=rng('OW',arm,i)
    out=[{} for _ in range(3)]
    sources={**SPEECH,**BURST} if arm=='volume' else POSITIVE
    for k,(N,n) in sources.items():
        g,j,x=features(N,n,r)
        x+=.16*r.standard_t(4,x.shape)
        if i>=1400:
            use,restored=gap_mask(g,j,r.random(len(g)),N)
            if restored:
                repairs[k]=repairs.get(k,0)+restored
            x,j,g=x[use],j[use],g[use]
        f=st.folds(g,k)
        # A recording-wide gain or colour shift is constant within speaker.
        shift=np.where(g[:,None]%2,1.,-1.)*np.array([3.,0.,.7,0.,0.,0.])
        for world in range(3):
            raw=x.copy()
            if world:raw+=shift
            if arm=='volume':
                raw[j>=2,0]+=1.2
                if world==2:
                    raw[j==1]+=np.array([1.6,.5,-1.,.6,.5,.3] if k in BURST else [-.25,.1,.1,.1,.1,.2])
                elif world==1:
                    raw[j==1,0]+=.25
                out[world][k]=volume(g,f,raw,j)
            else:
                raw[j==1,1]+=.95
                raw[j>=2,1]+=.95
                if world==2:
                    raw[j==3,2]+=1.7
                out[world][k]=boundary(g,f,raw,j)
    if arm=='volume':
        return [compare([v[k] for k in BURST],[v[k] for k in SPEECH]) for v in out]
    return [bool(np.all(st.ztest(v['ravdess']))) for v in out] + [
        bool(np.all(st.ztest(v[k]))) for k in BURST for v in out]

def fixture():
    g=np.repeat(np.arange(12),8)
    j=np.tile(np.arange(4),24)
    u=np.ones(len(g))
    u[[0,4,1,-1,-5]]=0
    use,n=gap_mask(g,j,u,12)
    need(n==2 and np.array_equal(np.flatnonzero(~use),[1,4,95]),'Interior and terminal dropout')
    a,b=gap_mask(g,j,np.ones(len(g)),12)
    need(a.all() and b==0,'Intact mask')
    # Exercise sparse four-class fixtures of the failing shape without
    # consuming any indexed simulation or opening an outcome file.
    rand=rng('sparse-fixture')
    g,j,x=features(49,382,rand)
    keep=(4*g+j!=195)&(4*g+j!=163)
    take,n=gap_mask(g,j,keep.astype(float),49)
    need(n==2 and take.sum()==keep.sum()+2,'Tail support')
    for method,width in [(boundary,2),(volume,3)]:
        out=method(g[take],st.folds(g[take],'artificial'),x[take],j[take])
        need(out.shape==(49,width) and np.isfinite(out).all(),'Actor rows')
    return deep.fixture()

def remaining(spec,prior):
    keys=[f'{tag}/{i:04d}' for tag,i in deep.schedule(spec)]
    done=len(prior['chunks'])
    need(len(keys)==len(set(keys))==3960 and set(keys[:done])==set(prior['chunks'])
         and keys[done]==evidence.STOP and len(keys[done:])==1300,'Disjoint continuation')
    return keys[done:]

def execute(d,rec):
    need(d.name==evidence.NEW and rec['parameters']==review(['0']),'Assigned supervisor')
    spec=deep.specs()
    prior=evidence.verify(spec)
    pending=remaining(spec,prior)
    chunks={}
    repairs=Counter()
    for key in pending:
        tag,number=key.split('/')
        start=int(number)
        need(deep.acquire(evidence.OUT,tag,start,d.name),'Duplicate claim')
        atomic(d/'PROGRESS.json',dict(at=now(),completed=prior['indices']+len(chunks)*deep.WIDTH,
                                     source=tag,start=start,recovered=len(chunks)*deep.WIDTH))
        rows=[]
        for i in range(start,start+deep.WIDTH):
            if tag in ('ow-boundary','ow-volume'):
                need(i>=1400,'Unstressed index')
                ans=artificial_voice(i,tag[3:],repairs)
            else:
                ans=deep.inputs(tag)(i)
            need(len(ans)==len(spec[tag]['names']) and all(type(x) in (np.bool_,bool) for x in ans),'Dimension')
            rows.append([i,*map(bool,ans)])
        path=evidence.OUT/(key+'.json')
        freeze(path,dict(owner=d.name,source=tag,rows=rows))
        need(read(path)['rows']==rows,'Write verification')
        chunks[key]=evidence.check_chunk(path,tag,start,d.name,len(spec[tag]['names']))
    need(set(chunks)==evidence.inventory(evidence.OUT,'claim')==evidence.inventory(evidence.OUT,'json'),
         'Checkpoint coverage')
    need(evidence.verify(spec)==prior,'Old ranges changed')
    return dict(source='deep',lane=d.name,indices=len(chunks)*deep.WIDTH,chunks=chunks,release=False,
                preserved=SEAL_HASH,restored_clips=dict(repairs),human_fold=False)
