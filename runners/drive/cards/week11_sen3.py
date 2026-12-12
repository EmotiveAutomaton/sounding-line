"""Registered one-setting ANG1 sensitivity checks for the first interaction diary.

DESIGN CHECK (LESSONS 2, 3, 5). First and last four calendar days can include
dropout or a break between bursts. The windows use each respondent's recorded
diary endpoints before selection on interactions or anger. Preserve gaps.
"""
from pathlib import Path

import numpy as np
import pandas as pd

from runners.stage14.common import atomic, filehash, read
from . import week11_bindings as binding
from . import week11_bundle as bundle
from . import week11_mnp2 as time_use


VARIANTS = {
    'SEN3-ANG1-min-cell2':'Require two observations per person, activity and half.',
    'SEN3-ANG1-other-kind':'Use the first reported partner category. Pool categories under 2% into other.',
    'SEN3-ANG1-first-last-days':'Use the first four and last four calendar days of each recorded diary span. Require two disjoint windows.'}
PARTNERS = [f'interaction_partner{i}' for i in range(1,6)]


def design(unit):
    if unit == time_use.SECOND:
        spec = time_use.design(unit)
        spec['inputs'].append(Path(time_use.__file__))
        return spec
    if unit.startswith('SEN3-TRC1-'):
        from . import week11_sen3_trait_cells as traits
        spec=traits.design(unit)
        spec['inputs'].append(Path(traits.__file__))
        return spec
    if unit.startswith('SEN3-RGE1-'):
        from . import week11_sen3_anger_change as anger_change
        spec=anger_change.design(unit)
        spec['inputs'].append(Path(anger_change.__file__))
        return spec
    if unit not in VARIANTS:
        raise ValueError(unit)
    files = binding.files('ANG1-bind')
    return dict(inputs=[*files,Path(binding.__file__),Path(bundle.__file__),bundle.BASE/'ops/op_split.py'],
                expected=files, operations=['execute'], cap=5000, peak=1.5,
                requires=['ANG1-bind','ANG1-0057','CAL4-ANG1-0057'],source='OpenESM 0057. '+VARIANTS[unit])


def inputs(frame, meta, unit):
    if meta['chosen']!='type_interaction' or unit not in VARIANTS:
        raise ValueError('Unbound parent or variant')
    items = frame.loc[frame.interaction.eq(1), ['id','day','int_angry']].copy()
    if not frame.day.dropna().mod(1).eq(0).all() or not items.int_angry.dropna().isin(range(1,7)).all():
        raise ValueError('Unbound study day or response')
    if unit.endswith('other-kind'):
        items['kind'] = frame.loc[items.index,PARTNERS].bfill(axis=1).iloc[:,0]
        labels, codes = binding.PARTNER, meta['partner_codes']
    else:
        items['kind'] = frame.loc[items.index,'type_interaction']
        labels, codes = binding.KIND, meta['type_codes']
    if not items.kind.dropna().isin(labels).all():
        raise ValueError('Unbound category')
    # Assert the rare-category pool against the entire interaction branch.
    for code, info in codes.items():
        if items.kind.eq(int(code)).sum()!=info['rows']:
            raise ValueError('Category count differs from the verified binding')
    rare = {int(k) for k,v in codes.items() if v['rows']*50<meta['rows']}
    items['kind'] = items.kind.mask(items.kind.isin(rare),0)
    items = items.dropna()
    available = len(items)
    if unit.endswith('first-last-days'):
        days = frame.groupby('id',sort=False).day
        first, last = items.id.map(days.min()), items.id.map(days.max())
        early, late = items.day.lt(first+4), items.day.gt(last-4)
        items = items.loc[(last-first).ge(7) & (early | late)].copy()
        items['half'] = late.loc[items.index].astype(int)
    else:
        items['half'] = items.day.astype(int)%2
    if items.empty:
        raise ValueError('No rated interactions for the bound variant')
    people = pd.factorize(items.id,sort=True)[0]
    kinds = items.kind.to_numpy(int)
    names = [labels[k] if k else 'other (pooled)' for k in sorted(set(kinds))]
    return ((items.int_angry.to_numpy(float), people, kinds, items.half.to_numpy(int)), names,
            dict(rated_before_window=available, retained=len(items), people=int(items.id.nunique()),
                 half_counts=np.bincount(items.half,minlength=2).tolist()))


def fixture():
    from . import week11_sen3_anger_change as anger_change
    from . import week11_sen3_trait_cells as traits
    days = [1,3,5,11,12,15,2,5]
    f = pd.DataFrame(dict(id=[1]*6+[2]*2,day=days,interaction=[1]*8,
                          int_angry=[2,3,4,5,6,2,2,4],type_interaction=[1]*8))
    for c in PARTNERS:
        f[c]=np.nan
    f['interaction_partner2']=5.; f.loc[0,'interaction_partner1']=1.
    meta=dict(chosen='type_interaction',rows=8,type_codes={'1':{'rows':8}},
              partner_codes={'1':{'rows':1},'5':{'rows':7}})
    parts, _, scope = inputs(f,meta,'SEN3-ANG1-first-last-days')
    assert parts[0].tolist()==[2,3,6,2] and scope['half_counts']==[2,2]
    parts, _, _ = inputs(f,meta,'SEN3-ANG1-other-kind')
    assert parts[2].tolist()==[1]+[5]*7
    return dict(time_use=time_use.second_fixture(),trait_cells=traits.fixture(),anger_change=anger_change.fixture(), provider_partner_order=True, missing_day_never_bridged=True,
                end_windows_disjoint=True, short_spans_excluded=True)


def run(unit, directory, mode):
    if unit == time_use.SECOND:
        return time_use.run(unit, directory, mode)
    if unit.startswith('SEN3-TRC1-'):
        from . import week11_sen3_trait_cells as traits
        return traits.run(unit,directory,mode)
    if unit.startswith('SEN3-RGE1-'):
        from . import week11_sen3_anger_change as anger_change
        return anger_change.run(unit,directory,mode)
    if unit not in VARIANTS or mode!='execute':
        raise ValueError((unit,mode))
    fields=['id','day','interaction','type_interaction','int_angry']
    if unit.endswith('other-kind'):
        fields+=PARTNERS
    meta=read(bundle.gear.ROOT/'ANG1-bind/execute_SUMMARY.json')['diaries']['0057']
    args,names,scope=inputs(binding.get('0057',fields),meta,unit)
    op=bundle.operator('split')
    fit=op.run(*args,names=names,min_cell=2 if unit.endswith('min-cell2') else 1,B=2000,n_shuffle=200,seed=42)
    atomic(directory/'execute_SUMMARY.json',dict(unit=unit,variant=VARIANTS[unit],fit=fit,
           calibration='CAL4-ANG1-0057',scope=scope))


def check(unit,directory):
    if unit == time_use.SECOND:
        return time_use.check(unit, directory)
    if unit.startswith('SEN3-TRC1-'):
        from . import week11_sen3_trait_cells as traits
        return traits.check(unit,directory)
    if unit.startswith('SEN3-RGE1-'):
        from . import week11_sen3_anger_change as anger_change
        return anger_change.check(unit,directory)
    p=directory/'execute_SUMMARY.json'
    data=read(p)
    if data['unit']!=unit or data['fit']['counts']['n_rows']!=data['scope']['retained']:
        raise ValueError('Unverified sensitivity scope')
    return {p.name:filehash(p)}
