"""Source-size reassignment for the first twenty Round 44 nulls.

DESIGN CHECK (2026-12-15)
Lessons read: LESSONS sections 2, 3 and 5, L73 and L132.
Gates, null/alternative/direction: under the null a refit can still show
persistence due to repeated play counts. Under the alternative the original
interval can exceed the matched margin. Failure direction: breaking profiles
on a person link can bias retention above the correct rate. Shuffle whole
later profiles for the link and only within player for the carryover.
Verdict bands per arm, exhaustive: above or below the symmetric margin kept,
inside gone, overlap inconclusive. Refuse unsupported or nonfinite draws.
"""
from pathlib import Path
import numpy as np
import pandas as pd
from runners.stage14.common import read,filehash
from . import week11_topup_audit_fear_repeat as panel
from .week11_r44_common import design_for,result,summary

PREVIOUS={'IN5':'MD1','TR1':'IN5','TR1-carry':'TR1'}


def design(u):
    key=u.removeprefix('UNUL-SL-')
    prior='TAUD-SL-'+key
    ref=panel.design(prior)
    fixture()
    pins={p:filehash(p) for p in [*ref['inputs'],Path(__file__)]}
    pins.update(ref['expected'])
    return design_for(ref['source'],[prior,'UNUL-SL-'+PREVIOUS[key]],pins,cap=ref['cap'],peak=ref['peak'])


def series(ids,statistic,within):
    rng=np.random.default_rng(0)
    groups=panel.paired_groups(ids)
    observed=statistic(np.arange(len(ids)))
    draws=np.array([statistic(panel.shuffle_indices(groups,len(ids),rng,within)) for _ in range(200)])
    if not np.isfinite(observed) or not np.isfinite(draws).all():
        raise ValueError('Nonfinite source statistic')
    return observed,draws


def fixture():
    ids=np.repeat(np.arange(60),4)
    offsets=np.tile(np.arange(4),60)
    for within in (True,False):
        x=offsets if within else ids
        def stat(order):
            assert np.array_equal(ids[order],ids) if within else np.array_equal(offsets[order],offsets)
            return np.corrcoef(x,x[order])[0,1]
        est,draws=series(ids,stat,within)
        assert np.isclose(est,1) and np.quantile(abs(draws),.95)<.4


def fear():
    m=panel.fear
    cols={'emotion','intensity','confidence','unpleasantness','prolific_id','text_id',*m.STYLE,*m.PROFILES['U']}
    source=read(panel.FEAR/'PLAN.json')['inputs']['generation']
    f=pd.read_parquet(source,columns=sorted(cols))
    f=f.loc[f.emotion.eq('fear')].sort_values('text_id',kind='stable')
    x,y,ids,_=m.fit_design(f,m.PROFILES['U'])
    if np.linalg.matrix_rank(x)!=x.shape[1]:
        raise ValueError('Original fear controls lost rank')
    coeff=np.linalg.pinv(x)[1]
    return ids,lambda order: float(coeff@y[order])


def repeat(carry):
    r=panel.repeat
    d=panel.REPEAT/'output'
    p=read(d/'PROJECTION.json')
    pieces=[r.fit_block(d/name,p['binding']) for name in p['blocks']]
    data={k:np.concatenate([part[k] for part in pieces]) for k in pieces[0]}
    table=r.math.play_table(data['x'],data['y'],read(d/'NOISE.json')['phi'])
    left,right,_=r.supported_pairs(data,table)
    person=data['person']
    weights=np.ones(int(person.max())+1)
    method=read(d/'RESULT.json')['calibration']['selected_method']
    def statistic(order):
        if carry:
            return r.math.carryover(data['total_luck'],data['y'][:,0],person,left,right[order],weights)['slope']
        return r.math.stability(table,left,right[order],np.ones(len(left)),method)['stability']
    return person[right],statistic


def run(u,directory,verdict):
    key=u.removeprefix('UNUL-SL-')
    prior=result('TAUD-SL-'+key)
    within=key=='TR1-carry'
    ids,stat=fear() if key=='IN5' else repeat(within)
    if len(ids)!=prior['observations'] or len(np.unique(ids))!=prior['people']:
        raise ValueError('Original support changed')
    est,values=series(ids,stat,within)
    if not np.isclose(est,prior['estimate'],rtol=0,atol=1e-9):
        raise ValueError('Original estimate changed')
    margin=float(np.quantile(abs(values),.95))
    limit={'IN5':'Threat and intensity are ratings in the same report. Their association cannot establish cause.',
           'TR1':'The two sensitivities are estimates from different plays. Their stability depends on the assumed noise correction.',
           'TR1-carry':'Only repeated pairs can move within a player. Plays that were never recorded cannot be recovered.'}
    summary(directory,u,decision=verdict(*prior['interval'],margin),
            cells=dict(people=prior['people'],observations=len(ids),estimate=prior['estimate'],
                       interval=prior['interval'],copies=len(values),margin=margin,median=np.median(values)),
            limit=limit[key])
