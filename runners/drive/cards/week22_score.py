"""Stage 15 Week 22, OS–OX. Qualified Stage 1. No release.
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
import json
import numpy as np
import pandas as pd
from . import week22_model as m, week22_cross as c, week20_source as src, week22_frameproof as proof
from .week22_bank import need, sha, read, rng, DESIGN, STAGE, freeze, now, atomic
from .week22_dispatch import validate,REG

HUMAN=True
PEAK=2
FILES=proof.FILES+['week22_frameproof.py','week22_dispatch.py','week22_run.py']
LOCAL=proof.LOCAL
END='MAS_POMP AUT_POMP REL_POMP R_POMP PUR_POMP M_POMP SWL_POMP'.split()

def parent(tag):
    audit=read(STAGE/'WEEK22/STAGE0_VERIFIED.json')['attempts'][tag]
    need(sha(LOCAL/tag/'BLOCK_DONE.json')==audit['terminal'] and audit['status']=='pass' and
         proof.final(tag)['qualified'],'Parent control '+tag)
    return audit['terminal']

def authorize(k):
    validate()
    frame=read(REG)['eligible'][k]
    history=proof.final('history-joint')
    need(frame==history['results'][k] and proof.audit(k)==frame and
         all(a['passes'] and a['minimum']>=11 for a in frame['history'].values()),'Contributor proof')
    if k=='bri':need(history['prior']['clear'],'Historical inventory')
    return frame

def review(args):
    k,=args
    need(k in ('bri','sun'),'Scope')
    return dict(key=k,arm='model',parent=parent(proof.BASE[k]),registry=sha(REG),frame=authorize(k),
                draws=2000,method='five whole-person folds, 99 fixed shams, basic interval')

def project(k):
    authorize(k)
    files={Path(e['path']).name:e for e in proof.paths(k)}
    def table(name,columns,na):
        p=src.pin(files[name])
        return pd.read_csv(p,encoding_errors='replace',usecols=columns,na_values=na)[columns].to_numpy(float)
    ref=c.layout(k)
    mask,sg,ix,o,f=ref
    if k=='sun':
        meta=src.completed('items-sun')['checks']
        need(meta['aligned'] and meta['key_ok'] and set(meta['s2_keyed'])=={'direct'} and
             np.array_equal(sg,meta['sign']),'Sample polarity')
        a,b=meta['names']
        v,w=[table('AspectsWB_'+name+'.csv',items,['-999','-9999'])for name,items in [('1_Sample1',a),('2_Sample2',b)]]
        x=np.vstack([(v-3)*sg,w-3])
        y=table('AspectsWB_5_CombinedPOMP.csv',END,['-999','-9999'])
        need(np.array_equal(mask,np.isfinite(x)) and np.nanmin(y)>=0 and np.nanmax(y)<=1,'Sun bounds')
    else:
        fields=read(src.path('open/escs-goldberg-94/SCHEMA.json'))['tables'][0]['fields'][1:]
        ids=read(DESIGN/'BRI_400_BLIND_KEY.json')
        need(fields[94:]==['bri'+str(j+1)for j in range(400)],'BRI column order')
        data=table('bfas_bri.csv.gz',fields,['','.'])
        with np.load(m.path(k),allow_pickle=False)as z:
            need(np.array_equal(z['mask'],np.isfinite(data)),'ESCS sentinel drift')
        need(np.isin(data[np.isfinite(data)],np.arange(1,6)).all(),'ESCS scale')
        x=(data[:,:94]-3)*sg
        scores=[]
        for key in ids['scales']:
            take=[fields.index(i) for i,t,_ in ids['items']if t==key]
            v=np.maximum(0.,data[:,take]-2)
            n=np.isfinite(v).sum(1)
            scores.append(np.where(2*n>=len(take),np.nansum(v,axis=1)/n.clip(min=1),np.nan))
        y=np.column_stack(scores)
    need(np.max(abs(x[np.isfinite(x)]))<=2 and np.array_equal(np.isfinite(y),o),'Scale or missingness')
    return np.nan_to_num(x),np.nan_to_num(y),ref

def blocks(x,y,ref,plans):
    # Per-respondent moment rows for the true split only. Fold-wise replacement
    # makes it impossible for a resampled respondent to leak across the boundary.
    mask,sg,ix,o,f=ref
    allrows=[]
    for cells in plans:
        z,ok=m.contrast(x,mask,cells)
        u=ok[:,0,None]&o
        q=z[:,0,None]
        allrows.append(np.stack(np.broadcast_arrays(u,u*q,u*q*q,u*y,u*y*y,u*q*y),axis=2))
    return np.concatenate(allrows,axis=1)

def fold_stat(a):
    n,s,x,t,y,q=np.moveaxis(a,-1,0)
    size=n.clip(min=1.)
    scale=(x-s*s/size)*(y-t*t/size)
    return np.where((scale>1e-12)&(n>=3),(q-s*t/size)*np.sqrt((n-1).clip(min=0)/scale.clip(min=1e-12)),0)

def bootstrap(k,z,ref,d=None):
    use=z[:,:,0].any(1)
    f=ref[-1]
    slices=[z[use&(f==i)]for i in range(5)]
    active=int(use.sum())
    denom=5*z.shape[1]*active
    r=rng('primary-boot',k)
    draws=[]
    for start in range(0,2000,25):
        parts=[]
        for block in slices:
            a=r.integers(len(block),size=(25,len(block)))
            weights=np.stack([np.bincount(row,minlength=len(block))for row in a])
            parts.append((weights@block.reshape(len(block),-1)).reshape(25,z.shape[1],6))
        held=np.stack(parts)
        train=held.sum(0)-held
        draws.extend((fold_stat(train)*fold_stat(held)).sum(axis=(0,2))/denom)
        if d and start%250==0:atomic(d/'PROGRESS.json',dict(at=now(),completed=start+25))
    return np.array(draws)

def analyze(k,x,y,ref,d=None):
    mask,sg,ix,obs,f=ref
    plan=m.contrast_plan(mask,ix,sg,k)
    scores,ranks,peak=m.statistic(x,y[:,None,:],ref,plan,True)
    z=blocks(x,y,ref,plan)
    use=z[:,:,0].any(1)
    n=int(use.sum())
    need(set(np.flatnonzero(use))==proof.persons(k)['model'],'Primary changed')
    theta=float(scores[0,0]/(n*z.shape[1]))
    samples=bootstrap(k,z,ref,d)
    need(np.isfinite(samples).all(),'Bootstrap')
    lo,hi=2*theta-np.quantile(samples,[.975,.025])
    p=(1+int(np.sum(samples>=2*theta)))/2001
    elig=ranks[0]<=2 and peak[0]>2.80 and lo>0
    result=dict(people=n,rank=int(ranks[0]),peak=float(peak[0]),estimate=theta,lower=float(lo),upper=float(hi),
                p=float(p),gated=float(p if elig else 1),draws=2000)
    return result,samples,scores[:,0]/(n*z.shape[1])

def fixture():
    a=rng('unit-primary').normal(size=(50,2))
    p,q=a.T
    row=np.array([50,sum(p),p@p,sum(q),q@q,p@q])
    need(abs(fold_stat(row)-7*np.corrcoef(a.T)[0,1])<1e-12,'Independent correlation')
    return m.fixture() and src.controls()

def execute(d,rec):
    k=rec['args'][0]
    result,draws,ranks=analyze(k,*project(k),d=d)
    p=d/'work/resample.npz'
    np.savez(p,replicates=draws,statistics=ranks)
    return dict(source=k,arm='model',candidate=result,product=sha(p),human_fold=True,release=False)
