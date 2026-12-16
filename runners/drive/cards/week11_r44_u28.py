"""Adjacent reports of comfort and distress, with the paired reverse-time description.

DESIGN CHECK (2026-12-15)
Lessons read: LESSONS L73 and L132 on direction and continuous intervals.
Gates, null/alternative/direction: under the null a reversible spell of
distress can give similar slopes. Under the alternative the forward slope
might be lower. Failure direction: a drift across the day or comfort late
in a spell can lower it even without repair. Neither direction is evidence
of an effect here. Verdict bands per arm, exhaustive: every estimable fit
is descriptive, and an unestimable fit is marked unavailable with a reason.
"""
from pathlib import Path

import numpy as np
import pandas as pd
from runners.stage14.common import filehash
from . import week11_r44_clock as clock
from .week11_r44_common import bundle_file, check, design_for, interval, op, result, summary

FEELINGS=('int_sad','int_anxious')
LIMIT=('Earlier answers measure distress with error. Daily drift and the timing of comfort can '
       'produce a gap without repair. No simulated study calibrated these descriptions.')


def design(unit):
    needs={'U28-before':[], 'U28-after':[], 'U28-mirror':['U28-after']}[unit]
    pins=clock.pins('U12-clock')
    for path in (Path(clock.__file__),bundle_file('ops/op_pairs.py')):
        pins[path]=filehash(path)
    return design_for('OpenESM 0057 same-day adjacent interaction reports',
                      ['U10-clock',*needs],pins,cap=18000,peak=2.5)


def adjacent(frame):
    inter=frame.loc[frame.interaction.eq(1)].reset_index(drop=True)
    valid=clock.pairs(inter)
    # Make pairs before testing completeness. A missing answer must not
    # create a pair between the reports on its two sides.
    cols=['comfort',*FEELINGS]
    earlier=inter[cols].shift().add_prefix('a_')
    later=inter[cols].add_prefix('b_')
    return pd.concat([inter[['id']],earlier,later],axis=1).loc[valid].reset_index(drop=True)


def paired(frame,feeling):
    cols=['a_comfort','a_'+feeling,'b_comfort','b_'+feeling]
    complete=frame.dropna(subset=cols)
    return complete[cols].to_numpy(float),pd.factorize(complete.id)[0]


def direction(operator,x,person,reverse=False):
    source,target=(2,1) if reverse else (0,3)
    return operator.run(x[:,target],x[:,source:source+2],person,
                        x_names=['comfort','feeling'],linear=True)


def draw(groups,chosen):
    # Resampled copies of one person need distinct strata. Use this same
    # index and these same strata for both directions.
    return (np.concatenate([groups[j] for j in chosen]),
            np.repeat(np.arange(len(chosen)),[len(groups[j]) for j in chosen]))


def compare(operator,x,person,forward,n_draws=200):
    mirror=direction(operator,x,person,True)
    out=dict(forward=forward,mirror=mirror,draws_requested=n_draws)
    if forward['void'] or mirror['void']:
        out['unavailable']=forward['reason'] or mirror['reason']
        return out
    def slopes(fit):
        return np.array([fit[k]['comfort']['est'] for k in ('coef','linear')])
    diff=slopes(forward)-slopes(mirror)
    groups=[np.flatnonzero(person==j) for j in np.unique(person)]
    rng=np.random.default_rng(0)
    gaps=[]
    for _ in range(n_draws):
        index,ids=draw(groups,rng.integers(0,len(groups),len(groups)))
        fwd=direction(operator,x[index],ids)
        rev=direction(operator,x[index],ids,True)
        if not fwd['void'] and not rev['void']:
            gaps.append(slopes(fwd)-slopes(rev))
    out['paired_draws']=len(gaps)
    if len(gaps)!=n_draws or not np.isfinite(gaps).all():
        out['unavailable']='Incomplete paired bootstrap. No interval released.'
    else:
        out['forward_minus_mirror']={key:interval(diff[i],np.array(gaps)[:,i])
                                     for i,key in enumerate(('ordered','linear'))}
    return out


def fixture():
    f=pd.DataFrame(dict(id=[1,1,1,1,2,2],day=[1,1,1,2,1,1],interaction=[1]*6,
                        comfort=[1,np.nan,2,3,2,3],int_sad=[2,3,4,2,1,3],int_anxious=[3]*6))
    a=adjacent(f)
    assert len(a)==3 and len(paired(a,'int_sad')[0])==1
    i,p=draw([np.array([0,1]),np.array([2,3,4])],[1,1])
    assert i.tolist()==[2,3,4,2,3,4] and p.tolist()==[0,0,0,1,1,1]
    rng=np.random.default_rng(44)
    x=rng.normal(size=(400,4))
    x[:,3]-=x[:,0]
    ids=np.repeat(np.arange(80),5)
    operator=op('pairs')
    forward=direction(operator,x,ids)
    gap=compare(operator,x,ids,forward,n_draws=5)
    assert gap['paired_draws']==5 and gap['forward_minus_mirror']['linear']['est']<-.5
    swapped=direction(operator,x[:,[2,3,0,1]],ids)
    assert swapped['coef']['comfort']==gap['mirror']['coef']['comfort']
    return dict(adjacency=True,duplicate_clusters=True,paired_reverse=True)


def run(unit,directory,mode):
    if result('U10-clock')['decision']!='answered':
        raise ValueError('Answered ordering has not passed')
    source,_=clock.answered('0057',['comfort',*FEELINGS])
    frame=adjacent(source)
    operator=op('pairs')
    cells={}
    if unit=='U28-before':
        cols=['a_int_sad','a_int_anxious','a_comfort']
        d=frame.dropna(subset=cols+['b_comfort'])
        cells['selection']=dict(people=d.id.nunique(),adjacent_pairs=len(d),
            fit=operator.run(d.b_comfort,d[cols].to_numpy(),d.id,x_names=[*FEELINGS,'comfort'],linear=True))
    else:
        for feeling in FEELINGS:
            x,ids=paired(frame,feeling)
            forward=direction(operator,x,ids)
            row=dict(people=len(np.unique(ids)),adjacent_pairs=len(ids))
            if unit=='U28-mirror':
                prior=result('U28-after')['cells'][feeling]
                if prior['adjacent_pairs']!=len(ids) or prior['forward']['coef']!=forward['coef']:
                    raise ValueError('Forward slope or support changed')
                row.update(compare(operator,x,ids,forward))
            else:
                row['forward']=forward
            cells[feeling]=row
    summary(directory,unit,decision='descriptive',adjacent_pairs=len(frame),cells=cells,limit=LIMIT)
