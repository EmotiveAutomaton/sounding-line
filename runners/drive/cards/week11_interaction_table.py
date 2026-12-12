"""Week 11 descriptive matrices of feelings and status at adjacent interactions.

DESIGN CHECK (2026-12-10). LESSONS sections 2, 3 and 5. Under a common factor
the slopes can reflect general pleasantness. The registered one-factor
residual describes departures from it. Every cell is descriptive. Missing
answers must not bridge interactions. The 0056 form has no connection measure.
"""
from pathlib import Path
import re

import numpy as np
import pandas as pd

from runners.stage14.common import atomic, filehash, read
from . import week7_answered_v1 as clocks
from . import week11_bindings_clock as binding
from . import week11_bundle as bundle


UNITS = {'RGE1-table-0057', 'RGE1-table-0056'}
BINDING = 'RGE1-bind-answered-h1'
STATUS = ['status_criticised', 'status_ignored', 'status_upstaged', 'status_sidelined']
SLIDERS = ['int_pleasure', 'int_activity']


def feelings(diary):
    if diary not in ('0056', '0057'):
        raise ValueError(diary)
    items = ['angry', 'sad', 'proud', 'success', 'superior', 'envious', 'resentful',
             'ashamed', 'insecure', 'enthusiastic', 'relaxed', 'anxious']
    if diary == '0057':
        items += ['excluded', 'lonely']
    return ['int_'+item for item in items] + SLIDERS


def design(unit):
    diary = unit[-4:]
    pages = binding.pages(diary)
    # The original inventories occupy pp. 13–14 and 17–18, respectively.
    first = 12 if diary == '0056' else 16
    inventory = ' '.join(pages[first:first+2])
    if set(re.findall(r'\bint_[a-z_]+\b', inventory)) != set(feelings(diary)):
        raise ValueError('Interaction inventory differs from reviewed codebook')
    wanted = STATUS + ['status_admired', 'status_respected']
    if set(wanted) != set(re.findall(r'\bstatus_[a-z_]+\b', inventory)):
        raise ValueError('Status inventory differs from reviewed codebook')
    pins = binding.files('ANG1-bind')
    return dict(inputs=[*pins, Path(__file__), Path(binding.__file__), Path(clocks.__file__),
                        Path(bundle.__file__), bundle.BASE/'ops/op_closes.py'], expected=pins,
                operations=['execute'], peak=3.5, cap=24000, requires=[BINDING],
                source='EMOTIONS interaction diary '+diary+' and its original Wave 1 codebook')


def prepare(frame, diary, connection):
    ordered, _ = clocks.chronology(frame[list(clocks.CLOCKS)], include_validity=True)
    data = frame.loc[ordered.index[ordered.valid_clock]].copy()
    data['beep'] = data.groupby(['id', 'day'], sort=False).cumcount() + 1
    data = data.loc[data.interaction.eq(1)].copy()
    data['respect'] = (data.status_admired + data.status_respected) / 2
    features = ['respect']
    if diary == '0057':
        if connection == 'comfort':
            data['connection'] = data.comfort
        elif connection == '7 minus int_excluded':
            data['connection'] = 7 - data.int_excluded
        else:
            raise ValueError('Unbound connection item on 0057')
        features.append('connection')
    elif not connection.startswith('No connection measure'):
        raise ValueError('The registered partial form requires the 0056 binding')
    features += STATUS
    return data, features


def support(data, emotions, features, episode):
    successor = data.shift(-1)
    adjacent = data.id.eq(successor.id) & (successor.day-data.day).between(0, 1)
    complete = data[features].notna().all(axis=1) & successor[features].notna().all(axis=1)
    counts = {}
    for emotion in emotions:
        pair = adjacent & complete & data[emotion].notna() & successor[emotion].notna()
        counts[emotion] = {}
        for label, admitted in [('all', pair), ('episode', pair & episode)]:
            counts[emotion][label] = dict(pairs=int(admitted.sum()), people=int(data.loc[admitted,'id'].nunique()))
    return counts


def fixture():
    data = pd.DataFrame({'id':['a']*5, 'day':[1,1,1,2,4], 'interaction':[1,1,1,1,1],
                         'status_admired':[2,4,4,6,6], 'status_respected':[4,4,4,4,2],
                         'int_angry':[4,2,np.nan,3,1], 'int_sad':[1,2,3,4,2],
                         'comfort':[3,2,1,5,4]})
    data['created_esm'] = ['2020-01-01T08:00:00Z','2020-01-01T09:00:00Z','2020-01-01T10:00:00Z',
                           '2020-01-02T09:00:00Z','2020-01-04T09:00:00Z']
    data['ended_esm'] = data.created_esm.str.replace(':00:00Z', ':01:00Z', regex=False)
    for key in STATUS:
        data[key] = [3,2,3,2,1]
    for diary, item in [('0057','comfort'),('0056','No connection measure; partial descriptive table only')]:
        rows, features = prepare(data.iloc[::-1], diary, item)
        assert ('connection' in features) == (diary=='0057') and rows.respect.iloc[0] == 3
        counts = support(rows,['int_angry','int_sad'],features,rows.int_angry.gt(1)&rows.status_criticised.gt(1))
        assert counts['int_angry']['all']['pairs']==1 and counts['int_sad']['all']['pairs']==3
    operator = bundle.operator('closes')
    person, day, prompt, feel, feat = operator._toy(13,P=150,T=14,planted=.8)
    rng = np.random.default_rng(42)
    out = operator.run(person,day,prompt,np.column_stack((feel,rng.normal(size=len(person)))),
                       np.column_stack((feat,rng.normal(size=len(person)))),B=30,n_shuffle=0,seed=42)
    for key in ('B','rank1_resid','M'):
        assert np.shape(out['fit']['all'][key]) == (3,3)
    return dict(calendar_gap_retained=True,missing_rating_retained=True,partial_0056=True,
                three_matrices_verified=True)


def run(unit, directory, mode):
    if unit not in UNITS or mode!='execute':
        raise ValueError((unit,mode))
    diary = unit[-4:]
    reference = read(bundle.gear.ROOT/BINDING/'execute_SUMMARY.json')['diaries'][diary]
    emotions = feelings(diary)
    fields = [*clocks.CLOCKS, 'interaction', *emotions, 'status_admired', 'status_respected', *STATUS]
    if diary=='0057' and reference['connection']=='comfort':
        fields.append('comfort')
    data, features = prepare(binding.get(diary,fields), diary, reference['connection'])
    if len(data)!=reference['rows']:
        raise ValueError('Interaction population differs from the reviewed binding')
    for field in emotions + ['status_admired','status_respected',*STATUS]:
        vals = data[field].dropna()
        if not (vals.between(0,100).all() if field in SLIDERS else vals.isin(range(1,7)).all()):
            raise ValueError('Response outside provider scale: '+field)
    episode = data.int_angry.gt(1) & data.status_criticised.gt(1)
    counts = support(data, emotions, features, episode)
    fit = bundle.operator('closes').run(data.id.to_numpy(),data.day.to_numpy(),data.beep.to_numpy(),
                 data[emotions].to_numpy(),data[features].to_numpy(),episode=episode.to_numpy(),
                 names=dict(feel=emotions,feat=features),B=2000,n_shuffle=200,seed=42)
    matrices = {label: None if panel is None else {k:panel[k] for k in ('B','rank1_resid','M')}
                for label,panel in fit['fit'].items()}
    atomic(directory/'execute_SUMMARY.json',dict(unit=unit,names=fit['names'],params=fit['params'],
            counts=fit['counts'],support=counts,matrices=matrices,notes=fit['notes'],
            connection=reference['connection'],source_sliders=SLIDERS,
            scope='Descriptive slope, residual and carry matrices. No crossed verdict on either table.'))


def check(unit,directory):
    path=directory/'execute_SUMMARY.json'
    data=read(path)
    emotions,features=data['names']['feel'],data['names']['feat']
    if data['unit']!=unit or emotions!=feelings(unit[-4:]) or features[0]!='respect':
        raise ValueError('Unverified descriptive table binding')
    for label,panel in data['matrices'].items():
        if panel is None:
            continue
        for key,matrix in panel.items():
            if len(matrix)!=len(emotions) or any(len(row)!=len(features) for row in matrix):
                raise ValueError('Incomplete '+label+' '+key+' table')
    return {path.name:filehash(path)}
