"""Calibrate the 0057 overnight readings at their recorded per-item clocks.

DESIGN CHECK (LESSONS sections 2–5). A simulated morning reset should seldom
meet the carry criterion. Ordinary decay should seldom meet the excess-carry
criterion. Detect an artificial overnight excess with the registered source
fixture. Keep missing values and each participant's overnight gaps intact.
For each reading a kept result requires the original met verdict, at least
190 identifiable shuffles, and a one-sided 95% upper false-call bound at
most .05 for the shuffles and each applicable null. A wholly missed original
is gone; anything else is undecided. Sadness is primary. The other feelings
are descriptions. Seven on the recorded clock sets the constructed reset.
"""
from collections import Counter
from pathlib import Path
import importlib.util

import numpy as np
import pandas as pd

from runners.stage14.common import atomic, filehash, now, read
from . import week9_r40_status_clock as clock
from . import week11_topup_acc1_worlds as stats
from . import week11_topup_worlds as reports

UNIT = 'TAUD-W9-INV4-0057-all-prompts'
PARENT = 'INV4-0057-all-prompts'
BASE = stats.shuffle.gear.ROOT.parent / 'drive-week9-20261129'
NULL = BASE / ('NUL10-'+PARENT)
INPUTS = BASE / PARENT
SIM = stats.BASE.parent.parent / 'drive-20261129/week9/bundle-r40/pf_overnight.py'
FIELDS = ('int_sad','int_enthusiastic','fun')
HISTORICAL_DIARY = stats.BASE/'block-91/reviewed-code/week9_r40_diaries.py'
DIARY_HASH = 'bdb5ef62c8be11e9063f9b7796066b5d55428aa75cbd259216227e5ef87d629a'


def registered_clock():
    if filehash(HISTORICAL_DIARY)!=DIARY_HASH:
        raise ValueError('The archived diary module differs from the original review')
    def load(name, path):
        spec=importlib.util.spec_from_file_location(__package__+'.'+name,path)
        instance=importlib.util.module_from_spec(spec)
        spec.loader.exec_module(instance)
        return instance
    adapter=load('_reviewed_0057_clock',Path(clock.__file__))
    adapter.diary=load('_reviewed_0057_diary',HISTORICAL_DIARY)
    return adapter


def generator():
    if filehash(SIM) != '19864390723fbf9b5bf86837fb03082e27a0daf7d1a52995d83304cfdaafe5df':
        raise ValueError('Historical overnight simulation changed')
    spec = importlib.util.spec_from_file_location('round40_overnight_world', SIM)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    if Path(module.op.__file__).resolve() != (SIM.parent/'ops/op_overnight.py').resolve():
        raise ValueError('A different overnight operator was imported')
    return module


def made_values(source, rng, times, tau, kind):
    # Rows are people. Short rows are padded on the right with their last
    # time, and the caller discards every value drawn in the padding.
    people, occasions = times.shape
    level = rng.normal(0,source.SD_LEVEL,people)
    latent = np.empty(times.shape)
    latent[:,0] = rng.standard_normal(people)
    for j in range(1,occasions):
        previous, current = times[:,j-1], times[:,j]
        elapsed = current - previous
        reset_at = 24*np.floor((current-source.WAKE)/24) + source.WAKE
        reset = (previous<reset_at) & (kind=='RESET')
        span = np.where(reset,current-reset_at,elapsed)
        a = np.exp(-span/tau)
        noise = rng.standard_normal(people)
        latent[:,j] = np.where(reset,0,a*latent[:,j-1]) + np.sqrt(1-a*a)*noise
    return level[:,None] + latent + rng.normal(0,source.SD_NOISE,times.shape)


def fixture():
    model = generator()
    people, days, prompts = 12, 6, 3
    for kind in ('DECAY','RESET'):
        for tau in model.TAUS:
            seed=915
            _,day,hour,expected=model.make(np.random.default_rng(seed),people,days,prompts,tau,kind)
            rng=np.random.default_rng(seed)
            rng.uniform(size=(people,days,prompts))
            actual=made_values(model,rng,(day*24+hour).reshape(people,-1),tau,kind)
            np.testing.assert_allclose(actual.ravel(),expected,rtol=0,atol=1e-14)
    model.op.selftest()
    return dict(four_original_clock_comparisons=True,clock_binding=registered_clock().fixture())


def design(unit):
    if unit!=UNIT:
        raise ValueError(unit)
    original=INPUTS/'LOCAL_REVIEW.json'
    if filehash(original)!='67fcee2b2a7aeafe4773a9e9d2e66e0ce07492bad4fc1c47f1be22dee3bd32a1':
        raise ValueError('Original INV4 review changed')
    old=read(original)['pins']
    table=next(Path(k) for k in old if k.endswith('0057_ryvkina_ts.tsv'))
    operator=SIM.parent/'ops/op_overnight.py'
    paths=[table,SIM,operator,Path(clock.__file__),Path(clock.diary.clocks.__file__),Path(clock.diary.items.__file__)]
    pins={p:old[str(p)] for p in paths}
    pins[HISTORICAL_DIARY]=old[str(Path(clock.diary.__file__))]
    pins.update({original:filehash(original), INPUTS/'COMPLETE.json':'6e5b155731354bf3f400068d1f8082d9f6ab72e0b0d9f6e6b3e1f2d9d10e414f',
                 INPUTS/'execute_SUMMARY.json':'26e61b86033b6cd709fb35cc248dc32fa26c519955857f972f897c17e2afc257',
                 NULL/'COMPLETE.json':'8cfc46bf28be6e32836bcece859b8b62f9d6f826871305dbacda932d13c7e5eb',
                 NULL/'execute_SUMMARY.json':'9370b5c64055ad2db11bec30724ca9c22c2f0655a7d8e1fe47f4e75bc37f05c3'})
    return dict(source='openESM diary 0057 and Round 40 overnight simulations',cap=2400,peak=1.5,
        requires=['TAUD-class'],operations=['execute'],expected=pins,inputs=[*pins,Path(__file__),
        Path(stats.__file__),Path(reports.__file__),Path(__file__).with_name('week11_topup_audit_fit.py')],fixture_result=fixture())


def counts(votes):
    valid = sum(votes.get(k,0) for k in ('met','undecided','missed'))
    positive = votes.get('met',0)
    return dict(valid=valid,met=positive,total=sum(votes.values()),
                upper95=stats.upper95(positive,valid) if valid else None)


def run(unit,d):
    if unit!=UNIT:
        raise ValueError(unit)
    model=generator()
    pins=read(INPUTS/'LOCAL_REVIEW.json')['pins']
    table=next(Path(k) for k in pins if k.endswith('0057_ryvkina_ts.tsv'))
    adapter=registered_clock()
    raw=pd.read_csv(table,sep='\t',usecols=[*adapter.diary.clocks.CLOCKS,*FIELDS],dtype={'id':str})
    frame=adapter.prepare(raw,FIELDS,adapter.diary.items.BOUNDS['0057'])
    parent=read(INPUTS/'execute_SUMMARY.json')
    shuffles=read(NULL/'execute_SUMMARY.json')['readings']['comparisons']
    review=filehash(d/'LOCAL_REVIEW.json')
    panels={}
    for item_index,item in enumerate(FIELDS):
        work=frame.dropna(subset=[item,'ordinal','hour']).sort_values(['id','ordinal','hour'],kind='stable')
        if len(work)!=parent['counts']['usable_by_item'][item]:
            raise ValueError('Per-item cohort changed')
        person,day,hour=[work[k].to_numpy() for k in ('id','ordinal','hour')]
        replay=model.op.run(person,day,hour,work[item].to_numpy(),B=2000,seed=40)
        decisions=parent['readings'][item]['decisions']
        for name in ('carries','above_decay'):
            value=model.op.verdict(replay,name,-.023 if name=='carries' else None)
            assert value['verdict']==decisions[name]['verdict']
            np.testing.assert_allclose([value[k] for k in ('est','lo','hi')],[decisions[name][k] for k in ('est','lo','hi')],atol=1e-10,rtol=0)
        sizes=work.groupby('id',sort=False).size().to_numpy()
        ids=np.repeat(np.arange(len(sizes)),sizes)
        slots=np.arange(len(work))-np.repeat(np.cumsum(sizes)-sizes,sizes)
        times=np.empty((len(sizes),sizes.max()))
        times[ids,slots]=day*24+hour
        for i,size in enumerate(sizes):
            times[i,size:]=times[i,size-1]
        panels[item]={}
        for mode,(kind,name) in enumerate((('RESET','carries'),('DECAY','above_decay'))):
            deal=shuffles[item+' / '+name]
            shuffled=counts(deal['by_verdict'])
            if shuffled['total']!=200 or deal['parent']!=decisions[name]['verdict']:
                raise ValueError('Missing or mismatched historical shuffle')
            worlds={}
            for index,tau in enumerate(model.TAUS):
                key=f'{item}-{kind}-{int(tau)}'
                p=d/(key+'.json')
                log=read(p) if p.exists() else dict(review=review,key=key,decisions=[])
                if log['review']!=review or log['key']!=key or len(log['decisions'])>100:
                    raise ValueError('Checkpoint provenance differs')
                for draw in range(len(log['decisions']),100):
                    rng=np.random.default_rng([43,52,item_index,mode,index,draw])
                    simulated=made_values(model,rng,times,tau,kind)[ids,slots]
                    fit=model.op.run(person,day,hour,simulated,B=2000,seed=40)
                    vote=model.op.verdict(fit,name,-.023 if name=='carries' else None)
                    log['decisions'].append(vote['verdict'])
                    atomic(p,log)
                    atomic(d/'WORLD_PROGRESS.json',dict(at=now(),cell=key,completed=draw+1,requested=100))
                worlds[str(int(tau))]=counts(Counter(log['decisions']))
            all_pass=(shuffled['valid']>=190 and shuffled['upper95']<=.05 and
                      all(v['valid']==100 and v['upper95']<=.05 for v in worlds.values()))
            original=decisions[name]
            reading='gone' if original['verdict']=='missed' else ('kept' if all_pass and original['verdict']=='met' else 'could not say')
            panels[item][name]=dict(original=original,shuffle=shuffled,worlds=worlds,reading=reading,
                                    people=len(sizes),occasions=len(person))
    primary={v['reading'] for v in panels['int_sad'].values()}
    reading=primary.pop() if len(primary)==1 else 'could not say'
    files={p.name:filehash(p) for p in d.glob('*.json') if p.stem.startswith(FIELDS)}
    reports.summary(d,unit,panels=panels,reading=reading,local_files=files)
