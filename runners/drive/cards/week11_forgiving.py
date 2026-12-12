"""Week 11 section 4. Descriptive forgiveness and anger comparison in Beck 0060.

DESIGN CHECK (LESSONS sections 2, 3 and 5). Use the daily RGE1 form because
the branch asks about the same days. A null association and a slope of either
sign are descriptive. Preserve days without answers and the valid binary zero.
Forgivingness refers to a reported disposition. The second feature measures
the absence of reported loneliness, the source's previously bound belonging
item. Neither feature identifies a particular wrong or another person's act.
"""
from pathlib import Path

import numpy as np
import pandas as pd

from runners.stage14.common import atomic, filehash, read
from . import week10_lat_0060 as beck
from . import week11_bundle as bundle

UNIT = 'RGE1-forgiving-0060'
FEELINGS = ['angry', 'sad']
FEATURES = ['forgiving', 'absence_of_loneliness']
RATINGS = [*FEELINGS, 'forgiving', 'lonely']


def design():
    table, _, _, inputs, pins = beck.source()
    folder = table.parent.parent
    dictionary = folder / 'DOCUMENTED_METADATA.json'
    fields = {f['name']: f for f in read(dictionary)['features']}
    for key in RATINGS:
        field = fields[key]
        if field['assessment_type'] != 'ESM':
            raise ValueError('Expected prompt-level assessment for '+key)
        if key == 'lonely':
            if field['variable_type'] != 'binary' or '0 = did not occur' not in field['coding'] or '1 = occurred' not in field['coding']:
                raise ValueError('Undocumented loneliness indicators')
        elif field['variable_type'] != 'rating_scale' or '1 to 5' not in field['coding']:
            raise ValueError('Undocumented five-point item '+key)
    operator = bundle.BASE / 'ops/op_closes.py'
    audit = folder.parents[1] / '_handoffs/repo-requests/DC-20261209-R42/01-census-and-instruments/EVIDENCE.json'
    terms = folder / 'REPORTING_R48.md'
    pins.update({operator:bundle.materialize()[operator],
                 dictionary:'f727d31c958524abad63a5ec01dbab79bdb6cb139ffe7948ce339f76a6ddd175',
                 table:'14cc03a8b6886d20b68ee2bff8bdc8aa6baaaccfda307c883a24f121c2f6ca3c',
                 audit:'19ebcd852199a358474384ca0e88dc3a279b922a90ee4d92fee9f72d9b05abb2',
                 terms:'c965a2a20e54bc347f1ec2854722d156e6351102f8dfe0855825ace9d0cc4350'})
    deps = [Path(m.__file__) for m in (beck,beck.other,beck.other.diary,bundle)]
    return dict(source='Beck openESM 0060 v2.0.0. Noncommercial daily self-report comparison.',
                inputs=list(dict.fromkeys([*inputs,*pins,*deps,Path(__file__),
                      beck.other.INVENTORY/'COMPLETE.json',beck.other.INVENTORY/'execute_INVENTORY.json'])),
                expected=pins,operations=['execute'],requires=[],peak=2.5,cap=12000)


def daily(frame):
    frame = frame[['id', 'day', *RATINGS]].copy()
    days = pd.to_numeric(frame.day, errors='raise')
    if days.isna().any() or frame.id.isna().any() or not days.mod(1).eq(0).all():
        raise ValueError('The bound person and study day must identify every prompt')
    frame['day'] = days.astype(int)
    for key in RATINGS:
        frame[key] = beck.scale(frame[key], (0, 1) if key == 'lonely' else (1, 5))
    frame['absence_of_loneliness'] = 1. - frame.lonely
    measures = [*FEELINGS, *FEATURES]
    daily = frame.groupby(['id', 'day'], sort=True)[measures].mean().reset_index()
    following = daily.shift(-1)
    adjacent = daily.id.eq(following.id) & following.day.sub(daily.day).eq(1)
    complete = daily[measures].notna().all(axis=1)
    pairs = adjacent & complete & following[measures].notna().all(axis=1)
    support = dict(people=int(daily.id.nunique()),prompts=len(frame),days=len(daily),
                   all_four_same_prompt=int(frame[measures].notna().all(axis=1).sum()),
                   complete_days=int(complete.sum()),consecutive_pairs=int(adjacent.sum()),
                   complete_pairs=int(pairs.sum()),people_with_complete_pairs=int(daily.loc[pairs,'id'].nunique()))
    return daily, support


def fixture():
    panel = pd.DataFrame(dict(id=[1,1,1,1,1,2,2],day=[1,1,2,3,5,1,3],
                              angry=[1,3,4,1,5,1,2],sad=[3,1,2,3,1,1,2],
                              forgiving=[4,2,5,np.nan,2,1,3],lonely=[0,1,0,1,0,0,1]))
    data,s = daily(panel.iloc[::-1])
    assert s == dict(people=2,prompts=7,days=6,all_four_same_prompt=6,complete_days=5,
                     consecutive_pairs=2,complete_pairs=1,people_with_complete_pairs=1)
    assert data.absence_of_loneliness.iloc[:2].tolist() == [.5,1.] and data.angry.iloc[0] == 2
    result = bundle.operator('closes').run(data.id, data.day, np.ones(len(data)), data[FEELINGS],
                 data[FEATURES], names=dict(feel=FEELINGS,feat=FEATURES), B=30, n_shuffle=0)
    assert result['counts']['n_pairs_all'] == 2 and result['fit']['all'] is None
    return dict(binary_zero_valid=True,no_cross_person_or_missing_day_pairs=True,
                missing_response_preserved=True,unsupported_table_withheld=True)


def run(directory):
    table, *_ = beck.source()
    frame = pd.read_csv(table,sep='\t',usecols=['id','day',*RATINGS],encoding='utf-8-sig')
    days,counts = daily(frame)
    # Run the registered operator even when a pair or participant floor withholds its table.
    fit = bundle.operator('closes').run(pd.factorize(days.id,sort=True)[0],days.day.to_numpy(),
                  np.ones(len(days),dtype=int),days[FEELINGS].to_numpy(),days[FEATURES].to_numpy(),
                  episode=None,names=dict(feel=FEELINGS,feat=FEATURES),B=2000,n_shuffle=200,seed=42)
    if fit['counts']['n_pairs_all'] != counts['consecutive_pairs']:
        raise ValueError('Operator paired different study days')
    following = days.shift(-1)
    adjacent = days.id.eq(following.id) & following.day.sub(days.day).eq(1)
    cells = {}
    for feeling in FEELINGS:
        variables = [feeling,*FEATURES]
        valid = adjacent & days[variables].notna().all(axis=1) & following[variables].notna().all(axis=1)
        cells[feeling] = dict(pairs=int(valid.sum()), people=int(days.loc[valid,'id'].nunique()))
    atomic(directory/'execute_SUMMARY.json',dict(unit=UNIT,names=fit['names'],params=fit['params'],
           counts=counts,operator_counts=fit['counts'],fit=fit['fit']['all'],shuffles=fit['shuffles'],
           complete_by_feeling=cells,reason=fit['reason'],
           scope='Descriptive all-pairs call on daily ratings. No criticism-specific episode or verdict.'))


def check(directory):
    path=directory/'execute_SUMMARY.json'
    data=read(path)
    if data['unit']!=UNIT or data['names'] != dict(feel=FEELINGS,feat=FEATURES):
        raise ValueError('Source or feature order changed')
    return {path.name:filehash(path)}
