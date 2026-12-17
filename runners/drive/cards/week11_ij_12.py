"""AQ12. Setting indicators in the momentary form of diary 0062.

DESIGN CHECK (2026-12-16)
Lessons read: LESSONS §§2–5, L73 and L132, CONTROLS §1.
Gates, null/alternative/direction: Under the null too few common settings make a third
pattern unidentifiable. Under the alternative the held-out excess exceeds
the matched null margin with at most one of twenty shuffles reaching it.
The direction of failure is as follows. sparse levels and curved readouts can imitate extra dimensions.
Count settings first. Require four each reaching five percent before any fit.
Verdict bands per arm, exhaustive: close below support. For each rank, void or
two false alarms in any absent cell means could not say. Otherwise use the
registered operator, withholding missed without 16 recoveries in 20.
One new setting per column after omitting the most frequent. Use the
eight pf_rank cells, 20 diaries per cell under section 3. Retain actual
person lengths, setting frequencies and marginal answer frequencies.
"""
from pathlib import Path
from zipfile import ZipFile
from importlib.util import module_from_spec,spec_from_file_location
import sys
import numpy as np
import pandas as pd
from runners.stage14.common import read,filehash,atomic
from . import week11_ih_12 as prior,week11_ij as ij,week11_topup_worlds as worlds
from .week11_r44_common import check

FIELDS=prior.TEN.split()

def design(unit):
    if unit[-4:]!='0062' or '0062' not in ij.cells('AQ12-bind')['entrants']:
        raise ValueError('Outside the source roster')
    needs=['AQ12-bind']
    if '-rank-' in unit:
        if not ij.cells('AQ12-cal-0062')['opens']:raise ValueError('Insufficient setting support')
        needs.append('AQ12-cal-0062')
    files=prior.diary.edition(prior.diary.previous.diary('0062'))
    doc=prior.lat.directory('0062')/'DOCUMENTED_METADATA.json'
    files[doc]=read(prior.lat.CROSSWALK)['openesm']['0062']['dictionary_sha256']
    files[prior.lat.CROSSWALK]=prior.lat.CROSSWALK_HASH
    for p in [*worlds.provenance('rank'),worlds.verified_operator('model_compare')/'ops/op_model_compare.py']:
        files[p]=filehash(p)
    return ij.design_for(unit,'OpenESM 0062, momentary place and ten feelings',files,needs,
                         [prior,prior.lat,prior.diary,prior.diary.previous],cap=26000 if '-cal-' in unit else 1500,peak=2.4)

def gate(f):
    levels=f.location.dropna().value_counts().sort_index()
    total=int(f.location.notna().sum())
    frequent=int((levels*20>=total).sum())
    return dict(prompts=total,missing_location=int(f.location.isna().sum()),eligible_codes=frequent,
                opens=frequent>=4,counts={str(k):int(n) for k,n in levels.items()})

def fixture():
    g=pd.DataFrame({'location':[0]*17+[1,2,3]})
    assert gate(g)['opens'] and not gate(pd.concat([g,g.iloc[:1]]))['opens']
    assert gate(g)['eligible_codes']==4
    op=worlds.operator('rank')
    op.selftest()
    return dict(twentieth_inclusive=True,short_cell_closes=True,supplied_rank_selftest=True)

def recipe():
    root=worlds.verified_operator('rank')
    p=root/'pf_rank.py'
    with ZipFile(worlds.gear.TOPUP_BUNDLE) as z:
        for f in [p,root/'ops/op_rank.py',root/'ops/op_model_compare.py']:
            if f.read_bytes()!=z.read(worlds.t20.PREFIX+f.relative_to(root).as_posix()):raise ValueError('Rank bytes differ')
    spec=spec_from_file_location('aq12_pf',p)
    pf=module_from_spec(spec)
    old=sys.path[:]
    try:spec.loader.exec_module(pf)
    finally:sys.path[:]=old
    return pf

def simulate(pf,X,pid,observed,ci,rep):
    name,third,bend,floor88,one=pf.CELLS[ci]
    rng=np.random.default_rng([43,5,0,ci,rep])
    # Original latent weights in code order, cycling once if there are seven dummies.
    # Assign the original loading vectors by position, without fitting to the answers.
    n=len(pid)
    k=pid.max()+1
    f=X-X.mean(0)
    p,a=[f@np.resize(w,X.shape[1])+.6*rng.normal(size=k)[pid]+rng.normal(size=n) for w in (pf.A_P,pf.A_A)]
    other=f@np.resize(pf.A_D,X.shape[1])+rng.normal(size=n)
    y=np.empty_like(observed,dtype=float)
    for j,(_,u,v,w,bad) in enumerate(pf.FEEL[:observed.shape[1]]):
        score=u*p+(0 if one else v)*a+third*w*other
        if bad:score+=bend*np.minimum(p,0)**2
        score+=.7*rng.normal(size=k)[pid]+rng.normal(size=n)
        if floor88:
            cuts=np.quantile(score,[.88,.94,.97,.9868,.9952])
            y[:,j]=1+(score[:,None]>cuts).sum(1)
        else:y[np.argsort(score),j]=np.sort(observed[:,j])
    return y

def calibrate(op,X,pid,y,d):
    pf=recipe()
    out={}
    for rank in [1,2]:
        records={}
        for ci,(name,*_) in enumerate(pf.CELLS):
            records[name]=[]
            for rep in range(20):
                yy=simulate(pf,X,pid,y,ci,rep)
                r=op.run(yy,X,pid,rank=rank,n_folds=10,n_shuffle=20,seed=rep)
                word=op.verdict(r)['verdict']
                if word=='void':raise ValueError('Undefined calibration')
                records[name].append((r['share']['est'],r['share']['hi'],word=='met'))
                atomic(d/'METER.json',dict(rank=rank,cell=name,draw=rep+1))
        absent=['ONE'] if rank==1 else ['ONE','TWO','TWO_FLOOR','BEND_0.15','BEND_0.3']
        margin=max(np.percentile([a for a,b,c in records[t]],95) for t in absent[:3])
        summary={}
        for name,rows in records.items():
            z=np.array([a for a,b,c in rows])
            hits=sum(int(c and a>=margin) for a,b,c in rows)
            below=sum(int(b<margin) for a,b,c in rows)
            summary[name]=dict(mean=z.mean(),sd=z.std(ddof=1),minimum=z.min(),maximum=z.max(),
                               met=hits,below_margin=below,other=len(z)-hits-below)
        detectable=next((k for k in (['TWO'] if rank==1 else ['THIRD_0.1','THIRD_0.2','THIRD_0.4'])
                          if summary[k]['met']>=16),None)
        out[str(rank)]=dict(margin=margin,summary=summary,detection=detectable,
                             failed=[k for k in absent if summary[k]['met']>=2],
                             worst_null=max(summary[k]['met'] for k in absent))
    return out

def run(unit,d,mode):
    doc=read(prior.lat.directory('0062')/'DOCUMENTED_METADATA.json')
    prior.lat.verify_setting(doc,'location',FIELDS,8)
    f=prior.read_columns('0062',['location',*FIELDS])
    v=gate(f)
    if not v['opens']:
        ij.finish(d,unit,v,'closed by support')
        return
    f=f.dropna().copy()
    f=f[f.groupby('id').id.transform('size')>=6]
    matrix=pd.get_dummies(f.location,dtype=float)
    common=matrix.sum().idxmax()
    matrix=matrix.drop(columns=common)
    if matrix.shape[1]<3:raise ValueError('Setting lost during filtering')
    X=matrix.to_numpy()
    _,pid=np.unique(f.id,return_inverse=True)
    y=f[FIELDS].to_numpy(float)
    v.update(people=f.id.nunique(),rows=len(f),reference=float(common),columns=X.shape[1])
    op=worlds.operator('rank')
    if '-cal-' in unit:
        v['calibration']=calibrate(op,X,pid,y,d)
        ij.finish(d,unit,v,'calibration')
        return
    base=ij.cells('AQ12-cal-0062')
    if any(base[k]!=v[k] for k in v):raise ValueError('Setting population changed')
    readings={}
    for rank in [1,2]:
        cal=base['calibration'][str(rank)]
        r=op.run(y,X,pid,rank=rank,n_folds=10,n_shuffle=20,feeling_names=FIELDS,
                 feature_names=['setting '+str(i) for i in matrix])
        word=op.verdict(r,'beyond',m=cal['margin'])['verdict']
        if cal['failed'] or word in ('void','undecided') or (word=='missed' and not cal['detection']):
            word='could not say'
        readings[str(rank)]=word
        v['beyond_'+str(rank)]=dict(result=r,margin=cal['margin'],decision=word)
    ij.finish(d,unit,v,readings['2'],readings=readings)
