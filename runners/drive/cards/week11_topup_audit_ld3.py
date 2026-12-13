"""Round 43 audit of the original LD3 solitary activity slopes on diary 0057.

Design check. Reassign whole feeling vectors only among rows from the same
person with identical feeling availability. All activity ratings, missingness
and panel-specific respondent rosters stay fixed. Replay each original estimate
before the 200 controls. Report pointwise references and the original
participant intervals. No matched source-sized planted world is registered.
"""
from pathlib import Path
import numpy as np

from runners.stage14.common import atomic, read, now, filehash
from . import week6_ld3_v1 as ld3, week6_ld_runtime_v1 as runtime
from . import week6_ld12_common_v1 as source, week11_topup_taud as audit, week11_topup_worlds as worlds

UNIT='TAUD-S15-W6-LD3-0057-20261120'
OLD=audit.ROOT.parent/'drive-week6-20261115/LD3-rows-0057-full-20261120'


def exchange_groups(ids, ratings):
    flags=np.isfinite(ratings)
    groups={}
    for i,(person,pattern) in enumerate(zip(ids,np.packbits(flags,axis=1))):
        groups.setdefault((person,pattern.tobytes()),[]).append(i)
    return [np.asarray(rows) for rows in groups.values() if len(rows)>1]


def moved_indices(n,groups,rng):
    idx=np.arange(n)
    for rows in groups:
        idx[rows]=rng.permutation(rows)
    return idx


def fixture():
    ids=np.repeat(np.arange(2),10)
    ratings=np.column_stack((np.arange(20,dtype=float),np.arange(20)+4.))
    ratings[4:7,0]=np.nan
    idx=moved_indices(len(ids),exchange_groups(ids,ratings),np.random.default_rng(43))
    if (not np.array_equal(ids[idx],ids) or not np.array_equal(np.isnan(ratings[idx]),np.isnan(ratings))
            or np.array_equal(idx,np.arange(len(ids))) or sorted(idx)!=list(range(len(ids)))):
        raise ValueError('Failed whole-person or missingness fixture')


def design(unit):
    if unit!=UNIT:raise ValueError(unit)
    fixture();terminal=read(OLD/'COMPLETE.json');plan=read(OLD/'PLAN.json')
    if not terminal['fresh_process_verified'] or terminal['status']!='COMPLETE':
        raise ValueError('Original LD3 fit unverified')
    ins=plan['inputs'];cfg=plan['config']['panel_config']
    pins={OLD/'COMPLETE.json':filehash(OLD/'COMPLETE.json'),OLD/'PLAN.json':terminal['outputs']['PLAN.json'],
          OLD/'output/execute/ENGINE_RESULT.json':terminal['outputs']['output/execute/ENGINE_RESULT.json'],
          Path(ins['source_admission_path']):ins['source_admission_sha256'],Path(ins['source_path']):cfg['source_pin']['sha256']}
    for path,digest in plan['pins'].items():
        if Path(path).name.startswith(('week6_ld','week6_lattice')) and path.endswith('.py'):
            pins[Path(path)]=digest
    return dict(source='OpenESM 0057 original solitary-activity panel and frozen LD3 estimates',
                peak=2.5,cap=7200,operations=['execute'],requires=['TAUD-class'],inputs=[*pins,Path(__file__)],expected=pins)


def run(unit,d):
    plan=read(OLD/'PLAN.json'); cfg,path=runtime.validate('LD3',plan['inputs'],plan['config'])
    projection=source.source_projection('0057',path,cfg['source_pin'],cfg['missing_tokens'],lambda:None,'LD3')
    feelings=ld3.feeling_names('0057')
    y=np.column_stack([projection.values[name] for name in feelings])
    groups=exchange_groups(projection.units,y)
    slices=[np.flatnonzero(projection.units==i) for i in range(projection.people)]
    def fit(idx):
        people=[]
        for rows in slices:
            ratings={name:projection.values[name][rows] for name in ld3.ACTIVITY}
            ratings.update({name:y[idx[rows],j] for j,name in enumerate(feelings)})
            people.append(dict(source_ordinals=projection.ordinals[rows],ratings=ratings))
        prepared=ld3.prepare_from_people('0057',people,projection.counts,lambda:None)
        return ld3.evaluate(prepared,None,lambda:None)
    prior=read(OLD/'output/execute/ENGINE_RESULT.json')['metrics']
    keys=sorted(prior)
    observed=fit(np.arange(len(y)))
    if set(observed)!=set(keys) or not np.allclose([observed[k] for k in keys],[prior[k]['estimate'] for k in keys],atol=1e-9,rtol=0):
        raise ValueError('A frozen LD3 contrast or table entry did not replay')
    bank=[]
    for i in range(200):
        moved=moved_indices(len(y),groups,np.random.default_rng([43,i+1]))
        result=fit(moved)
        bank.append([result[k] for k in keys])
        atomic(d/'AUDIT_PROGRESS.json',dict(at=now(),completed_deals=i+1,target=200))
    if not np.isfinite(bank).all():raise ValueError('Undefined permutation fit')
    bands=np.quantile(bank,[.025,.975],axis=0).T
    panels=[]
    for k,band in zip(keys,bands):
        row=prior[k]
        panels.append(dict(panel='0057',contrast=k,estimate=row['estimate'],interval=row['interval'],null95=band,
                           people=row['eligible_people'],occasions=row['eligible_prompts']))
    worlds.summary(d,unit,panels=panels,deals=200,reading='could not say',
                   limit='The shuffle retains each person’s response distribution. References are pointwise, and no matched source-sized simulation supplies an audit margin.')
