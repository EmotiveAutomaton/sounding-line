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
from pathlib import Path
from functools import lru_cache
import numpy as np
from . import (week22_score as q, week22_model as m, week22_robust as rt, week22_trials as tr,
               week22_leak as leak, week22_contest as cnt, week22_voice as v, week22_cross as c,
               week22_oriented as o, week22_acoustic as a, week22_stats as st, week22_boredom as ou,
               week22_companion as cp)
from .week22_bank import need,sha,read,STAGE,freeze,atomic,now,rng
HUMAN=False
PEAK=3
FILES=q.FILES+['week22_score.py','week22_robust.py','week22_trials.py','week22_leak.py','week22_contest.py',
               'week22_boredom.py','week22_companion.py','week20_frames.py']
BASE=STAGE/'WEEK22'
R1=BASE/'private/r1'
CANDIDATES=['model-sun','model-bri','bias-c1-repair1','bias-urai','crema-spoken','c3b-spoken',
            'ravdess-rest','ravdess-positive','companion-sun','companion-bri']
WIDTH=10
LANES=4

def specs():
    prefix=read(BASE/'STAGE0_VERIFIED.json')['attempts']
    # The original ESCS rank mask was replaced before registration. No
    # superseded, failed, unsupported or sub-threshold stream gets a new draw.
    return {k:p for k,p in sorted(prefix.items()) if p['status']=='pass' and k!='os-bri'}

def review(args):
    need(len(args)==1 and args[0] in list(map(str,range(LANES))),'Lane')
    work=specs()
    need(len(work)==22 and all(p['panels']==200 for p in work.values()),'Bank registry')
    return dict(registry=sha(q.REG),source='R1',lane=int(args[0]),parents={k:q.parent(k)for k in work},
                predecessors={tag:cp.dependency(tag) for tag in CANDIDATES},width=WIDTH,start=200,end=2000,
                perturbations=['baseline','tails or skew','tails and observation gaps'])

def schedule(keys):
    # The first group touches all branches. Later blocks interleave large
    # and small designs so that a freed slot never waits for the slowest.
    for start in range(200,2000,WIDTH):
        for tag in keys:yield tag,start

@lru_cache(maxsize=22)
def inputs(tag):
    review=read(q.LOCAL/tag/'REVIEW.json')
    k=review['args'][0]
    if tag.startswith('os-identify'):
        ref=m.layout(k)
        return lambda i:(cnt.panel if i<800 else rt.identification)(k,ref,i)
    if tag.startswith('os-'):
        ref=c.layout(k)
        plan=m.contrast_plan(ref[0],ref[2],ref[1],k)
        stream='bri-common' if k=='bri' else k
        return lambda i:(m.draw if i<800 else rt.ordinal)(stream,i,ref,plan)
    if tag.startswith('decision-') or tag.startswith('ot-'):
        who,dt,treat=leak.prior_rows(k)
        g=np.unique(who,return_inverse=True)[1]
        signed=tag.startswith('decision-')
        folds=st.folds(g,'bias-'+k if signed else k)
        def trials(i):
            if i>=1400:
                use=rng('gap',tag,i).random(len(g))>.04
                group,f,lag,low=g[use],folds[use],dt[use],None if treat is None else treat[use]
            else:group,f,lag,low=g,folds,dt,treat
            if signed:return tr.panel(k,i,group,f,low,stress=i>=800)
            return (leak.panel if i<800 else rt.continuous)(k,i,group,f,lag,low)
        return trials
    if tag.startswith('ext-angle-'):
        n=q.proof.final(tag)['metadata']['people']
        return lambda i:o.panel(k,i,n-int(i>=1400)*int(.04*n),stress=i>=800)
    if tag.startswith('ext-cross-'):
        ref=c.layout(k)
        return lambda i:c.panel(k,i,ref,robust=i>=800)
    if tag.startswith('layout-'):
        key,arm=review['args']
        _,g,j,_,s=a.frame(key,arm,review['parameters'])
        need(s==q.proof.final(tag)['metadata']['support'],'Mask mismatch')
        def matched(i):
            take=np.ones(len(g),bool)
            if i>=1400:
                # Drop random redundant clips, protecting one per speaker-class.
                take=rng('clip',key,i).random(len(g))>.04
                take[np.unique(5*g+j,return_index=True)[1]]=True
            return a.panel(i,key,arm,g[take],j[take],stress=i>=800)
        return matched
    if tag.startswith('ow-'):
        return lambda i:(v.panel if i<800 else rt.artificial_voice)(i,k)
    need(tag=='ou-floor-repair1','Unimplemented estimator')
    return lambda i:(ou.simulate if i<800 else rt.floor)(i)

def acquire(directory,tag,start,owner):
    (directory/tag).mkdir(exist_ok=True,parents=True)
    p=directory/tag/f'{start:04d}.claim'
    try:
        with p.open('x',encoding='ascii')as f:f.write(owner)
    except FileExistsError:return False
    return True

def emit(d,tag,start,owner,n):
    data=[]
    func=inputs(tag)
    for i in range(start,start+WIDTH):
        ans=func(i)
        need(len(ans)==n and all(type(x)in (np.bool_,bool)for x in ans),'Signal dimension')
        data.append([i,*map(bool,ans)])
    target=R1/tag/f'{start:04d}.json'
    freeze(target,dict(owner=owner,source=tag,rows=data))
    need(read(target)['rows']==data,'Checkpoint verification')
    return sha(target)

def fixture():
    import tempfile
    seq=list(schedule(['x','y']))
    need(len(seq)==len(set(seq))==360 and seq[-1]==('y',1990),'Coverage')
    with tempfile.TemporaryDirectory()as folder:
        p=Path(folder)
        need(acquire(p,'x',200,'a') and not acquire(p,'x',200,'b') and acquire(p,'x',210,'b'),'Conflicting claims')
    sample=rng('fixture').normal(size=(35,2))
    need(rt.perturb(sample,rng('perturb')).shape==sample.shape,'Stress transform')
    return st.fixture() and ou.fixture() and v.fixture() and leak.fixture() and cnt.fixture()

def execute(d,rec):
    spec=specs()
    owner=d.name
    chunks={}
    for tag,start in schedule(spec):
        if not acquire(R1,tag,start,owner):continue
        atomic(d/'PROGRESS.json',dict(at=now(),completed=WIDTH*len(chunks),source=tag,start=start))
        chunks[f'{tag}/{start:04d}']=emit(d,tag,start,owner,len(spec[tag]['names']))
    return dict(source='deep',lane=owner,indices=WIDTH*len(chunks),chunks=chunks,release=False,human_fold=False)

def validate_depth():
    prefixes=specs()
    results={}
    expected=0
    for tag,old in prefixes.items():
        groups=[np.array(old['counts']),*[np.zeros(len(old['names']),int) for _ in range(3)]]
        for start in range(200,2000,WIDTH):
            p=R1/tag/f'{start:04d}.json'
            owner=p.with_suffix('.claim').read_text(encoding='ascii')
            need(owner in ['r1-lane-'+str(i) for i in range(LANES)],'Unexpected owner')
            lookup=manifest(owner)
            need(lookup['chunks'][f'{tag}/{start:04d}']==sha(p),'Lost tranche')
            r=read(p)
            need(r['owner']==owner and r['source']==tag and [v[0]for v in r['rows']]==list(range(start,start+WIDTH)),'Index drift')
            groups[1+(start-200)//600]+=np.array([v[1:]for v in r['rows']],int).sum(0)
            expected+=WIDTH
        counts=sum(groups)
        gates=[max(counts[:2])<=100 and sum(counts[:2])<=180 and counts[old['mid']]>=1850]
        if tag=='os-identify-life':gates[0]&=min(counts[2:])>=1850
        if tag=='ow-boundary':
            gates.append(max(counts[3:5])<=100 and sum(counts[3:5])<=180 and counts[5]>=1850)
        results[tag]=dict(names=old['names'],totals=counts.tolist(),parts=[x.tolist()for x in groups],passed=list(map(bool,gates)))
    need(expected==1800*len(prefixes) and expected==sum(manifest('r1-lane-'+str(i))['indices']for i in range(LANES)),'Duplicate or missing tranche')
    return results

@lru_cache(maxsize=LANES)
def manifest(owner):
    cp.dependency(owner)
    return read(q.LOCAL/owner/'RESULT.json')
