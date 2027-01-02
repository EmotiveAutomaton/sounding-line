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
"""Independent typed CSV replay of the pre-outcome BRI key and atlas."""
import csv,gzip
from pathlib import Path
import numpy as np
from .week22_check import (q,src,ASPECTS,ROOT,read,DESIGN,need,stream,split,differences,
                           vectors,statistic,standard,compare,summary,sha)

def code(value,direction):
    need(direction in (-1,1),'No unsigned scored item')
    if not np.isfinite(value):return np.nan
    need(value in (1,2,3,4,5),'Raw BRI category')
    return {1:(0,0,1,2,3),-1:(3,3,2,1,0)}[direction][int(value)-1]

def records():
    q.authorize('bri')
    index={Path(e['path']).name:src.pin(e)for e in q.proof.paths('bri')}
    key=read(DESIGN/'BRI_400_BLIND_KEY.json')
    items={t['item']:t for t in read(index['BFAS_94_KEY.json'])['items']}
    with gzip.open(index['bfas_bri.csv.gz'],'rt',encoding='utf-8-sig') as f:
        rows=csv.reader(f)
        fields=next(rows)[1:]
        a=np.array([[float(v) if v.strip() not in ('','.') else np.nan for v in row[1:]] for row in rows])
    sign=np.array([items[t]['sign'] for t in fields[:94]])
    ix=np.array([ASPECTS.index(items[t]['aspect'].lower()) for t in fields[:94]])
    x=(a[:,:94]-3)*sign
    criteria=[]
    for group in key['scales']:
        columns=[(fields.index(name),pol) for name,cat,pol in key['items'] if cat==group]
        out=np.full(len(a),np.nan)
        for i,row in enumerate(a):
            valid=[code(row[k],pol) for k,pol in columns if np.isfinite(row[k])]
            if 2*len(valid)>=len(columns):out[i]=sum(valid)/len(valid)
        criteria.append(out)
    y=np.array(criteria).T
    need(np.isin(sign,[-1,1]).all() and np.nanmax(abs(x))<=2 and np.nanmin(y)>=0 and
         np.nanmax(y)<=3 and y.shape==(778,12),'Signed range')
    return x,sign,ix,y,stream('respondent','bri').permutation(len(x))%5

def verify_model(k,a):
    x,s,ix,y,f=a
    labels=split(k,s,ix)
    scores=[]
    for j,row in enumerate(labels.T):
        z,parts=differences(k,x,s,ix,row)
        v=vectors(z,y)
        groups=[v[(f==t)&v[:,0].any(1)] for t in range(5)]
        block=np.stack([g.sum(0) for g in groups])
        n=sum(map(len,groups))
        scores.append(statistic(block,n if j==0 else count))
        if not j:
            peak=np.max(np.abs(standard(block.sum(0))))
            orig=groups
            count=n
            both=parts
    need(count==len(q.proof.persons(k)['model']),'Cohort changed')
    rank=1+sum(v>=scores[0] for v in scores[1:])
    r=stream('primary-boot',k)
    draws=[]
    for _ in range(80):
        batches=[]
        for v in orig:
            draw=r.integers(len(v),size=(25,len(v)))
            freq=np.zeros((25,len(v)))
            np.add.at(freq,(np.arange(25)[:,None],draw),1.)
            batches.append(np.einsum('ij,jmn->imn',freq,v,optimize=True))
        draws.extend(statistic(np.stack(batches),count))
    raw=np.array(draws)
    theta=scores[0]
    lo,hi=np.quantile(theta*2-raw,[.025,.975])
    p=(1+np.sum(raw>=2*theta))/2001.
    r=read(ROOT/'model-bri-key2'/'RESULT.json')
    path=ROOT/'model-bri-key2'/'work/resample.npz'
    need(sha(path)==r['product'],'Draw digest')
    with np.load(path,allow_pickle=False)as bundle:
        e=max(compare(bundle['statistics'],scores),compare(bundle['replicates'],raw))
    candidate=r['candidate']
    check=dict(people=count,rank=rank,peak=peak,estimate=theta,lower=lo,upper=hi,p=p,
               gated=p if rank<=2 and peak>2.8 and lo>0 else 1.,draws=2000)
    need(set(check)==set(candidate),'Score keys')
    return max(e,max(compare(v,candidate[name])for name,v in check.items())),both

def summary(x,seed):
    r=stream('bootstrap',seed)
    samples=[]
    for _ in range(2000):samples.append(x[r.integers(len(x),size=len(x))].mean(axis=0))
    return np.column_stack([x.mean(axis=0),np.percentile(samples,[2.5,97.5],axis=0).T])

def extras(k,data,halves):
    x,s,ix,y,f=data
    rows=np.zeros((len(y),2))
    support=np.zeros(len(y),int)
    for fold in range(5):
        for i in range(3):
            for j in range(y.shape[1]):
                v=np.column_stack([halves[:,i,:],y[:,j]])
                ok=np.isfinite(v).all(1)
                train=v[ok&(f!=fold)]
                keep=ok&(f==fold)
                if len(train)<11 or not keep.any():continue
                z=(v-train.mean(0))/train.std(0)
                coef=np.corrcoef(train.T)[:2,2]
                rows[keep]+=z[keep,1::-1]*z[keep,2:]*coef
                support[keep]+=1
    use=support>0
    value=summary(rows[use]/support[use,None],'transfer-'+k)
    candidate=read(ROOT/'companion-bri-key2'/'RESULT.json')
    e=compare(candidate['transfer'],value)
    ok=sorted(q.proof.persons(k)['angle'])
    a=np.column_stack([np.nanmean(x[ok][:,ix==j],axis=1) for j in [0,1,4,5]])
    v=np.column_stack([a[:,2:].mean(1),a[:,:2].mean(1),y[ok][:,[1,2]if k=='sun'else [10,4]]])
    def angle(z):
        c=np.corrcoef(z.T)[:2,2:]
        return np.arctan2(c[0,1]-c[1,0],np.trace(c)),np.linalg.det(c)/np.linalg.norm(c,ord=2)
    theta,sv=angle(v)
    need(candidate['angle']['identified']==(sv>.10),'Orientation')
    if sv>.10:
        r=stream('rotation',k)
        boot=np.array([angle(v[r.integers(len(v),size=len(v))])[0] for _ in range(2000)])
        ci=np.percentile(np.angle(np.exp(1j*(boot-theta))),[2.5,97.5])+theta
        e=max(e,compare(candidate['angle']['angle'],[theta,*ci]))
    return e


def atlas(data):
    x,_,ix,y,_=data
    ids=np.array(sorted(q.proof.persons('bri')['atlas']),dtype=int)
    # Rebuild common permutation support from the CSV without using the primary mask.
    values=x.copy()
    s=data[1]
    for j in (1,3,4):
        for pol in (-1,1):
            positions=np.flatnonzero((s==pol)&(ix//2==j))
            n0=sum(ix[positions]%2==0)
            for person in ids:
                n=np.isfinite(values[person,positions]).sum()
                if n<=n0 or n<=len(positions)-n0:
                    values[person,positions]=np.nan
    a=np.stack([np.nanmean(values[ids][:,ix==j],axis=1)for j in range(10)],axis=1)
    z=np.column_stack((a,y[ids]))
    need(np.isfinite(z).all(),'Complete profile')
    def corr(rows):return np.corrcoef(rows,rowvar=False)[:10,10:]
    r=stream('atlas')
    draws=[corr(z[r.integers(len(ids),size=len(ids))]) for _ in range(2000)]
    out=np.stack([corr(z),*np.percentile(draws,[2.5,97.5],axis=0)],axis=-1)
    result=read(ROOT/'r2-atlas-key2/RESULT.json')
    need(result['people']==len(ids) and result['draws']==2000,'Atlas roster')
    return compare(out,result['candidate'])

def execute():
    data=records()
    err,halves=verify_model('bri',data)
    error=max(err,extras('bri',data,halves),atlas(data))
    return dict(source='bri',rank_verified=True,draws=2000,permutations=99,maximum_error=error,
                atlas_checked=True,human_fold=True,release=False)
