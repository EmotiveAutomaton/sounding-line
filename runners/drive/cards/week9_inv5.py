"""Run the diary forms for each retained SET10 pair and count all four decision combinations.

DESIGN CHECK (2026-12-04). Lessons read: LESSONS §§2, 3 and 5.
Gates, null/alternative/direction: under the null the literal future mirror
can predict as well as the past. A lower bound above zero is required to meet
the directional claim. An upper bound below zero misses in the opposite direction.
Under the alternative one stored form improves held-out prediction against
its own mirror. Failure direction: reversing a need's sign changes which days
count as shortfalls, and counting multiple answers as days admits short diaries.
The fixture rejects both errors. The roster comes from every nonvoid prior fit, before the new
outcome. Verdict bands per arm, exhaustive: each fitted pair contributes to
both, total only, adapting only or neither. An unsupported fit stays separate.
"""
from collections import Counter
from pathlib import Path

import pandas as pd

from runners.stage14.common import read
from . import week9_r40 as common, week9_r40_diaries as diary, week9_r40_status_clock as clock
from .week9_r40 import check

MEMBERS = ('0039','0064','0072','0056','0057','0063','0070')


def roster(unit):
    unit = unit.removesuffix('-registry2')
    member = unit.removeprefix('INV5-shelf-')
    if member not in MEMBERS or unit != 'INV5-shelf-'+member:
        raise ValueError('Outside the registered SET10 shelf')
    predecessor = ('SET10-valid-clock-' if member in ('0056','0057') else 'SET10-clock-reviewed-')+member
    path = common.gear.ROOT / predecessor / 'execute_SUMMARY.json'
    pairs = [tuple(k.split(' / ')) for k,r in read(path)['readings']['comparisons'].items()
             if r.get('diff') and not r.get('void')]
    if any(len(p)!=2 or p[1] not in diary.needs(member) for p in pairs):
        raise ValueError('A retained SET10 pair does not bind to the signed diary key')
    return member,predecessor,path,pairs


def design(unit):
    member,prior,p,pairs = roster(unit)
    fields = sorted({s for pair in pairs for s in pair})
    _,_,files,pins = diary.items.binding(member,fields)
    return common.design('All fitted SET10 pairs, daily means on registered openESM ratings',
                         [p,*files,Path(diary.__file__),Path(clock.__file__),Path(diary.clocks.__file__)],
                         pins,22000,2.8,['diary_forms'],[prior])


def panel(frame, feeling, need, sign):
    daily = frame.groupby(['id','ordinal'],as_index=False)[[feeling,need]].mean()
    daily = diary.eligible(daily,14,True)
    return daily.rename(columns={need:'input_score',feeling:'feeling'}).assign(
        shortfall=lambda d:d.input_score*sign)


def fixture():
    toy = pd.DataFrame({'id':['a']*15+['b']*2,'ordinal':list(range(14))+[13,1,1],
                        'y':range(17),'z':range(17)})
    p=panel(toy,'y','z',-1)
    assert p.id.unique().tolist()==['a'] and len(p)==14
    assert p.shortfall.iloc[-1]==-13.5
    return clock.fixture() | dict(daily_mean_before_fit=True,unique_day_floor=True,registered_direction=True)


def run(unit,directory,mode):
    member,prior,path,pairs = roster(unit)
    names=sorted({s for pair in pairs for s in pair})
    if member in ('0056','0057'):
        table=diary.items.binding(member,names)[0]
        raw=pd.read_csv(table,sep='\t',usecols=[*diary.clocks.CLOCKS,*names],dtype={'id':str})
        frame=clock.prepare(raw,names,diary.items.BOUNDS[member])
    else:
        frame=diary.frame_for(member,names)
    op=common.bundle.operator('diary_forms')
    outcomes={}; counts=Counter()
    signs=diary.needs(member)
    for feeling,need in pairs:
        key=f'{feeling} / {need}'
        p=panel(frame,feeling,need,signs[need])
        if p[['shortfall','feeling']].dropna().empty:
            outcomes[key]={'disposition':'no paired ratings at the day floor'}
            counts['unsupported']+=1
            continue
        fit=op.run(p.id.to_numpy(),p.ordinal.to_numpy(),p.shortfall,p.feeling,B=2000,seed=40)
        if fit['counts']['n_kept']==0:
            outcomes[key]={'disposition':'no valid held-out person'}
            counts['unsupported']+=1
            continue
        a=op.verdict(fit,'total_beats_mirror_literal')
        b=op.verdict(fit,'adapting_beats_mirror_literal')
        group={(True,True):'both',(True,False):'total only',(False,True):'adapting only',
               (False,False):'neither'}[(a['verdict']=='met',b['verdict']=='met')]
        counts[group]+=1
        outcomes[key]=dict(people=fit['counts']['n_kept'],group=group,total=a,adapting=b,
                           total_gain=fit['diff']['T_minus_Flit'],adapting_gain=fit['diff']['A_minus_Glit'])
    common.finish(directory,dict(member=member,people=frame.id.nunique(),pairs=len(pairs)),
                  fixture(),dict(dispositions=dict(counts),pairs=outcomes))
