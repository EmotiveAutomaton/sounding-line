"""Replay the registered fear and repeat-play links with their person-level controls.

Design check: donors move as complete profiles within equal-size rosters.
The carryover control permutes later ratings only across the same person's
eligible pairs. No shuffle crosses the source boundary or changes a rating.
"""
from collections import defaultdict
from pathlib import Path
import numpy as np
import pandas as pd

from runners.stage14.common import read
from . import week5_in_back_half as fear, week5_tr1 as repeat
from . import week11_topup_audit_appraisals as donor, week11_topup_taud as audit
from . import week11_topup_worlds as worlds

OLD=audit.ROOT.parent/'drive-week5-20261107'
FEAR=OLD/'IN5-back-half-20261111'
REPEAT=OLD/'TR1-independent-replay-continuation-2-20261113'
WEEK5=audit.STAGE/'WEEK5'


def paired_groups(ids):
    return donor.roster_matrices(ids,np.zeros(len(ids),dtype=int))


def shuffle_indices(groups, size, rng, within):
    order=np.arange(size)
    for g in groups:
        if within:
            order[g]=np.take_along_axis(g,rng.random(g.shape).argsort(axis=1),axis=1)
        else:
            order[g]=g[rng.permutation(len(g))]
    return order


def fixture():
    ids=np.repeat(np.arange(10),3)
    g=paired_groups(ids)
    for within in (True,False):
        perm=shuffle_indices(g,len(ids),np.random.default_rng(43),within)
        assert np.array_equal(np.sort(perm),np.arange(len(ids)))
        assert not np.array_equal(perm,np.arange(len(ids)))
        if within:
            assert np.array_equal(ids[perm],ids)
        else:
            assert np.all(np.diff(perm.reshape(-1,3),axis=1)==1)


def design(unit):
    fixture()
    is_fear=unit=='TAUD-SL-IN5'
    parent=FEAR if is_fear else REPEAT
    filed=WEEK5/('IN5_BACK_HALF_20261111.json' if is_fear else 'TR1_COMPLETE_20261113.json')
    record=read(filed)
    outputs=read(parent/'COMPLETE.json')['outputs']
    pins={parent/'COMPLETE.json':record['complete_sha256'],parent/'PLAN.json':record['plan_sha256'],
          parent/'output/RESULT.json':outputs['output/RESULT.json']}
    if is_fear:
        source=Path(read(parent/'PLAN.json')['inputs']['generation'])
        pins[source]=fear.SOURCE_PINS['generation']
    else:
        for key in ('output/PROJECTION.json','output/NOISE.json','output/CALIBRATION_GATE.json'):
            pins[parent/key]=outputs[key]
        for name in read(parent/'output/PROJECTION.json')['blocks']:
            pins[parent/'output'/name]=outputs['output/'+name]
    modules=[__file__,fear.__file__,fear.old.__file__,repeat.__file__,repeat.math.__file__,donor.__file__,worlds.__file__]
    return dict(source='Crowd-enVENT numeric fear ratings' if is_fear else 'Rutledge verified repeat-play projection',
                operations=['execute'],requires=['TAUD-class'],cap=2000,peak=1.3,
                inputs=[filed,*map(Path,modules),*pins],expected=pins)


def fear_scores():
    columns={'emotion','intensity','confidence','unpleasantness','prolific_id','text_id',*fear.STYLE,*fear.PROFILES['U']}
    path=read(FEAR/'PLAN.json')['inputs']['generation']
    frame=pd.read_parquet(path,columns=sorted(columns))
    frame=frame.loc[frame.emotion.eq('fear')].sort_values('text_id',kind='stable')
    x,y,ids,_=fear.fit_design(frame,fear.PROFILES['U'])
    original=read(FEAR/'output/RESULT.json')['primary']
    weights=np.linalg.pinv(x)[1]
    effect=float(weights@y)
    assert np.isclose(effect,original['estimate'],rtol=0,atol=1e-9)
    groups=paired_groups(ids)
    rng=np.random.default_rng(43)
    null=[float(weights@y[shuffle_indices(groups,len(y),rng,False)]) for _ in range(200)]
    _,inv,counts=np.unique(ids,return_inverse=True,return_counts=True)
    keep=counts[inv]>1
    panel=np.column_stack((x[:,1:],y))
    sums=np.zeros((len(counts),panel.shape[1]));np.add.at(sums,inv,panel)
    panel=(panel-sums[inv]/counts[inv,None])[keep]
    w=None
    if np.linalg.matrix_rank(panel[:,:-1])==panel.shape[1]-1:
        w=float(np.linalg.lstsq(panel[:,:-1],panel[:,-1],rcond=None)[0][0])
    return dict(people=len(counts),observations=len(y),estimate=effect,interval=original['interval'],
                null95=np.quantile(null,[.025,.975]),deals=200,within=w,within_people=int((counts>1).sum()),
                reading='gone' if effect<=np.quantile(null,.975) else 'could not say',
                limit='Intensity and unresolved threat came from the same fear report. The within-writer slope uses repeat reporters only. No matched whole-writer null world was supplied.')


def repeat_scores(unit):
    d=REPEAT/'output'
    projection=read(d/'PROJECTION.json')
    pieces=[repeat.fit_block(d/name,projection['binding']) for name in projection['blocks']]
    data={k:np.concatenate([p[k] for p in pieces]) for k in pieces[0]}
    table=repeat.math.play_table(data['x'],data['y'],read(d/'NOISE.json')['phi'])
    left,right,_=repeat.supported_pairs(data,table)
    person=data['person']
    weights=np.ones(int(person.max())+1)
    carry=unit.endswith('-carry')
    result=read(d/'RESULT.json')
    prior=result['secondary']['carryover'] if carry else result['primary']
    groups=paired_groups(person[right])
    def statistic(order):
        if carry:
            # right[order] stays in the same player; left stays at its original place.
            return repeat.math.carryover(data['total_luck'],data['y'][:,0],person,left,right[order],weights)['slope']
        return repeat.math.stability(table,left,right[order],np.ones(len(left)),result['calibration']['selected_method'])['stability']
    observed=statistic(np.arange(len(right)))
    if not np.isclose(observed,prior['estimate'],rtol=0,atol=1e-9):
        raise ValueError('Original repeat-play effect differs')
    rng=np.random.default_rng(43)
    null=[statistic(shuffle_indices(groups,len(right),rng,carry)) for _ in range(200)]
    if any(v is None or not np.isfinite(v) for v in null):
        raise ValueError('Undefined shuffled estimate')
    return dict(people=len(np.unique(person[right])),observations=len(right),estimate=observed,interval=prior['interval'],
                deals=200,null95=np.quantile(null,[.025,.975]),reading='gone' if observed<=np.quantile(null,.975) else 'could not say',
                limit=('There is no registered source-sized null world for the carryover slope. Missing attempts preserve gaps in observed play order.' if carry else 'The original calibration used 2,000 constructed trajectories. It does not calibrate this donor comparison at the full roster size. The two sides are estimates from separate plays.'))


def run(unit,d):
    result=fear_scores() if unit=='TAUD-SL-IN5' else repeat_scores(unit)
    worlds.summary(d,unit,**result)
