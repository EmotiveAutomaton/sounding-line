"""SOCIAL-3. Finish the held-source descriptions and refit room-level contrasts.
DESIGN CHECK (2026-12-25)
Lessons read: LESSONS sections 2 to 5 and CONTROLS sections 1 and 6.
Gates, null/alternative/direction: under the null, resampling turns can lower
uncertainty spuriously. Under the alternative, singular columns may hide
useful variation. Resample whole meetings jointly and test identification.
Verdict bands per arm, exhaustive: refuse changed parent records. Suppress
sparse, unsupported or flat terms. Never pool protocols or infer face contact.
"""
from pathlib import Path
import numpy as np
from runners.stage14.common import REPO,read,freeze,atomic,now,filehash
from .week15 import require,digest
from . import week17_social_video as video,week17_forums as forum,week17_dialogue_sources as chat
from . import week17_discussion as room,week17_joint_records as auth

w=video.w
UNITS=['W17-SOCIAL-3']
PARENTS=video.PARENTS
MEMORY,FORECAST=3,120
DOC=w.DESIGN/'SOCIAL_TABLE.md'
OPEN=[(forum,'cell-forum.json'),(chat,'cell-room.json'),(room,'cell-discussion.json')]
TARGETS=('entry_speed','exploration','new_authors','others','word_rate','energy_onsets')
TERMS=('compression','novelty','link')


def sources():
    return video.sources()+[Path(x.__file__) for x in (video,room,chat,forum,auth)]+[
        DOC,REPO/'tests/test_week17_social_table.py',REPO/'tools/week17_social_successor.py']+[
        w.RAW/u/n for mod,cell in OPEN for u in mod.UNITS for n in
        (cell,'COST.json','CHECKS.json','RESERVATION.json','RESULT.json','COMPLETE.json')]


def inputs(u):
    require(u in UNITS,'Unknown summary')
    return sources()+[w.RAW/x/name for x,cell in
        [(video.v.UNITS[0],'cell-turn-support.json'),(video.UNITS[0],'cell-video.json')]
        for name in (cell,'COST.json','CHECKS.json','RESERVATION.json','RESULT.json','COMPLETE.json')]


def parent(mod,key,cell):
    d=auth.engineering(key)
    done=read(d/'COMPLETE.json')
    a=read(d/cell)
    require(read(d/'CHECKS.json')['files'][cell]==filehash(d/cell) and
            a.get('review',a.get('token'))==done['review'] and
            a['sha']==digest(a['data']),'Stale open component')
    return a['data']


def gather():
    parts={u:parent(m,u,k) for m,k in OPEN for u in m.UNITS}
    require(len(parts)==12 and len(room.UNITS)==len(forum.UNITS)==5,'Roster drift')
    for u in forum.UNITS+chat.UNITS:
        d=parts[u]
        if 'hold' in d:
            require(u=='W17-SOCIAL-3-phone','Unexpected clock hold')
            continue
        require({(r['endpoint'],r['term']) for r in d['terms']}==
              {(target,key) for target in TARGETS[:4] for key in TERMS},'Open endpoints')
    shards=[parts[u] for u in room.UNITS]
    require(len({r['partition'] for r in shards})==1 and len({r['shard'] for r in shards})==5,
            'Duplicated room shard')
    return parts


def ready():
    video.ready()
    gather()
    d=auth.engineering(video.UNITS[0])
    require(video.assemble(video.UNITS[0],d,read(d/'COMPLETE.json')['review'],True)
            ==read(d/'RESULT.json'),'Changed private video receipt')


def solve(g):
    # Require that the coefficient, rather than every nuisance parameter, is estimable.
    a=g[:11,:11]
    inverse=np.linalg.pinv(a,hermitian=True,rcond=1.e-10)
    unique=np.max(np.abs((inverse@a-np.eye(11))[:3]),axis=1)<1.e-7
    return (inverse@g[:11,11:])[:3],unique


def meetings(grams,tick):
    require(all(g.shape==(17,17) and np.isfinite(g).all() and np.allclose(g,g.T) for g in grams),
            'Gram shape')
    if len(grams)<11:
        return dict(hold='Independent meetings below floor')
    g=np.stack(grams)
    total=g.sum(0)
    scale=np.sqrt(np.maximum(np.diag(total),1.e-18))
    g=g/scale[:,None]/scale[None,:]
    whole=g.sum(0)
    point,unique=solve(whole)
    ok=np.repeat(unique[:,None],6,axis=1)
    # Count meeting support for each partial predictor and endpoint.
    for j in range(3):
        others=[i for i in range(11) if i!=j]
        projection=np.zeros(17)
        projection[j]=1
        projection[others]=-np.linalg.pinv(whole[np.ix_(others,others)],hermitian=True,
                  rcond=1.e-10)@whole[others,j]
        active=(projection@g@projection)>1.e-12
        for k in range(6):
            ok[j,k]&=(active & (g[:,11+k,11+k]>1.e-12)).sum()>=11
    rng=np.random.default_rng(2026122504)
    draws=[]
    for i in range(2000):
        if i%250==0:
            tick(i)
        rows=rng.integers(len(g),size=len(g))
        estimate,valid=solve(g[rows].sum(0))
        ok&=valid[:,None]
        draws.append(estimate)
    lo,hi=np.quantile(draws,[.025,.975],axis=0)
    require(np.isfinite([point,lo,hi]).all(),'Invalid fit')
    result=[]
    for j,name in enumerate(TERMS):
        for k,dep in enumerate(TARGETS):
            r=dict(term=name,endpoint=dep)
            if ok[j,k] and hi[j,k]-lo[j,k]>1.e-12:
                r.update(estimate=float(point[j,k]),low=float(lo[j,k]),high=float(hi[j,k]))
            else:
                r.update(withheld=True)
            result.append(r)
    return dict(terms=result)


def fixture(u):
    require(u in UNITS,'Scope')
    rng=np.random.default_rng(88)
    x=rng.normal(size=(44,17))
    beta=np.linalg.lstsq(x[:,:11],x[:,11:],rcond=None)[0]
    a,ok=solve(x.T@x)
    require(ok.all() and np.allclose(beta[:3],a),'Independent solver mismatch')
    x[:,1]=x[:,0]
    _,ok=solve(x.T@x)
    require(list(ok)==[False,False,True],'Collinearity')
    return dict(checked=True,release=False)


def assemble(u,d,token,replay=False):
    require(u in UNITS,'Scope')
    rows=gather()
    p=d/'cell-summary.json'
    if not replay:
        grams=[np.asarray(r['gram'],float) for unit in room.UNITS
               for r in rows[unit]['rows'] if 'gram' in r]
        def tick(i):
            atomic(d/'WORK.json',dict(at=now(),replicate=i,total=2000))
        result=meetings(grams,tick)
        require(result==meetings(grams,lambda i:None),'Bootstrap disagreement')
        freeze(p,dict(review=token,sha=digest(result),data=result,release=False))
    saved=read(p)
    require(saved['review']==token and not saved['release'] and saved['sha']==digest(saved['data']),
            'Summary mismatch')
    units=[*rows,video.v.UNITS[0],video.UNITS[0]]
    # Parent data never move into a public table. References are verified by the filing path.
    return dict(unit=u,sample=len(units),rows=[dict(part=k,sha=filehash(auth.engineering(k)/'COMPLETE.json'))
                for k in units],release=False,limit='Separate site, forum, phone, meeting and video evidence. '
                'Clock holds stay visible. No private release or cross-cohort verdict.')
