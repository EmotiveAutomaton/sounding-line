"""Partner rank and proportionate moderation of criticism in two settings.

DESIGN CHECK (2026-12-15)
Lessons read: LESSONS L73 and L132 on exhaustive bands and failure direction.
Gates, null/alternative/direction: under the null a uniform change in
reactivity may move the raw difference downward even with identical shares.
Ratios remove that dependence on the baseline. Under the alternative the
anger share falls relative to the pooled sadness and shame share.
Failure direction: a near-zero base inflates a ratio in either direction.
Verdict bands per arm, exhaustive: a weak denominator is void, a negative
interval past the margin meets, an interval admitting zero but excluding
the planted threshold misses, every other outcome is undecided.
"""
from pathlib import Path
import os
import subprocess
import sys
import time
import numpy as np
import pandas as pd
from runners.stage14.common import filehash
from . import week11_r44_diary as sources
from .week11_r44_common import check,summary,result,op,bundle_file,BUNDLE,design_for

FEELINGS=['angry','ashamed','sad']
LIMIT='Roles stand in for rank. People choose whom to meet and the setting can change the criticism.'


def design(unit):
    if unit=='U21-replay':
        from . import week11_r44_conditional as replay
        pins=sources.pins('U21-bind')
        pins.update(replay.pins())
        pins[Path(sources.__file__)]=filehash(Path(sources.__file__))
        return design_for('OpenESM 0057 work role stack, independent conditional logit at five thresholds',
                          ['U21-bind','U21-work'],pins,cap=7200,peak=2.5)
    location=unit.split('-')[-1]
    if location not in sources.RANK or unit not in {'U21-'+s+location for s in ['cal-','','rank-','0056-','table-']}:
        raise ValueError('Separate operator needed')
    deps=['U21-bind']
    if unit=='U21-'+location:
        deps.append('U21-cal-'+location)
    pins=sources.pins('U21-bind')
    for p in [Path(sources.__file__),bundle_file('ops/op_pairs.py'),bundle_file('pf_items.py')]:
        pins[p]=filehash(p)
    return design_for('OpenESM interaction roles and three reaction ratings',deps,pins,cap=24000,peak=2.5)


def stack(f,separate=False):
    # Each original report contributes one row per feeling. Each response
    # stratum keeps its own thresholds, even when slopes are shared.
    c=f.status_criticised.to_numpy()-1.
    above=f.role.eq('above').to_numpy(float)
    below=f.role.eq('below').to_numpy(float)
    base=np.column_stack([c,above,below,c*above,c*below])
    groups=FEELINGS if separate else ['angry','soft']
    names=[s+'_'+g for g in groups for s in ['crit','above','below','critabove','critbelow']]
    x=np.vstack([np.hstack([base if j==min(i,len(groups)-1) else np.zeros_like(base)
                            for j in range(len(groups))]) for i in range(3)])
    y=np.concatenate([f['int_'+k].to_numpy() for k in FEELINGS])
    ids=pd.factorize(f.id)[0]
    return y,x,np.concatenate([ids*3+j for j in range(3)]),np.tile(ids,3),names


def fixture():
    f=pd.DataFrame(dict(id=[0,0,1],role=['above','level','below'],status_criticised=[4,1,6],
                         int_angry=[6,1,2],int_ashamed=[1,3,2],int_sad=[2,4,1]))
    y,x,s,p,names=stack(f)
    assert x.shape==(9,10) and x[0,3]==3 and x[-1,-1]==5 and not x[:3,5:].any()
    assert len(set(s))==6 and np.array_equal(p[:3],p[6:])
    assert stack(f,True)[1].shape==(9,15)
    return dict(ten_column_stack=True,separate_fifteen=True,person_by_feeling=True)


def source(k,location,extra):
    s=sources.diary
    columns=list(dict.fromkeys([*s.PARTNERS,'status_criticised',*['int_'+v for v in FEELINGS],*extra]))
    f=s.previous.get(k,['id','interaction',*columns])
    f=f[f.interaction.eq(1)].copy()
    f['role']=f[s.PARTNERS].bfill(axis=1).iloc[:,0].map(sources.RANK[location])
    return f.dropna(subset=['role','status_criticised',*['int_'+v for v in FEELINGS]])


def calibration(u,d,f,operator):
    counts=f.groupby('id').size()
    settings=dict(P=len(counts),NMAX=counts.max(),QUART=','.join(map(str,counts.quantile([0,.25,.5,.75]))),
                  ROLES=','.join(str(f.role.eq(q).mean()) for q in ('above','level','below')))
    for name in FEELINGS:
        base=operator.run(f['int_'+name],f.status_criticised-1,f.id,x_names=['crit'],linear=False)
        settings['KAPPA_'+name.upper()]=base['coef']['crit']['est']
    env={k:v for k,v in os.environ.items() if not k.startswith('PF_')}
    table=d/'pf_items.txt'
    if table.exists():
        raise FileExistsError(table)
    env.update({'PF_'+k:str(v) for k,v in settings.items()},PF_OUT=str(table.resolve()),PF_REP='20')
    start=time.monotonic()
    with (d/'calibration.log').open('xb') as stream:
        subprocess.run([sys.executable,'-B',str(bundle_file('pf_items.py'))],cwd=BUNDLE,env=env,stdout=stream,stderr=subprocess.STDOUT,check=True)
    lines=table.read_text().splitlines()
    margin,=[float(s.split('\t')[2]) for s in lines if s.startswith('# B\tm_ratio\t')]
    size,=[s.split('\t')[-1] for s in lines if s.startswith('# B\tsmallest planted')]
    summary(d,u,decision='calibration',table=table.name,table_sha256=filehash(table),people=len(counts),
            reports=len(f),settings=settings,minutes=(time.monotonic()-start)/60,
            margin=margin,smallest=None if size=='none' else float(size),limit=LIMIT)


def run(unit,directory,mode):
    if unit=='U21-replay':
        from . import week11_r44_conditional as replay
        f=source('0057','work',[])
        prior=result('U21-work')
        if len(f)!=prior['reports'] or f.id.nunique()!=prior['people']:
            raise ValueError('Different work roster')
        summary(directory,unit,reports=len(f),**replay.compare(*stack(f),prior['fit']))
        return
    location=unit.split('-')[-1]
    operator=op('pairs')
    k='0056' if '-0056-' in unit else '0057'
    extra=[]
    if '-rank-' in unit:
        extra=['status_respected','comfort','int_success','int_proud']
    elif '-table-' in unit:
        extra=[*sources.diary.FEATURES,*sources.diary.FEELINGS,'int_pleasure']
    f=source(k,location,extra)
    if '-cal-' in unit:
        return calibration(unit,directory,f,operator)
    counts=dict(people=f.id.nunique(),reports=len(f))
    if '-rank-' in unit:
        z=f.dropna(subset=extra)
        a=z.role.eq('above').to_numpy(float)
        b=z.role.eq('below').to_numpy(float)
        r=z.status_respected.to_numpy()-1
        c=z.comfort.to_numpy()-1
        x=np.column_stack((r,c,a,b,r*a,r*b,c*a,c*b))
        ids=pd.factorize(z.id)[0]
        y=np.r_[z.int_success,z.int_proud]
        fit=operator.run(y,np.vstack((x,x)),np.r_[ids*2,ids*2+1],cluster=np.tile(ids,2),
                         x_names=['resp','comf','above','below','respabove','respbelow','comfabove','comfbelow'],
                         ratio_contrasts={'rank':[[1,'respabove','resp'],[-1,'comfabove','comf']]},linear=False)
        summary(directory,unit,decision='descriptive',fit=fit,people=len(set(ids)),reports=len(z),limit=LIMIT)
        return
    if '-table-' in unit:
        f['pleasure6']=np.floor(f.int_pleasure/20)+1
        cells={}
        for feature in sources.diary.FEATURES:
            x=f[feature]-1
            a=f.role.eq('above').astype(int)
            b=f.role.eq('below').astype(int)
            X=np.column_stack([x,a,b,x*a,x*b])
            for feeling in [*sources.diary.FEELINGS,'pleasure6']:
                cells[feature+'-'+feeling]=operator.run(f[feeling],X,f.id,linear=False,
                    x_names=['level','above','below','x_above','x_below'],
                    ratio_contrasts={c:[[1,'x_'+c,'level']] for c in ['above','below']})
        summary(directory,unit,decision='descriptive',cells=cells,**counts,limit=LIMIT)
        return
    y,x,s,ids,names=stack(f)
    fit=operator.run(y,x,s,cluster=ids,x_names=names,linear=False,
        ratio_contrasts={'share_ratio':[[1,'critabove_angry','crit_angry'],[-1,'critabove_soft','crit_soft']]},
        contrasts={'share':{'critabove_angry':1,'critabove_soft':-1}})
    y,x,s,ids,names=stack(f,True)
    separate=operator.run(y,x,s,cluster=ids,x_names=names,linear=False)
    word='descriptive'
    if k=='0057':
        ref=result('U21-cal-'+location)
        word=operator.verdict(fit,'share_ratio','below',m=ref['margin'],s_min=ref['smallest'],which='ratio_contrast')
        counts.update(margin=ref['margin'],smallest=ref['smallest'])
    summary(directory,unit,decision=word,fit=fit,separate=separate,**counts,limit=LIMIT)
