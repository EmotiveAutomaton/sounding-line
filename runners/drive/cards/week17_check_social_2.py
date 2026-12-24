"""Independent PLAY clock walk, within-person least squares and bootstrap.DESIGN CHECK (2026-12-23)
Lessons read: LESSONS sections 2 to 5 and CONTROLS sections 1 and 6.
Gates, null/alternative/direction: under both the null and the alternative,
require valid clocks, keys, sources and independent groups. Leakage biases gain in the positive
direction, while broken links can cause a false negative. Refuse both before interpretation.
Verdict bands per arm, exhaustive: refuse an invalid execution, hold an
unqualified or unsafe contrast, otherwise release only the declared scope.

"""
import csv
from pathlib import Path
from collections import Counter,defaultdict
from datetime import datetime
from math import exp,isfinite
import numpy as np
from scipy.linalg import pinv
from . import week17_play as spec
from .week15 import require,digest
from runners.stage14.common import read,freeze


def inputs(u):
    return spec.inputs()


def load(k):
    with spec.path(k).open(encoding='utf-8-sig',newline='') as handle:
        take=spec.SCHEMAS[k].split()
        return [{col:r[col] for col in take} for r in csv.DictReader(handle,delimiter='\t')]


def optional(a):
    if str(a).strip().lower() in ('nan','na','n/a','none','null','nat',''):
        return np.nan
    return float(a)


def collect(k,rows):
    name=spec.CLOCKS[k]
    bayer=k=='0076'
    game=k=='0075'
    by=defaultdict(list)
    for r in rows:
        when=str(r[name])
        time=datetime.fromisoformat(when).timestamp()/3600 if when.lower() not in ('nat','na','','n/a','nan') else np.nan
        day=int(float(r['day']))
        if bayer:
            key=int(float(r['beep']))
            prior=[optional(r[n]) for n in ('want_other_people','self_esteem','productive')]
            a=optional(r['interaction_playful'])
            p=optional(r['interaction_pleasant'])
            m=optional(r['interaction_meaningful'])
        elif game:
            key=time
            prior=[optional(r['needs_competence_satisfied']),
                   optional(r['needs_relatedness_satisfied'])-optional(r['needs_relatedness_frustrated'])]
            a=optional(r['gaming_progress'])+optional(r['gaming_relationships'])-optional(r['gaming_toxic'])
            p=optional(r['affective_valence'])
            m=r['played24hr']
        else:
            key=time
            prior=[optional(r['occup_success'])]
            a=optional(r['fun'])
            p=optional(r['occup_pleasure'])
            m=None
        by[r['id']].append((day,key,time,a,p,m,prior))
    components=[[] for _ in range(4 if bayer else 2 if game else 1)]
    for person in sorted(by):
        data=sorted(by[person],key=lambda z:z[:2])
        valid=[v[3] for v in data if isfinite(v[3])]
        if not valid:
            continue
        median=float(np.median(valid))
        repeated=Counter(r[2] for r in data)
        memory={}
        for i,(day,key,at,x,p,m,ys) in enumerate(data):
            if not isfinite(at) or repeated[at]>1:
                continue
            if bayer:
                if all(map(isfinite,[x,p,ys[0],m])):
                    components[-1].append((person,at,x,m,p,ys[0]))
                for j in [1,2]:
                    if isfinite(ys[j]):
                        memory[j]=(ys[j],at)
            if i==len(data)-1 or not isfinite(p) or not isfinite(x):
                continue
            d2,key2,t2,x2,_,status,new=data[i+1]
            if not t2>at or repeated[t2]!=1 or d2!=day+int(game):
                continue
            if (bayer and key2!=key+1) or (game and (m!='Yes' or status!='No')) or (not game and not x2<median):
                continue
            for j,y in enumerate(new):
                baseline,start=memory.get(j,(np.nan,at)) if bayer and j>0 else (ys[j],at)
                if isfinite(y) and isfinite(baseline):
                    components[j].append((person,at,x,y,p,baseline,t2-at,t2-start))
    return components


def fit(k,tables):
    order=sorted({row[0] for records in tables for row in records})
    allstats=[]
    proof=[]
    for j,records in enumerate(tables):
        index=np.searchsorted(order,[s[0] for s in records])
        rows=np.array([r[2:] for r in records],float)
        x,y,p,z=((rows[:,:4]-rows[:,:4].mean(0))/np.maximum(1.e-12,rows[:,:4].std(0))).T
        if rows.shape[1]==4:
            variables=[x*z,y,x,z,p,p**2,p**3,z**2]
        else:
            dt,age=rows[:,4:].T
            variables=[x,y,p,p**2,z,dt,z*np.exp(-age*.45)]
            if k=='0076' and j>0:
                variables.append(age)
        X=np.stack(variables,axis=1)
        starts=np.r_[0,np.flatnonzero(np.diff(index))+1]
        lengths=np.diff(np.r_[starts,len(index)])
        X-=np.repeat(np.add.reduceat(X,starts,axis=0)/lengths[:,None],lengths,axis=0)
        Z=X[:,2:]
        resid=X[:,:2]-Z@(pinv(Z,rtol=1.e-10)@X[:,:2])
        d=np.bincount(index,resid[:,0]**2,minlength=len(order))
        a=np.bincount(index,resid[:,0]*resid[:,1],minlength=len(order))
        count=int((d>1e-10).sum())
        require(count>=11,'Repeated people')
        allstats.append((a,d))
        proof.append(dict(rows=len(index),people=count,
                          keys=digest([(r[0],float(np.round(r[1],5))) for r in records])))
    return proof,allstats


def pool(estimates):
    w=[1/np.var(z,ddof=1) for _,z in estimates]
    return tuple(sum(v*t[i] for v,t in zip(w,estimates))/sum(w) for i in (0,1))


def trial(inputs):
    diary=[]
    coverage=[]
    for k in spec.IDS:
        proof,stats=fit(k,collect(k,inputs[k]))
        coverage.append(proof)
        m=len(stats[0][0])
        rng=np.random.default_rng(spec.SEEDS[k])
        values=[[] for _ in stats]
        for _ in range(20):
            counts=rng.integers(m,size=(100,m))
            for row,(a,d) in zip(values,stats):
                row.extend(np.sum(a[counts],1)/np.sum(d[counts],1))
        contrasts=[(a.sum()/d.sum(),np.asarray(v)) for v,(a,d) in zip(values,stats)]
        if k=='0076':
            attenuation=contrasts.pop()
        diary.append(pool(contrasts))
    point,samples=pool(diary)
    size=min(p['people'] for cohort in coverage for p in cohort)
    return dict(lead='SOCIAL-2',solver='independent',status='estimated',kind='closed',
                people=size,groups=size,support=coverage,fold_hash=digest(spec.SEEDS),
                membership=digest(coverage),requirements=bool(np.percentile(attenuation[1],97.5)<0),
                lower=float(np.percentile(samples,2.5)),upper=float(np.percentile(samples,97.5)),
                estimate=float(point),draws=samples.tolist(),tail=int(sum(samples<=0)))


def fixture(u):
    rows={k:spec.artificial(k).to_dict('records') for k in spec.IDS}
    record=trial(rows)
    require(record['requirements'] and record['lower']>0,'Missed planted carry')
    return dict(planted=True,subjects=96,alignment=record['membership'])


def assemble(u,d,token,replay=False):
    require(spec.g.barrier()['SOCIAL-2']['passed'],'Calibration refusal')
    path=d/'cell-independent.json'
    if not replay:
        primary=trial({k:load(k) for k in spec.IDS})
        freeze(path,dict(token=token,primary=primary,checksum=digest(primary)))
    doc=read(path)
    require(doc['token']==token and doc['checksum']==digest(doc['primary']),'Receipt')
    primary=doc['primary']
    return dict(unit=u,sample=primary['people'],primary=primary,rows=[dict(status=primary['status'])],
                limit='Independent reconstruction of the diary observations and paired draws.')
