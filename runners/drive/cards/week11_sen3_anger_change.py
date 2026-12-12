"""One-setting checks for the primary anger and respect comparison in diary 0057.

DESIGN CHECK (2026-12-10). Lessons read: LESSONS sections 2, 3 and 5. Gates, null/alternative/direction: Under the null both feelings follow common changes in pleasantness. Under the alternative anger changes more specifically with respect than sadness does. Failure direction: skipping missing occasions or including tied median floor responses can inflate support and produce a false pass. Verdict bands per arm, exhaustive: report the source-matched parent rule as a sensitivity, with its unchanged void, descriptive, undecided, met or missed branches and the support of the changed setting.
"""
from pathlib import Path

import pandas as pd

from runners.stage14.common import atomic, filehash, read
from . import week11_bundle as bundle
from . import week11_rge1 as parent


SETTINGS = {
    'SEN3-RGE1-same-day': 'Allow the next interaction on the same study day only.',
    'SEN3-RGE1-upper-half-anger': 'An episode requires anger strictly above the person’s median on recorded interactions and criticism above the lowest response. Ties at the median do not qualify.',
    'SEN3-RGE1-respected': 'Use the single respected item for the respect feature.',
    'SEN3-RGE1-other-connection': 'Use the other of comfort and reverse-coded exclusion for the connection feature.',
}


def design(unit):
    if unit not in SETTINGS:
        raise ValueError(unit)
    spec = parent.design(parent.PRIMARY)
    spec['inputs'] += [Path(parent.__file__), Path(parent.original.__file__)]
    spec['requires'] += [parent.PRIMARY, 'CAL4-RGE1-0057']
    spec.update(cap=9500, source='EMOTIONS 0057 interaction diary. '+SETTINGS[unit])
    return spec


def settings(unit, frame, chosen):
    if unit not in SETTINGS or chosen not in ('comfort','7 minus int_excluded'):
        raise ValueError('Unbound sensitivity or connection item')
    f = frame.copy()
    episode = f.int_angry.gt(1) & f.status_criticised.gt(1)
    if unit.endswith('upper-half-anger'):
        median = f.groupby('id',sort=False).int_angry.transform('median')
        episode = f.int_angry.gt(median) & f.status_criticised.gt(1)
    elif unit.endswith('respected'):
        f['respect'] = f.status_respected
    elif unit.endswith('other-connection'):
        f['connection'] = 7 - f.int_excluded if chosen == 'comfort' else f.comfort
    return f, episode.fillna(False), 0 if unit.endswith('same-day') else 1


def pair_counts(f, feelings, features, episode, gap):
    ordered, complete, ep = parent.binding.pairs(f, feelings + features, episode)
    ok = ordered.day.shift(-1).sub(ordered.day).between(0,gap)
    return int((complete & ok).sum()), int((ep & ok).sum())


def fixture():
    f = pd.DataFrame(dict(id=['a']*4+['b']*3, day=[1,1,2,2,1,1,2], beep=[1,2,1,2,1,2,1],
                          int_angry=[1,1,2,4,2,2,2],int_sad=[1,2,1,4,3,1,2],status_criticised=[2]*7,
                          status_respected=[5]*7,respect=[4]*7,comfort=[1]*7,connection=[1]*7,int_excluded=[2]*7))
    a,e,gap = settings('SEN3-RGE1-upper-half-anger',f,'comfort')
    assert e.tolist()==[False,False,True,True,False,False,False]
    a,e,gap = settings('SEN3-RGE1-same-day',f,'comfort')
    assert pair_counts(a,['int_angry','int_sad'],['respect','connection'],e,gap)==(3,2)
    a,e,gap = settings('SEN3-RGE1-respected',f,'comfort')
    assert a.respect.eq(5).all() and a.connection.eq(1).all() and gap==1
    assert settings('SEN3-RGE1-other-connection',f,'comfort')[0].connection.eq(5).all()
    assert settings('SEN3-RGE1-other-connection',f,'7 minus int_excluded')[0].connection.eq(1).all()
    return dict(median_ties_excluded=True,day_boundary_preserved=True,only_named_feature_replaced=True,
                both_registered_connection_orders=True)


def run(unit, directory, mode):
    if mode != 'execute':
        raise ValueError(mode)
    ref = read(bundle.gear.ROOT/parent.original.UNIT/'execute_SUMMARY.json')['diaries']['0057']
    frame, feelings, features, _, base_pairs = parent.inputs(parent.PRIMARY, ref)
    f, episode, gap = settings(unit, frame, ref['connection'])
    complete, ep = pair_counts(f, feelings, features, episode, gap)
    fit = bundle.operator('closes').run(f.id.to_numpy(),f.day.to_numpy(),f.beep.to_numpy(),
              f[feelings].to_numpy(),f[features].to_numpy(),episode=episode.to_numpy(),
              names=dict(feel=feelings,feat=features),max_gap_days=gap,B=2000,n_shuffle=200,seed=42)
    atomic(directory/'execute_SUMMARY.json',dict(unit=unit,setting=SETTINGS[unit],fit=fit,
           complete_pairs=complete,complete_episode_pairs=ep,base_complete_pairs=base_pairs,
           max_gap_days=gap,calibration='CAL4-RGE1-0057'))


def check(unit,directory):
    p=directory/'execute_SUMMARY.json'
    d=read(p)
    if d['unit']!=unit or d['setting']!=SETTINGS[unit] or d['fit']['counts']['n_pairs_all']<d['complete_pairs']:
        raise ValueError('Changed sensitivity or invalid pair count')
    return {p.name:filehash(p)}
