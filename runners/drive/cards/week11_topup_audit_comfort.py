"""Round 43 thermal-comfort audits on the original building estimators.

Permanent source record keys order repeated responses. Donors must share the
recipient's building and report count. Whole score profiles move together.
Rows missing an unambiguous respondent key cannot enter the person control.
"""
from collections import defaultdict
from pathlib import Path

import numpy as np
import pandas as pd

from runners.stage14.common import read
from . import week5_sp as original, week5_sp1_h2 as neutral
from . import week11_topup_taud as audit, week11_topup_audit_fit as router, week11_topup_worlds as worlds

BASE = audit.ROOT.parent/'drive-week5-20261107'
SOURCE = BASE/'SP-source'


def reference(card):
    name = 'SP1_h2_PRIMARY.json' if card == 'SP1' else 'SP2_PRIMARY.json'
    return audit.STAGE/'WEEK5'/name


def building_arrays(frame, card):
    """Freeze the original 30-report and varying-temperature support."""
    groups = []
    for _, group in frame.groupby('building_id', sort=True):
        t = group.top.to_numpy(float)
        if len(t) < 30 or np.ptp(t) < 1e-8:
            continue
        centered = t - t.mean()
        groups.append((group.index.to_numpy(), centered/(centered @ centered), float(t.mean()),
                       group.cooling_type.iloc[0], group.t_mot_isd.mean()))
    return groups


def statistic(groups, scores, card):
    rows = []
    for indices, weights, mean_t, cooling, weather in groups:
        y = scores[indices]
        slope = float(weights @ y)
        point = mean_t - y.mean()/(.5 if slope < .1 else slope)
        rows.append((slope, point, cooling, weather))
    table = pd.DataFrame(rows, columns=['slope','neutral','cooling','weather'])
    return (neutral.estimate if card == 'SP1' else original.estimate)(table,card)


def donors(frame):
    groups = defaultdict(list)
    for (building, _), visits in frame.groupby(['building_id','subject_id'], sort=True):
        rows = visits.sort_values('record_id', kind='stable').index.to_numpy()
        groups[(building,len(rows))].append(rows)
    return [np.array(value) for value in groups.values()]


def fixture():
    rising = np.arange(30) % 5
    frame = pd.DataFrame(dict(building_id=np.repeat([1,2],30),top=np.tile(rising,2),
                              cooling_type=np.repeat([original.AC,original.NV],30),
                              t_mot_isd=12,subject_id=np.tile(np.arange(15),4),
                              record_id=np.arange(60)))
    groups = building_arrays(frame,'SP2')
    assert np.isclose(statistic(groups,np.r_[2*rising,rising],'SP2'),1.)
    assert abs(statistic(groups,np.ones(60),'SP2')) < 1e-12
    bundles = donors(frame)
    assert len(bundles) == 2 and all(a.shape == (15,2) for a in bundles)
    for group in bundles:
        assert (group[:,1]-group[:,0] == 15).all()
    tables = pd.DataFrame(dict(cooling=[original.AC]*3+[original.NV]*3,
                               weather=[8,10,12]*2, neutral=[8,10,12,16,20,24]))
    assert np.isclose(neutral.estimate(tables,'SP1'),1.)


def design(card):
    fixture()
    d = BASE/('SP1.h2' if card=='SP1' else 'SP2')
    prior, plan, src = read(reference(card)), read(d/'PLAN.json'), read(SOURCE/'PLAN.json')
    expected = {d/'PLAN.json':prior['source_plan_sha256'], d/'COMPLETE.json':prior['source_complete_sha256']}
    for mod in [original, *([neutral] if card=='SP1' else [])]:
        path = Path(mod.__file__)
        expected[path] = plan['pins'][str(path)]
    expected[Path(src['inputs']['measurements'])] = original.MEASUREMENT_SHA
    expected[Path(src['inputs']['metadata'])] = original.METADATA_SHA
    return dict(source='ASHRAE Global Thermal Comfort Database II v2.1 original field measurements and building metadata',
                peak=.65,cap=900,operations=['execute'],requires=['TAUD-class'],
                inputs=[Path(__file__),Path(router.__file__),Path(worlds.__file__),reference(card),SOURCE/'PLAN.json',*expected],
                expected=expected)


def run(unit, directory):
    card = unit.rsplit('-',1)[1]
    prior = read(reference(card))['result']
    inputs = read(SOURCE/'PLAN.json')['inputs']
    fields = ['record_id','building_id','subject_id','top','thermal_sensation','t_mot_isd']
    frame = pd.read_csv(inputs['measurements'],usecols=fields,
                        dtype={'subject_id':'string','record_id':'string'})
    buildings = pd.read_csv(inputs['metadata'],usecols=['building_id','cooling_type'])
    if frame.record_id.isna().any() or frame.record_id.duplicated().any() or len(frame)!=109033:
        raise ValueError('The original measurement records cannot be bound')
    frame = frame.merge(buildings,on='building_id',validate='many_to_one')
    frame = frame.dropna(subset=['top','thermal_sensation']).reset_index(drop=True)
    groups = building_arrays(frame,card)
    scores = frame.thermal_sensation.to_numpy(float)
    if (len(groups)!=prior['buildings'] or sum(len(g[0]) for g in groups)!=prior['rows']
            or not np.isclose(statistic(groups,scores,card),prior['estimate'],rtol=0,atol=1e-9)):
        raise ValueError('Historical building roster or original effect did not replay')
    # Subject codes can be local to individual studies. Avoid conflating equal
    # codes in different buildings. Exclude these ambiguous codes in full.
    frame.subject_id = frame.subject_id.str.strip().replace('',pd.NA)
    many = frame.groupby('subject_id').building_id.nunique()
    ambiguous = set(many[many>1].index)
    target = [g[0] for g in groups if g[3] in (original.AC,original.NV)
              and (card=='SP2' or np.isfinite(g[4]))]
    target = frame.loc[np.concatenate(target)].copy()
    absent = target.subject_id.isna()
    conflicts = target.subject_id.isin(ambiguous)
    keyed = target.loc[~(absent|conflicts)].reset_index(drop=True)
    groups = building_arrays(keyed,card)
    index = np.concatenate([g[0] for g in groups]) if groups else []
    retained = keyed.loc[index].reset_index(drop=True)
    groups = building_arrays(retained,card)
    bundles = donors(retained)
    movable = sum(len(g) for g in bundles if len(g)>1)
    y = retained.thermal_sensation.to_numpy(float)
    point = statistic(groups,y,card) if groups else None
    board = dict(original=prior['estimate'],original_ci=prior['interval'],all_buildings=prior['buildings'],
                 original_rows=prior['rows'],target_rows=len(target),missing_id=int(absent.sum()),
                 ambiguous_id=int(conflicts.sum()),restricted_rows=len(retained),people=retained.subject_id.nunique(),
                 restricted_buildings=len(groups),movable=movable,restricted_effect=point)
    hi = None
    if point is not None and movable >= 2:
        rng = np.random.default_rng(43)
        null = []
        for _ in range(200):
            shuffled = y.copy()
            for group in bundles:
                shuffled[group] = y[group[rng.permutation(len(group))]]
            null.append(statistic(groups,shuffled,card))
        if any(value is None or not np.isfinite(value) for value in null):
            raise ValueError('Building support changed in a whole-profile deal')
        lo,hi = np.quantile(null,[.025,.975])
        board.update(deals=200,null95=[lo,hi],excess=point-hi)
    full = len(retained)==len(target)
    reading = 'gone' if full and hi is not None and point<=hi else 'could not say'
    worlds.summary(directory,unit,**board,full_target=full,reading=reading,
                   world='No made world for the whole-respondent control on this building statistic.',
                   limit='Missing or ambiguous respondent codes reduce the eligible buildings. The source measures temperature and sensation in occupied buildings. Cooling type also reflects differences in exposure and control.')
