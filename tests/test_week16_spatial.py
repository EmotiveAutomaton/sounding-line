"""Tests of the public spatial adapter using no source data.
DESIGN CHECK (2026-12-23)
Lessons read: LESSONS sections 2 through 5 and CONTROLS section 1.
Gates, null/alternative/direction: under the null a thirteenth false positive
bars the field. Under the alternative reversed signs could bias negative.
Verdict bands per arm, exhaustive: quarantine incomplete, extra and failed
profiles or admit a descriptive table only.
"""
import numpy as np
import pytest

from runners.drive.cards import week16_wash_3 as card
from tools.week16_return import spatial_projection


def made():
    data=dict(sample=400,retain=False,limit='test',rows=[],atlas={},support={})
    for name,sets in card.TRACERS.items():
        for t in sets:
            data['atlas'][name+'_'+t]=[132032,132032]
    for src,label,pair in card.grid():
        key=src+' '+label
        if not pair:
            data['support'][key]=[132032,132032] if src=='CANlab' else [500,9704]
        data['rows'].append(dict(key=key,calls=12,estimates=[[.1,-.2,.2,501/1001]
                                                             for _ in card.targets(pair)]))
    return data


def test_affine_ties_and_repeated_peaks():
    assert card.fixture(None)['oracle']
    assert np.isclose(card.norm(np.arange(100.))@card.norm(-np.arange(100.)),-1)


def test_thirteenth_call_holds_entire_field():
    x=made()
    assert spatial_projection(x)[2]==94
    x['rows'][0]['calls']=13
    with pytest.raises((ValueError,RuntimeError,AssertionError)):
        spatial_projection(x)
    x['rows'][0]['estimates']=[]
    _,held,n=spatial_projection(x)
    assert held==['CANlab reward'] and n==84


@pytest.mark.parametrize('fault',['tracer','term','shape','tail','extra'])
def test_projection_rejects_incomplete_or_unregistered_data(fault):
    x=made()
    if fault=='tracer':
        x['atlas'].popitem()
    if fault=='term':
        x['support']['v7 sensory']=[1,10203]
    if fault=='shape':
        x['rows'].reverse()
    if fault=='tail':
        x['rows'][0]['estimates'][0][-1]=.5
    if fault=='extra':
        x['rows'][0]['unreviewed']=[]
    with pytest.raises((ValueError,RuntimeError,AssertionError)):
        spatial_projection(x)
