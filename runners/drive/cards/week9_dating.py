"""Registered dating comparisons on GAT3's other-rater consensus."""
from pathlib import Path
from zipfile import ZipFile
import numpy as np
import pandas as pd
from . import week8_gat3 as earlier, week9_local as local


def design(card,unit):
    if unit != card+'-dating':
        raise ValueError('Unknown dating unit')
    schema,path,_ = earlier.source()
    gate = 'BND1-band-replay' if card=='BND1' else 'SET1-operator-replay'
    return local.design(card,'Columbia keyed speed dating, class P',
                        [schema,path,Path(earlier.__file__),Path(__file__)],{path:earlier.PIN},
                        22000 if card=='BND1' else 18000,1.4,[gate])


def fixture():
    sample=pd.DataFrame(dict(iid=[1,1,2,3],pid=[9]*4,amb=[1,3,4,8],intel=[1,3,4,8],attr=[1,3,4,8]))
    c=earlier.consensus(sample)
    np.testing.assert_allclose(c.c_amb,[6,6,5,3])
    return {'constructed':True,'checks':['whole-rater exclusion including repeated encounters',
                                         'other-rater scale and count']}


def panel(card):
    _,path,rec=earlier.source()
    fields=['iid','pid','dec','attr','intel','amb','amb3_1' if card=='BND1' else 'order']
    with ZipFile(path) as z, z.open(rec['csv_member']) as stream:
        frame=pd.read_csv(stream,encoding='latin1',usecols=fields).apply(pd.to_numeric,errors='raise')
    keyed=frame.dropna(subset=['iid','pid']).copy()
    frame2=earlier.consensus(keyed)
    cc=['c_attr','c_intel','c_amb']
    base=frame2.loc[frame2.dec.isin([0,1])].dropna(subset=[*cc,fields[-1]]).copy()
    base=base[base.amb3_1.between(1,10)] if card=='BND1' else base[base.order.ge(1)&base.order.eq(base.order.round())]
    counts=dict(source_rows=len(frame),keyed=len(keyed),occasions=len(base),people=base.iid.nunique(),
                partners=base.pid.nunique(),excluded_rows=len(frame)-len(base),
                missing_by_field=frame[fields].isna().sum().to_dict())
    return base,counts


def positive_control(base):
    centered=base[['dec','c_attr']]-base.groupby('iid')[['dec','c_attr']].transform('mean')
    control=float((centered.dec*centered.c_attr).sum()/(centered.c_attr**2).sum())
    if not control>0:
        raise ValueError('Positive attractiveness control failed')
    return control


def settings(base):
    targets=['level','slope_0','slope_1','slope_2']
    return local.slopes(base.dec.to_numpy(),base[['c_attr','c_intel','c_amb']].to_numpy(),
                        base.iid.to_numpy(int),base.order.to_numpy(int)%2,
                        [(k,k,'repeats',.5) for k in targets])


def run(card,unit,d,mode):
    base,counts=panel(card)
    control=positive_control(base)
    if card=='BND1':
        op=local.bundle.operator('band')
        result=op.run(*(base[k].to_numpy() for k in ['dec','iid','pid','c_intel','c_amb','c_attr','amb3_1']),seed=39)
        result['decisions']={k:op.verdict(result,k,m=.03) for k in ('int_draws','band','inside')}
    else:
        result=settings(base)
    local.summary(d,mode,counts,{'within_rater_attractiveness_slope':control},result)
