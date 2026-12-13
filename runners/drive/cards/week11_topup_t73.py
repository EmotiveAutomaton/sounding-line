"""Compare responses to partner intelligence less ambition within rater.

DESIGN CHECK (2026-12-12). Lessons read: LESSONS sections 2, 3 and 5.
Gates, null/alternative/direction: under the null, the gap has no link with a
yes after consensus attractiveness is held. Under the alternative, the
adjusted slope is positive among those who give ambition the highest share.
Failure direction: including the deciding rater in the consensus can bias
the slope higher than the independent partner estimate.
Verdict bands per arm, exhaustive: apply the supplied held verdict and the
third's own margin. A crossed interval, a refused fit or a failed control
is inconclusive. The lower two thirds are descriptions.
"""
from pathlib import Path

import numpy as np
import pandas as pd

from runners.stage14.common import filehash, read
from . import week11_topup_dating as dating, week11_topup_worlds as worlds
from .week11_topup_gear import ROOT

THIRDS = ('lower', 'middle', 'upper')


def third_by_rater(frame):
    shares = frame[['iid', 'amb1_1_share']].dropna().drop_duplicates()
    if shares.iid.duplicated().any():
        raise ValueError('Conflicting ambition shares for a rater')
    shares = shares.set_index('iid').amb1_1_share
    low, high = shares.quantile([1/3, 2/3])
    if not low < high:
        raise ValueError('Ambition thirds have identical boundaries')
    # Quantiles give every rater one vote. All boundary ties stay together.
    groups = pd.Series(np.where(shares <= low, 'lower',
                      np.where(shares <= high, 'middle', 'upper')), index=shares.index)
    return frame.iid.map(groups), [float(low), float(high)]


def panel():
    frame = dating.panel()
    frame['third'], cutoffs = third_by_rater(frame)
    frame['gap'] = frame.c_intel - frame.c_amb
    frame = frame.dropna(subset=['third','gap','c_attr','dec','iid'])
    frame = frame[frame.dec.isin([0, 1])]
    return frame[frame.groupby('iid').iid.transform('size') >= 2], cutoffs


def fixture():
    proof = dating.fixture()
    f = pd.DataFrame({'iid': [1,2,3,4,5,6], 'amb1_1_share':[0,0,.2,.2,.4,.5]})
    groups, bounds = third_by_rater(f)
    repeated = pd.concat([f,f.iloc[[5,5,5]]],ignore_index=True)
    assert third_by_rater(repeated)[1] == bounds
    assert groups.iloc[0] == groups.iloc[1] and groups.iloc[-1] == 'upper'
    return {**proof, 'cutoffs_use_one_vote_per_rater':True, 'ties_preserved':True}


def design(unit):
    if unit not in ('T73-cal','T73'):
        raise ValueError(unit)
    inputs, pins = dating.pins()
    calibration = unit.endswith('-cal')
    return dict(source='Keyed Columbia speed dates and normalized preference allocations',
                operations=['execute'], cap=20000 if calibration else 900, peak=1.25,
                inputs=[*inputs,*worlds.provenance('held')], expected=pins,
                requires=['T71-bind'] if calibration else ['T71-bind','T73-cal'])


def settings(group):
    median = float(group.groupby('iid').size().median())
    # The simulator takes an integer. Round a half down to claim less precision.
    return dict(PF_P=group.iid.nunique(), PF_E=int(np.floor(median)),
                PF_YES=float(group.dec.mean()))


def run(unit, directory, mode):
    frame, cutoffs = panel()
    cells = {}
    local_files = {}
    cal = None if unit == 'T73-cal' else read(ROOT/'T73-cal/execute_SUMMARY.json')
    for name in THIRDS:
        group = frame[frame.third == name]
        bound = settings(group)
        counts = dict(people=bound['PF_P'],dates=len(group),settings=bound)
        if cal is None:
            work = directory/name
            work.mkdir()
            simulation = worlds.run_world('held',work,bound)
            old = work/simulation['table']
            target = directory/(name+'-pf_held.txt')
            old.replace(target)
            local_files[target.name] = filehash(target)
            cells[name] = dict(**counts,margins=simulation['margins'],
                               planted_lines=simulation['planted_lines'],table=target.name)
            continue
        prior = cal['cells'][name]
        if prior['settings'] != bound or prior['dates'] != len(group) or cal['cutoffs'] != cutoffs:
            raise ValueError('Calibrated third differs')
        op = worlds.operator('held')
        fit = op.run(group.dec, group.gap, group.iid, covars=[group.c_attr], within=True,
                     B=1000,n_shuffle=200,seed=0,x_names=['gap'])
        cells[name] = dict(**counts,fit=fit,m_family=prior['margins']['m_family'],
                           reading=op.verdict(fit,'above',m=prior['margins']['m_family'],which='held'))
    worlds.summary(directory,unit,cutoffs=cutoffs,cells=cells,local_files=local_files,
                   limit='The calibration holds an activity family. The observed study holds consensus attractiveness. Its margin is a stand-in.')


check = worlds.check
