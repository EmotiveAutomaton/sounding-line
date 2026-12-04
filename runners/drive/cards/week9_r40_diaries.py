"""Registered Round 40 diary operators and the verified answered-prompt clock.

DESIGN CHECK (2026-12-03). Lessons read: LESSONS §§3–5.
Under the null a persistent noisy need also predicts the past, two pleasant
items fall alike, or the overnight carry resembles the reset. Under the
alternative a studied form beats its future mirror, an item falls further,
or the overnight coefficient clears its diary's reset reference. Each interval
may meet, miss or straddle its bar. An absent interval gives could not say.
Constructed checks cover invalid clocks, prompt order and the signed shortfall.
"""
from pathlib import Path
import numpy as np
import pandas as pd

from . import week9_r40 as common
from .week9_diaries import items, clocks

ITEMS = {'0056': ('int_sad','fun','int_enthusiastic','occup_enthusiastic'),
         '0057': ('int_sad','fun','int_enthusiastic','occup_enthusiastic'),
         '0072': ('parent_sad','parenting_fun','did_interesting'),
         '0063': ('down','cheerful','inspired'), '0070': ('sad','cheerful','enthusiastic')}
OPERATORS = {'INV2':'diary_forms','INV3':'two_items','INV4':'overnight'}
ELIGIBLE = {'INV2':('0039','0064','0072','0056','0057'),
            'INV3':tuple(ITEMS),'INV4':('0056','0057')}
CAPS = {'INV2':8500,'INV3':5500,'INV4':10500}
SHEET_DAYS = {'0039':451,'0064':145,'0072':72}


def valid_clock(frame, raw):
    order, _ = clocks.chronology(raw, include_validity=True)
    index = order.index[order.valid_clock & order.index.isin(frame.index)]
    result = frame.loc[index].copy()
    answered = raw.loc[index,'ended_esm'].map(clocks.seconds)
    if answered.isna().any():
        raise ValueError('An admitted clock has no answer timestamp')
    result['hour'] = (answered % 86400) / 3600.
    result['prompt_order'] = result.groupby('id',sort=False).cumcount()
    return result


def frame_for(member, fields=()):
    frame, _ = items.load(member, list(fields))
    if member in ('0056','0057'):
        table = items.binding(member, list(fields))[0]
        raw = pd.read_csv(table,sep='\t',usecols=list(clocks.CLOCKS),dtype={'id':str})
        frame = valid_clock(frame, raw)
    return frame.dropna(subset=['ordinal'])


def roster(card, unit):
    bits = unit.split('-')
    member = bits[1] if len(bits) >= 2 else ''
    if card not in ELIGIBLE or member not in ELIGIBLE[card]:
        raise ValueError('Unregistered diary')
    if card == 'INV2':
        if len(bits) != 3 or bits[2] not in ('days21','days14'):
            raise ValueError('Unregistered diary day threshold')
    elif len(bits) != 2:
        raise ValueError('Unregistered diary unit')
    return member


def needs(member):
    return {k:sign for components in items.NEEDS[member].values() for k,sign in components.items()}


def fields(card, member):
    if card == 'INV2':
        return [*needs(member),*items.SAD[member]]
    return list(ITEMS[member] if card=='INV3' else ITEMS[member][:3])


def design(card, unit):
    member = roster(card,unit)
    _,_,paths,pins = items.binding(member,fields(card,member))
    return common.design('openESM '+member+' named ratings and registered chronology',
                         [*paths,Path(__file__),Path(clocks.__file__)],pins,CAPS[card],2.3,
                         [OPERATORS[card]])


def shortfall(frame, signs):
    return frame[list(signs)].mul(pd.Series(signs)).mean(axis=1,skipna=False)


def eligible(frame, threshold, days):
    groups = frame.groupby('id').ordinal
    count = groups.transform('nunique' if days else 'size')
    return frame.loc[count>=threshold].copy()


def fixture():
    # The native validator compares original opened and answered times for each person.
    records = pd.DataFrame({'id':['a','a','b'], 'day':[1,1,1],
              'created_esm':['2020-01-01T10:00:00Z','2020-01-01T08:00:00Z','2020-01-01T09:00:00Z'],
              'ended_esm':['2020-01-01T10:30:00Z','2020-01-01T08:12:00Z','2020-01-01T08:00:00Z']})
    x = valid_clock(records[['id']], records)
    assert x.index.tolist()==[1,0] and np.allclose(x.hour,[8.2,10.5])
    assert x.prompt_order.tolist()==[0,1]
    f = pd.DataFrame({'id':['a','a','b'],'ordinal':[1,2,1],'up':[4.,5.,4.],'down':[2.,1.,np.nan]})
    assert eligible(f,2,True).id.tolist()==['a','a']
    assert shortfall(f,{'up':1,'down':-1}).fillna(-99).tolist()==[1.,2.,-99.]
    return dict(validated_answer_time=True, clock_rejects_invalid_person=True,
                chronological_order=True, signed_complete_items=True, distinct_day_floor=True)


def readings(card, unit, member, frame, *, heldout_share=1/3, minimum_occasions=5, minimum_nights=0, feelings=None):
    op = common.bundle.operator(OPERATORS[card])
    if card=='INV2':
        kept=eligible(frame,int(unit.rsplit('days',1)[1]),True)
        kept['z']=shortfall(kept,needs(member))
        kept['y']=kept[items.SAD[member][0]]
        if member in ('0056','0057'):
            work=kept.rename(columns={'prompt_order':'order'})
        else:
            work=kept.groupby(['id','ordinal'],as_index=False)[['z','y']].mean().rename(columns={'ordinal':'order'})
        if work[['z','y']].dropna().empty:
            return {'disposition':'could not say','reason':'no eligible paired ratings'}
        r=op.run(work.id.to_numpy(),work.order.to_numpy(),work.z,work.y,heldout_share=heldout_share,B=2000,seed=40)
        v={k:op.verdict(r,k) for k in ('total_beats_mirror_literal','adapting_beats_mirror_literal',
                                      'total_beats_mirror','total_beats_adapting')}
        return dict(support=int(kept.id.nunique()),sheet_people_at_21=SHEET_DAYS.get(member),
                    table={k:r[k] for k in ('counts','chosen','gain','diff','run_position') if k in r},decisions=v)
    if card=='INV3':
        sad,play,*seeking=ITEMS[member]
        result={}
        for key in seeking:
            work=eligible(frame.dropna(subset=[sad,play,key]),minimum_occasions,False)
            if work.empty:
                result[key]=dict(disposition='could not say',reason=f'no roster with {minimum_occasions} complete occasions')
                continue
            r=op.run(work.id,work[sad],work[play],work[key],items.BOUNDS[member],
                     items.BOUNDS[member],B=2000,seed=40)
            result[key]=dict(table=r,decisions={'falls':op.verdict(r,'a_falls_more'),
                                                  'alike':op.verdict(r,'alike',.03)})
        return result
    result={}
    for feeling in (ITEMS[member][:3] if feelings is None else feelings):
        work=frame.dropna(subset=[feeling])
        if minimum_nights and not work.empty:
            ids=np.unique(work.id)
            _,_,_,_,night=op._pairs(work.id.to_numpy(),work.ordinal.to_numpy(),work.hour.to_numpy(),work[feeling].to_numpy())
            nights=np.bincount(night[0],minlength=len(ids))
            work=work.loc[work.id.isin(ids[nights>=minimum_nights])]
        reset=.011 if member=='0056' else -.023
        if work.empty:
            result[feeling]=dict(disposition='could not say',reason='no timed occasions meeting the registered night count')
            continue
        r=op.run(work.id,work.ordinal,work.hour,work[feeling],B=2000,seed=40)
        result[feeling]=dict(table=r,decisions={'carries':op.verdict(r,'carries',reset),
                            'above_decay':op.verdict(r,'above_decay'),'below_step':op.verdict(r,'below_step')})
    return result


def run(card, unit, directory, mode):
    member=roster(card,unit)
    frame=frame_for(member,fields(card,member))
    counts=dict(member=member,people=frame.id.nunique(),occasions=len(frame),
                person_days=len(frame[['id','ordinal']].drop_duplicates()))
    common.finish(directory,counts,fixture(),readings(card,unit,member,frame))

