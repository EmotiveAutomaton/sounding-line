"""Diary sub-tables only. A required external-hassle exposure is absent.
DESIGN CHECK (2026-12-23)
Lessons read: LESSONS sections 2 to 5 and CONTROLS sections 1 and 6.
Gates, null/alternative/direction: under both the null and the alternative,
require valid clocks, keys, sources and independent groups. Leakage biases gain in the positive
direction, while broken links can cause a false negative. Refuse both before interpretation.
Verdict bands per arm, exhaustive: refuse an invalid execution, hold an
unqualified or unsafe contrast, otherwise release only the declared scope.

"""
import numpy as np
import pandas as pd
import pyreadstat
from runners.stage14.common import read,freeze
from . import week17_nonfung_map as m,week17_coef as coef
from .week15 import digest,require
from pathlib import Path


def inputs(u):
    return m.inputs(u)+[Path(coef.__file__)]


def raw():
    frames={}
    for k,path in m.key.inventory().items():
        if k=='couple':
            x,_=pyreadstat.read_sav(str(path),usecols=m.COLUMNS[k])
            x['couple']=x.couple.astype(str)
        else:
            x=pd.read_table(path,usecols=m.COLUMNS[k],dtype={'id':str})
        x['id']=x.id.astype(str)
        if k=='prompt':
            x['created_esm']=pd.to_datetime(x.created_esm,utc=True)
        if k=='day':
            x['date']=pd.to_datetime(x.date,utc=True)
        frames[k]=x
    return frames


def components(k,x):
    x=x.copy()
    x['group']=x.couple if k=='couple' else x.id
    x['t']=x.created_esm if k=='prompt' else x.trial if k=='couple' else x.day
    if k=='day':
        x['at']=x.date
    links=m.key.pairs(k,x)
    left,right=zip(*links)
    a=x.loc[list(left)].reset_index(drop=True)
    b=x.loc[list(right)].reset_index(drop=True)
    hours=(b.created_esm-a.created_esm).dt.total_seconds()/3600 if k=='prompt' else (
          (b.date-a.date).dt.total_seconds()/3600 if k=='day' else b.t-a.t)
    def make(tag,mask,exposure,target,mood,stress,*base):
        data=pd.DataFrame(dict(who=a.id,cluster=a.group,origin=left,after=right,
                     x=exposure,y=target,p=mood,elapsed=hours))
        if stress is not None:
            data['q']=stress
        for j,v in enumerate(base):
            data['b'+str(j)]=v
        keep=data.loc[mask].dropna()
        return tag,keep.sort_values(['cluster','who','origin']).reset_index(drop=True)
    if k=='prompt':
        hit=(a.status_criticised+a.status_upstaged)/2
        excluded=(a.status_ignored+a.int_lonely+a.int_excluded)/3
        prev=a.int_angry-a.int_sad
        social=a.interaction.eq(1)
        yield make('contest',social & b.interaction.eq(2) & b.type_activity.isin([1,2]),
            hit-excluded,b.occup_angry-b.occup_sad,a.int_pleasure,7-a.int_relaxed,prev,hit+excluded)
        yield make('task',a.interaction.eq(2)&a.type_activity.isin([1,2])&b.interaction.eq(1),
            7-a.occup_success,(b.int_angry+b.beh_criticism+b.beh_unfriendly-b.int_sad-b.beh_reserved-b.beh_help)/3,
            a.occup_pleasure,7-a.occup_relaxed,a.occup_angry-a.occup_sad)
        yield make('respect',social & b.interaction.eq(1) & hit.gt(1),
            b.comfort-b.status_respected,b.int_angry,a.int_pleasure,7-a.int_relaxed,
            a.int_angry,hit,b.comfort+b.status_respected)
    elif k=='couple':
        for outcome in ('MOclose','speak'):
            yield make(outcome,a.hassle_a.eq(1),a.angr-a.down,b[outcome],a.MoNA,a.nerv,a.MOclose)
    else:
        if k=='day':
            mood=a.affective_valence
            event=a.had_stress.map({'Yes':1.,'No':0.})
            severity=a[m.STRESS].mean(axis=1).where(event.eq(1))
            axes=[('event',event),('severity',severity)]
            def score(f,need,kind):
                return f['needs_'+('competence' if need=='com' else 'relatedness')+'_'+
                         ('satisfied' if kind=='sat' else 'frustrated')]
        else:
            def score(f,need,kind):
                return f[[f'{need}_{kind}_{i}_dd' for i in range(1,4)]].mean(axis=1,skipna=False)
            mood=sum(a['pa'+str(i)]-a['na'+str(i)] for i in range(1,6))/5
            axes=[('mood',None)]
        for label,q in axes:
            for focal,other in [('rel','com'),('com','rel')]:
                off=score(b,other,'sat')
                on=score(b,focal,'sat')
                params=[score(a,focal,'dis'),score(a,other,'dis')]
                yield make(focal+'-'+label,a.id.notna(),off-on,score(b,focal,'dis'),mood,q,*params,off+on)
                if k=='day' and focal=='rel':
                    g=b.gaming_progress
                    yield make('game-'+label,a.id.notna(),g-on,score(b,focal,'dis'),mood,q,*params,g+on)


def fit(data,groups,fold,axis):
    varying=data.groupby('who').x.transform('nunique')>=2
    z=data.loc[varying]
    group=z.cluster.map(groups).to_numpy(int)
    cluster=np.unique(group)
    if len(cluster)<11:
        return None
    blocks=fold[group]
    if any((blocks==j).sum()==0 for j in range(5)):
        return None
    residuals=np.zeros((len(z),2))
    terms=['x','y','p']+(['q'] if axis else [])+['elapsed']+[c for c in z if c.startswith('b')]
    raw=z[terms].to_numpy(float)
    def spline(v):
        return np.c_[v,v*v,v**3,np.maximum(v,0)**3]
    for j in range(5):
        use=blocks!=j
        a=(raw-raw[use].mean(0))/np.maximum(raw[use].std(0),1e-10)
        s=spline(a[:,2])
        design=np.c_[a[:,:2],a[:,3+axis:],s]
        if axis:
            other=spline(a[:,3])
            design=np.c_[design,other,(s[:,:,None]*other[:,None,:]).reshape(len(a),-1)]
        centered=coef.absorb(design,z.who.to_numpy())
        reg=np.linalg.lstsq(centered[use,2:],centered[use,:2],rcond=1e-9)[0]
        residuals[~use]=centered[~use,:2]-centered[~use,2:]@reg
    first,second=residuals.T
    n=len(groups)
    top=np.bincount(group,first*second,minlength=n)
    bot=np.bincount(group,first**2,minlength=n)
    if (bot>1.e-9).sum()<11:
        return None
    sig=digest(z[['origin','after']].astype(int).values.tolist())
    return top,bot,[int(z.who.nunique()),int(len(cluster)),int(len(z)),sig]


def trial(frames):
    rows=[]
    for k in m.COLUMNS:
        parts=list(components(k,frames[k]))
        order=sorted({key for tag,z in parts for key in z.cluster})
        n=len(order)
        groups=dict(zip(order,range(n)))
        split=np.arange(n)%5
        rng=np.random.default_rng(m.SEED[k])
        draws=rng.integers(n,size=(2000,n)) if n>=11 else []
        for tag,data in parts:
            for axis in range(1+int('q' in data)):
                d=fit(data,groups,split,axis)
                cell=dict(key=[k,tag,axis],status='unsupported')
                if d is not None:
                    top,bot,support=d
                    denom=bot[draws].sum(1)
                    if np.min(denom)>1e-9:
                        boot=top[draws].sum(1)/denom
                        lo,hi=np.quantile(boot,[.025,.975])
                        if np.isfinite(boot).all() and hi-lo>1e-9:
                            cell.update(status='descriptive',support=support,fold=digest(order),
                                estimate=float(top.sum()/bot.sum()),lower=float(lo),upper=float(hi),draws=boot.tolist())
                rows.append(cell)
    return rows


def fixture(u):
    a=trial(m.fake())
    require(len(a)==24 and a[1]['lower']>0,'Known cross-domain direction')
    return dict(rows=len(a),supported=sum(x['status']=='descriptive' for x in a),
                keys=digest([x.get('support') for x in a]))


def assemble(u,d,token,replay=False):
    require(u=='W17-NONFUNG-1' and m.gate.barrier()['NONFUNG-1']['passed'],'Gate')
    path=d/'cell-subtables.json'
    if not replay:
        rows=trial(raw())
        freeze(path,dict(unit=u,token=token,rows=rows,seal=digest(rows)))
    v=read(path)
    require((v['unit'],v['token'],v['seal'])==(u,token,digest(v['rows'])),'Receipt')
    rows=v['rows']
    stamp=digest([[r['key'],r['status'],r.get('support'),r.get('fold')] for r in rows])
    record=dict(lead='NONFUNG-1',solver='primary',status='unsupported',people=0,groups=0,
        membership=stamp,fold_hash=digest(m.SEED),requirements=False,kind='closed')
    return dict(unit=u,primary=record,sample=len(rows),rows=rows,
        limit='Separate descriptions only. The diary cannot isolate a partner-external event. No protected index.')
