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
REPAIR=UNIT+'-repair1'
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


def panel_record(key, row):
    people, rows = row['people'], row['rows']
    if type(people) is not int or type(rows) is not int or not 0 < people <= rows:
        raise ValueError('Invalid LD3 panel support: '+key)
    if 'eligible_people' in row or 'eligible_prompts' in row:
        if (row.get('eligible_people'), row.get('eligible_prompts')) != (people, rows):
            raise ValueError('Conflicting LD3 panel support: '+key)
    interval=row['interval']
    if len(interval)!=2 or interval[0]>interval[1] or not np.isfinite([*interval,row['estimate']]).all():
        raise ValueError('Invalid LD3 estimate or interval: '+key)
    return dict(panel='0057', contrast=key, estimate=row['estimate'], interval=interval,
                people=people, occasions=rows)


def failed_attempt(pins):
    old=audit.ROOT/UNIT
    cost=read(old/'COST.json')
    if (read(old/'FAILED.json')['unit']!=UNIT or read(old/'AUDIT_PROGRESS.json')['completed_deals']!=200
            or cost['reservation_sha256']!=filehash(old/'RESERVATION.json')
            or read(old/'EXECUTE_JOB_USAGE.json')['cpu_seconds']!=cost['charged_cpu_seconds']
            or not 0<cost['charged_cpu_seconds']<7200):
        raise ValueError('Unverified LD3 predecessor')
    for name in ('FAILED.json','COST.json','RESERVATION.json','AUDIT_PROGRESS.json','EXECUTE_JOB_USAGE.json','LOCAL_REVIEW.json'):
        pins[old/name]=filehash(old/name)
    return cost['charged_cpu_seconds']


def fixture():
    toy=dict(people=3,rows=9,estimate=0.,interval=[-.1,.1])
    ordinary=panel_record('table',toy)
    primary=panel_record('primary',dict(toy,eligible_people=3,eligible_prompts=9))
    assert (ordinary['people'],ordinary['occasions'])==(primary['people'],primary['occasions'])==(3,9)
    for bad in (dict(toy,eligible_people=3),dict(toy,eligible_people=4,eligible_prompts=9)):
        try: panel_record('mismatch',bad)
        except ValueError: pass
        else: raise ValueError('Failed conflicting-count fixture')
    ids=np.repeat(np.arange(2),10)
    ratings=np.column_stack((np.arange(20,dtype=float),np.arange(20)+4.))
    ratings[4:7,0]=np.nan
    idx=moved_indices(len(ids),exchange_groups(ids,ratings),np.random.default_rng(43))
    if (not np.array_equal(ids[idx],ids) or not np.array_equal(np.isnan(ratings[idx]),np.isnan(ratings))
            or np.array_equal(idx,np.arange(len(ids))) or sorted(idx)!=list(range(len(ids)))):
        raise ValueError('Failed whole-person or missingness fixture')


def design(unit):
    if unit!=REPAIR:raise ValueError(unit)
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
    prior=read(OLD/'output/execute/ENGINE_RESULT.json')['metrics']
    for key,row in prior.items():panel_record(key,row)
    cap=int(7200-failed_attempt(pins))
    return dict(source='OpenESM 0057 original solitary-activity panel and frozen LD3 estimates',
                peak=2.5,cap=cap,operations=['execute'],requires=['TAUD-class'],inputs=[*pins,Path(__file__)],expected=pins)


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
    panels=[panel_record(k,prior[k]) for k in keys]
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
    for panel,band in zip(panels,bands,strict=True):panel['null95']=band
    worlds.summary(d,unit,panels=panels,deals=200,reading='could not say',
                   limit='The shuffle retains each person’s response distribution. References are pointwise, and no matched source-sized simulation supplies an audit margin.')
