"""Round 43 audit of the frozen primary LD1 occurrence contrast on diary 0056.

The failure and company columns stay fixed. Shuffle paired shame and sadness
ratings within each person's complete-case roster. The frozen estimate must
replay before the first deal. The original bootstrap interval remains separate
from the pointwise shuffle reference. No new interaction or demographic split.
"""
from pathlib import Path
import numpy as np
from runners.stage14.common import atomic, filehash, now, read
from . import week6_ld1_v1 as ld1, week6_ld12_common_v1 as core
from . import week6_ld_runtime_v1 as runtime, week11_topup_worlds as worlds
from . import week11_topup_taud as audit

UNIT='TAUD-S15-W6-LD1-0056-20261120'
OLD=audit.ROOT.parent/'drive-week6-20261115/LD1-rows-0056-full-20261120'
KEY='company.O.ashamed_minus_sad'


def deal(groups,n,rng):
    idx=np.arange(n)
    for group in groups:
        idx[group]=rng.permutation(group)
    return idx


def estimate(model,idx,counts):
    m=ld1.ContextModel(model.units,model.failure,model.comparison,
                       {k:model.responses[k][idx] for k in ('ashamed','sad')})
    v={}
    ld1._model_outputs(m,0,counts,core.arithmetic(False),lambda:None,v)
    return v[0,'O','ashamed','delta']-v[0,'O','sad','delta']


def fixture():
    rng=np.random.default_rng(170)
    units=np.repeat(np.arange(12),36)
    groups=[np.flatnonzero(units==k) for k in range(12)]
    idx=deal(groups,len(units),rng)
    if not np.array_equal(units[idx],units) or sorted(idx)!=list(range(len(idx))) or np.array_equal(idx,np.arange(len(idx))):
        raise ValueError('Constructed person-block permutation failed')
    f=rng.uniform(0,6,len(idx))
    ctx=rng.integers(2,size=len(idx)).astype(float)
    y=rng.integers(1,4,len(idx)).astype(float)
    model=ld1.ContextModel(units,f,ctx,{'ashamed':y,'sad':y.copy()})
    if abs(estimate(model,idx,np.ones(12)))>1e-10:
        raise ValueError('Identical constructed outcomes must give zero contrast')


def design(unit):
    if unit!=UNIT:raise ValueError(unit)
    fixture()
    t=read(OLD/'COMPLETE.json');p=read(OLD/'PLAN.json')
    if t['status']!='COMPLETE' or not t['fresh_process_verified']:raise ValueError('Prior LD1 proof')
    cfg=p['config']['panel_config'];ins=p['inputs']
    pins={OLD/'COMPLETE.json':filehash(OLD/'COMPLETE.json'),OLD/'PLAN.json':t['outputs']['PLAN.json'],
          OLD/'output/execute/ENGINE_RESULT.json':t['outputs']['output/execute/ENGINE_RESULT.json'],
          Path(ins['source_admission_path']):ins['source_admission_sha256'],Path(ins['source_path']):cfg['source_pin']['sha256']}
    pins.update({Path(k):v for k,v in p['pins'].items() if k.endswith('.py') and Path(k).name.startswith(('week6_ld','week6_lattice'))})
    return dict(source='OpenESM 0056 frozen LD1 primary paired occurrence contrast',peak=2.5,cap=7200,
                operations=['execute'],requires=['TAUD-class'],inputs=[*pins,Path(__file__),Path(audit.__file__).with_name('week11_topup_audit_fit.py')],expected=pins)


def run(unit,d):
    p=read(OLD/'PLAN.json')
    cfg,path=runtime.validate('LD1',p['inputs'],p['config'])
    data=ld1.prepare('0056',path,cfg['source_pin'],cfg['missing_tokens'],lambda:None)
    target=data.panels['outputs'][KEY]
    i=target[0][0]
    if target!=((i,'O','ashamed','delta'),(i,'O','sad','delta')):raise ValueError('Changed LD1 contrast')
    model=data.panels['models'][i];n=len(model.units)
    groups=[np.flatnonzero(model.units==k) for k in np.unique(model.units)]
    prior=read(OLD/'output/execute/ENGINE_RESULT.json')['metrics'][KEY]
    counts=np.ones(data.people);obs=estimate(model,np.arange(n),counts)
    if (n,len(groups))!=(prior['eligible_prompts'],prior['eligible_people']) or not np.isclose(obs,prior['estimate'],atol=1e-9,rtol=0):
        raise ValueError('Frozen LD1 roster or primary estimate failed replay')
    bank=[]
    for j in range(200):
        bank.append(estimate(model,deal(groups,n,np.random.default_rng([43,j+1])),counts))
        atomic(d/'AUDIT_PROGRESS.json',dict(at=now(),completed_deals=j+1,target=200))
    if not np.isfinite(bank).all():raise ValueError('Undefined LD1 control')
    worlds.summary(d,unit,panels=[dict(panel='0056',contrast=KEY,estimate=obs,interval=prior['interval'],
                   people=len(groups),occasions=n,null95=np.quantile(bank,[.025,.975]))],deals=200,reading='could not say',
                   limit='The feelings and success rating share a prompt. The reference preserves paired feelings within people. No matched source-sized null simulation was identified for this operator.')
