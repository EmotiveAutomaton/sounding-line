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
from collections import Counter
import numpy as np
from . import (week22_score as q,week22_deep as deep,week22_companion as cp,
               week22_stats as st,week22_acoustic as audio,week22_soundscore as sound,
               week20_source as src,week22_leak as leak)
from .week22_bank import read,sha,need,freeze,rng,now,atomic
HUMAN=True
PEAK=2
FILES=deep.FILES+['week22_deep.py','week22_soundscore.py']

def owners():
    # A prepared lane has no claims and contributes zero. Never start a lane
    # simply to make a reconciler count its manifest.
    active={}
    for i in range(deep.LANES):
        tag='r1-lane-'+str(i)
        if (q.LOCAL/tag/'OWNER.json').exists():
            active[tag]=cp.dependency(tag)
    need(active,'No completed workers')
    return active

def audit():
    prefixes=deep.specs()
    launched=owners()
    manifest={name:deep.manifest(name) for name in launched}
    check={}
    for owner,record in manifest.items():
        need(len(record['chunks'])*deep.WIDTH==record['indices'],'Measured coverage')
        for key,digest in record['chunks'].items():
            need(key not in check,'Double owner')
            check[key]=(owner,digest)
    totals={}
    for tag,info in prefixes.items():
        parts=[np.array(info['counts'],int)]+[np.zeros(len(info['names']),int) for _ in range(3)]
        for _,first in deep.schedule([tag]):
            key=f'{tag}/{first:04d}'
            owner,digest=check.pop(key)
            p=deep.R1/(key+'.json')
            need(sha(p)==digest and p.with_suffix('.claim').read_text()==owner,'R1 provenance')
            block=read(p)
            rows=block['rows']
            need(block['source']==tag and block['owner']==owner and
                 [a[0]for a in rows]==list(range(first,first+deep.WIDTH)) and
                 all(all(type(x)is bool for x in a[1:]) and len(a)==1+len(info['names']) for a in rows),'R1 coverage')
            parts[1+(first-200)//600]+=np.array([a[1:] for a in rows],int).sum(0)
        total=sum(parts)
        def gate(j,m):
            return bool(max(total[j:j+2])<=100 and sum(total[j:j+2])<=180 and total[m]>=1850)
        passed=gate(0,info['mid'])
        if tag=='os-identify-life':passed=bool(passed and min(total[2:])>=1850)
        row=dict(total=total.tolist(),segments=[a.tolist()for a in parts],passed=passed,panels=2000)
        if tag=='ow-boundary':row['second_layout']=gate(3,5)
        totals[tag]=row
    need(not check and len(list(deep.R1.glob('*/*.claim')))==len(list(deep.R1.glob('*/*.json')))==len(prefixes)*1800//deep.WIDTH,'Unowned residual')
    return totals

def review(args):
    phase,=args
    need(phase in ('atlas','grid'),'R2/R3')
    if phase=='atlas':
        return dict(registry=sha(q.REG),phase=phase,owners=owners(),source=q.authorize('bri'))
    return dict(registry=sha(q.REG),phase=phase,atlas=cp.dependency('r2-atlas'),
                speech={k:q.authorize(k)for k in ('ravdess','crema','c3b')})

def correlation(x,y):
    x=x-x.mean(0)
    y=y-y.mean(0)
    scale=np.outer(np.linalg.norm(x,axis=0),np.linalg.norm(y,axis=0))
    need((scale>1e-12).all(),'Unsupported variation')
    return x.T@y/scale

def atlas(x,y,ref,idx):
    mask,sg,ix,o,f=ref
    a=np.column_stack([np.where(mask[:,ix==j],x[:,ix==j],0.).sum(1)/mask[:,ix==j].sum(1).clip(min=1)
                       for j in range(10)])[idx]
    need(o[idx].all() and np.isfinite(a).all(),'Atlas cells')
    out=correlation(a,y[idx])
    r=rng('atlas')
    values=[]
    for _ in range(2000):
        draw=r.integers(len(idx),size=len(idx))
        values.append(correlation(a[draw],y[idx[draw]]))
    return np.stack([out,*np.quantile(values,[.025,.975],axis=0)],-1)

def grid(k,arm):
    q.authorize(k)
    keep,g,j,levels,info=audio.frame(k,arm,audio.review([k,arm]))
    need(info['history'],'Unapproved voices')
    x=sound.signal(k,keep)
    folds=st.folds(g,k)
    reports={}
    for scope,v in [('timing-energy',x[:,:2]),('spectrum',x[:,2:])]:
        model=audio.measures(arm,g,folds,v,j)
        reports[scope]=st.summary(model,k+'-'+arm+'-'+scope).tolist()
    if k=='crema':
        # The neutral recordings have no separate level. Within each rung
        # keep only shared carrier phrases and require the original speakers.
        raw={}
        for key,actor,s,e,i in audio.inventory(k):raw.setdefault(key,s)
        phrase=np.array(list(raw.values()))[keep]
        u=set(g)
        for level in ('LO','MD','HI'):
            mask=(levels==level)|(j==0)
            common=set.intersection(*[set(phrase[mask&(j==v)]) for v in range(5)])
            mask&=np.isin(phrase,list(common))
            table=np.bincount(5*g[mask]+j[mask],minlength=len(u)*5)
            if not common or table.min()==0 or not src.history(u,[u],[set(g[mask])]):
                reports[level]='No complete matched actor and carrier partition'
                continue
            model=audio.measures(arm,g[mask],folds[mask],x[mask],j[mask])
            reports[level]=st.summary(model,k+level).tolist()
    return reports

def fixture():
    x=np.arange(22.).reshape(-1,1)
    need(np.allclose(correlation(x,np.hstack([x,-x])),[1.,-1.]),'Correlation')
    return src.controls()

def execute(d,rec):
    if rec['args']==['atlas']:
        r1=audit()
        freeze(d/'R1.json',r1)
        if not r1['os-bri-common']['passed']:
            return dict(hold='Depth gate',audit=sha(d/'R1.json'),human_fold=True,release=False)
        ids=sorted(q.proof.persons('bri')['atlas'])
        need(len(ids)==rec['parameters']['source']['history']['atlas']['people'],'Atlas support')
        v=atlas(*q.project('bri'),idx=ids)
        return dict(candidate=v.tolist(),people=len(ids),draws=2000,audit=sha(d/'R1.json'),release=False,human_fold=True)
    root=q.LOCAL/'r2-atlas'
    need(sha(root/'R1.json')==read(root/'RESULT.json')['audit'],'Depth drift')
    r1=read(root/'R1.json')
    trials={'OT':'No calibrated diary lag. Trial response descriptions do not measure elapsed diary effects.',
            'OU':'Incomplete channel and reliability support. No human Tobit or POMP comparison.',
            'C3B_levels':'No intensity annotations', 'C3':'Matched positive control held'}
    for k,arm in [('ravdess','positive'),('crema','spoken'),('c3b','spoken')]:
        tag='layout-'+k+'-'+arm
        trials[tag]=grid(k,arm) if r1[tag]['passed'] else 'Depth gate'
    with np.load(leak.design('0019'),allow_pickle=False)as z:
        same=z['same']&np.isfinite(z['dt'])
        counts=np.histogram(z['dt'][same],bins=[15,60,180,360])[0].tolist()
    return dict(candidate=trials,timing_support=counts,human_fold=True,release=False)
