"""Round 42 crossed anger comparison on the previously bound diary clocks.

DESIGN CHECK (LESSONS 2, 3 and 5). A common pleasantness factor or ordinary
return to a person's average can imitate an anger-specific change. Cross two
feelings with two features, retain missing occasions when forming adjacent
pairs, and qualify each source's margins before reading a contrast.
"""
from pathlib import Path

import numpy as np
import pandas as pd

from runners.stage14.common import atomic, filehash, read
from . import week11_bindings_clock as binding
from . import week11_bundle as bundle
from . import week11_forgiving as forgiving
from . import week11_rge1_answered_h1 as original
from . import week7_answered_v1 as clocks

PRIMARY = 'RGE1-0057'
DAILY = {'RGE1-0062': ('angry_daily', 'sad_daily'),
         'RGE1-0072': ('parent_angry', 'parent_sad')}
TABLES = {'RGE1-table-0057', 'RGE1-table-0056'}


def design(unit):
    if unit == forgiving.UNIT:
        return forgiving.design()
    if unit in TABLES:
        from . import week11_interaction_table as tables
        return tables.design(unit)
    if unit != PRIMARY and unit not in DAILY:
        record = original.design(unit)
        record['inputs'].append(Path(original.__file__))
        return record
    pins = binding.files('RGE1-bind')
    return dict(inputs=[*pins, Path(binding.__file__), Path(clocks.__file__),
                        Path(bundle.__file__), bundle.BASE/'ops/op_closes.py'],
                expected=pins, requires=[original.UNIT], operations=['execute'],
                peak=2.5, cap=18000, source='Previously bound OpenESM diary '+unit[-4:])


def prepare_interactions(frame, connection):
    ordered, _ = clocks.chronology(frame[list(clocks.CLOCKS)], include_validity=True)
    frame = frame.loc[ordered.index[ordered.valid_clock]].copy()
    frame['beep'] = frame.groupby(['id', 'day'], sort=False).cumcount() + 1
    frame = frame.loc[frame.interaction.eq(1)].copy()
    if connection not in ('comfort', '7 minus int_excluded'):
        raise ValueError('Unbound connection item')
    frame['respect'] = (frame.status_admired + frame.status_respected) / 2
    frame['connection'] = frame.comfort if connection == 'comfort' else 7 - frame.int_excluded
    return frame


def inputs(unit, reference):
    feelings = ['int_angry', 'int_sad']
    features = ['respect', 'connection']
    if unit == PRIMARY:
        cols = [*clocks.CLOCKS, 'interaction', *feelings, 'status_admired',
                'status_respected', 'status_criticised', 'comfort', 'int_excluded']
        frame = prepare_interactions(binding.get('0057', cols), reference['connection'])
        episode = frame.int_angry.gt(1) & frame.status_criticised.gt(1)
        _, take, positive = binding.pairs(frame, feelings + features, episode)
        if (int(take.sum()), int(positive.sum())) != (reference['pairs'], reference['episode_pairs']):
            raise ValueError('The complete-pair clock differs from the binding')
    else:
        feelings = list(DAILY[unit])
        cols = feelings + ['unappreciated', 'connected']
        rows, _ = binding.usable_clock(binding.get(unit[-4:], ['id', 'day', *cols]), False)
        frame = rows.groupby(['id', 'day'], as_index=False)[cols].mean()
        # The registered operator centres within person. Reversing the sign
        # therefore works on either answer scale without inventing end points.
        frame['respect'] = -frame.unappreciated
        frame['connection'] = frame.connected
        frame['beep'] = 1
        _, take, _ = binding.pairs(frame, feelings + features)
        if int(take.sum()) != reference['consecutive_pairs']:
            raise ValueError('The consecutive-day count differs from the binding')
        episode = None
    return frame, feelings, features, episode, int(take.sum())


def fixture():
    from . import week11_interaction_table as tables
    original.fixture()
    forgiving_proof = forgiving.fixture()
    source = pd.DataFrame({
        'id': ['a'] * 5, 'day': [1, 1, 2, 2, 4],
        'created_esm': ['2020-01-01 08:00:00','2020-01-01 09:00:00','2020-01-02 08:00:00',
                        '2020-01-02 09:00:00','2020-01-04 08:00:00'],
        'interaction': [1, 1, 1, 1, 1], 'int_angry': [2, 3, 4, 1, 2],
        'int_sad': [1, 2, 3, 2, 1], 'status_respected': [2, 3, 2, 4, 3],
        'status_admired': [3, 4, 5, 4, 3], 'status_criticised': [2, 1, 3, 2, 1],
        'comfort': [3, np.nan, 4, 4, 4], 'int_excluded': [1, 2, 3, 4, 5]})
    source['created_esm'] += 'Z'
    source['ended_esm'] = source.created_esm.str.replace(':00:00', ':01:00', regex=False)
    f = prepare_interactions(source.iloc[::-1], 'comfort')
    _, take, ep = binding.pairs(f, ['int_angry','int_sad','respect','connection'],
                                f.int_angry.gt(1) & f.status_criticised.gt(1))
    assert take.sum() == ep.sum() == 1 and f.respect.iloc[0] == 2.5
    op = bundle.operator('closes')
    p, day, prompt, feel, feat = op._toy(2, P=180, T=18, planted=.8)
    test = op.run(p, day, prompt, feel, feat, B=100, n_shuffle=0, seed=3)
    assert test['fit']['all']['angle']['lo'] > 0
    return dict(gap_and_missing_preserved=True, answered_clock=True, planted_crossed_angle=True,
                descriptive_tables=tables.fixture(), forgiving_days=forgiving_proof)


def run(unit, directory, mode):
    if unit == forgiving.UNIT:
        if mode != 'execute':
            raise ValueError(mode)
        return forgiving.run(directory)
    if unit in TABLES:
        from . import week11_interaction_table as tables
        return tables.run(unit, directory, mode)
    if unit != PRIMARY and unit not in DAILY:
        return original.run(unit, directory, mode)
    if mode != 'execute':
        raise ValueError(mode)
    references = read(bundle.gear.ROOT/original.UNIT/'execute_SUMMARY.json')['diaries']
    f, feelings, features, episode, complete = inputs(unit, references[unit[-4:]])
    result = bundle.operator('closes').run(
        f.id.to_numpy(), f.day.to_numpy(), f.beep.to_numpy(), f[feelings].to_numpy(),
        f[features].to_numpy(), episode=None if episode is None else episode.to_numpy(),
        names=dict(feel=feelings, feat=features), B=2000, n_shuffle=200, seed=42)
    atomic(directory/'execute_SUMMARY.json', dict(unit=unit, fit=result, complete_pairs=complete,
           calibration='CAL4-'+unit, decision='Source-specific calibration precedes any verdict. '
           'Complete pairs count both endpoints on all four variables. The operator also reports '
           'its adjacent occasions and uses its own complete cases for each feeling.'))


def check(unit, directory):
    if unit == forgiving.UNIT:
        return forgiving.check(directory)
    if unit in TABLES:
        from . import week11_interaction_table as tables
        return tables.check(unit, directory)
    if unit != PRIMARY and unit not in DAILY:
        return original.check(unit, directory)
    path = directory/'execute_SUMMARY.json'
    data = read(path)
    if data['unit'] != unit or data['fit']['counts']['n_pairs_all'] < data['complete_pairs']:
        raise ValueError('Unverified pairs')
    return {path.name: filehash(path)}
