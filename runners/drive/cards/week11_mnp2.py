"""The open Round 42 meaning comparison on one seeded American Time Use Survey episode per respondent.
DESIGN CHECK (2026-12-10). Lessons read: LESSONS sections 2, 3 and 5. Gates, null/alternative/direction: Under the null a nonlinear response scale can produce an apparent product on raw points. Under the alternative the rank association increases with mastery on any monotone response scale. Failure direction: fitting a respondent's own activity score leaks their outcome, and choosing episodes by rating biases the contrast. Verdict bands per arm, exhaustive: a supported source-specific calibration permits the registered operator verdicts; otherwise report descriptive estimates or the cost hold.
"""
from hashlib import sha256
from pathlib import Path
import numpy as np
import pandas as pd
from runners.stage14.common import read,atomic,filehash
from . import week11_open_sources as src,week11_bundle as bundle

SECOND = 'SEN3-MNP2-second-episode'


def second_episodes(frame, primary):
    """Draw once from each person's remaining eligible records, in the pinned archive order."""
    if not primary.index.equals(frame.index) or not primary.groupby(frame.person).sum().eq(1).all():
        raise ValueError('Expected one primary episode per respondent')
    rest = frame.loc[~primary, ['person', 'year', 'TUCASEID']]
    keys = rest.groupby(['person', 'year', 'TUCASEID'], sort=False).size()
    if keys.index.get_level_values('person').has_duplicates:
        raise ValueError('Multiple source keys for one respondent')
    selected = {}
    for (person, year, case), size in keys.items():
        digest = sha256(f'SEN3|42|{year}|{case}'.encode()).digest()
        selected[person] = int.from_bytes(digest[:8], 'big') % size
    mask = pd.Series(False, index=frame.index)
    mask.loc[rest.index] = rest.groupby('person', sort=False).cumcount().eq(rest.person.map(selected))
    if (mask & primary).any() or not mask.loc[~primary].groupby(rest.person).sum().eq(1).all():
        raise ValueError('Second-episode roster failed verification')
    return mask


def second_fixture():
    frame = pd.DataFrame({'person':[1,1,1,2,2,3], 'year':[2012]*6, 'TUCASEID':[7,7,7,8,8,9]})
    primary = pd.Series([True,False,False,False,True,True])
    selected = second_episodes(frame, primary)
    assert selected.groupby(frame.person).sum().to_dict() == {1:1, 2:1, 3:0}
    assert selected.iloc[3] and not (selected & primary).any()
    assert selected.equals(second_episodes(frame.assign(WUMEANING=[6,5,4,3,2,1]), primary))
    assert selected.equals(second_episodes(frame, primary))
    return dict(distinct_seeded_episode=True, singleton_excluded=True, rating_blind=True,
                primary_operator_checks=fixture())


def design(unit):
    if unit == 'MNP2-rochester':
        from . import week11_rochester
        return week11_rochester.design()
    if unit not in ('MNP2-tus', SECOND):
        raise ValueError(unit)
    d=src.tus.design('TUS1-product')
    d['inputs'] += [Path(src.__file__),Path(src.tus.__file__),Path(bundle.__file__),bundle.BASE/'ops/op_thirds.py']
    d.update(cap=28000,peak=4.,requires=['CAL4-MNP2-tus'])
    if unit == SECOND:
        d['requires'].append('MNP2-tus')
        d['source'] += '. One distinct second episode per eligible respondent, chosen with a separate seeded hash.'
    return d
def fixture():
    from . import week11_rochester
    prior=src.tus.fixture();op=bundle.operator('thirds')
    x=op._simulate(np.random.default_rng(52),450,'product');a=op.run(*x,B=45,n_shuffle=0,seed=17,min_cell=11)
    assert a and a['tau_contrast']['est']>0
    return dict(crossfit=prior,planted_rank_contrast=True,rochester=week11_rochester.fixture())
def run(unit,d,mode):
    if unit == 'MNP2-rochester' and mode == 'execute':
        from . import week11_rochester
        return week11_rochester.run(d)
    if unit not in ('MNP2-tus', SECOND) or mode!='execute':raise ValueError((unit,mode))
    cal=read(bundle.gear.ROOT/'CAL4-MNP2-tus/execute_SUMMARY.json')
    f,ix=src.tus_episodes();p=f.person.to_numpy()
    meaning = f.WUMEANING.to_numpy()
    primary = meaning[ix]
    if len(primary)!=cal['people'] or np.bincount(primary.astype(int),minlength=7).tolist()!=cal['answer_counts']:
        raise ValueError('Calibration has a different primary episode sample')
    scope = {}
    if unit == SECOND:
        parent = read(bundle.gear.ROOT/'MNP2-tus/execute_SUMMARY.json')
        if parent['people'] != len(primary):
            raise ValueError('Primary respondent count differs from the registered study')
        ix = second_episodes(f, ix)
        scope = dict(primary_people=len(primary), without_second=int(len(primary)-ix.sum()),
                     episode_selection='Separate seeded respondent hash among remaining episodes in original archive order.')
    trained=src.tus.bundle.operator('product').crossfit_scores(f.y.to_numpy(),f.activity,f.group,p,seed=src.tus.SEED)
    y=meaning[ix];a=trained['a'][ix];b=trained['b'][ix]
    op=bundle.operator('thirds')
    fit=op.run(y,a,b,B=2000,n_shuffle=200,min_cell=11,y_max=6,seed=42,names=('episode meaning','activity score','company score')) if len(y) else None
    if fit is None:
        atomic(d/'execute_SUMMARY.json',dict(unit=unit,people=len(y),decision='No supported cells.',fit=None,**scope));return
    reads={};raw={}
    for k in ('raw_lift_larger_high','raw_lift_against'):raw[k]=op.verdict(fit,k,m=0.)
    if 'margin_product' in cal:
        for k,m in [('product_like',cal['margin_product']),('sum_like',cal['margin_sum']),('against',cal['margin_product'])]:reads[k]=op.verdict(fit,k,m=m)
    atomic(d/'execute_SUMMARY.json',dict(unit=unit,people=len(y),fit=fit,operator_readings=reads,raw_descriptions=raw,decision='The calibrated false-positive and planted-recovery rates must be applied separately to each contrast before an empirical verdict. No new source is claimed.',**scope))
def check(u,d):
    if u == 'MNP2-rochester':
        from . import week11_rochester
        return week11_rochester.check(d)
    p=d/'execute_SUMMARY.json';data=read(p);assert data['unit']==u
    if u == SECOND:
        assert data['primary_people'] == data['people'] + data['without_second']
        if data['fit'] is not None:
            counts=data['fit']['counts']
            assert counts['n']+counts['n_dropped']==data['people']
    return {p.name:filehash(p)}
