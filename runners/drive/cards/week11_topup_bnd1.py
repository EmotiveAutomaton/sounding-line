"""Refit the registered Columbia dating-band models with recorded session controls.

DESIGN CHECK (LESSONS sections 3–5). Under an order-only signal an apparent
intelligence effect should disappear after adding order. A separate planted
intelligence effect should survive. Preserve the original spline, both arms
and both whole-cluster bootstraps. Rater-constant columns are absorbed. An
aliased control is unidentified. A reversed intelligence effect on both
intervals is gone; otherwise the missing elapsed duration leaves the full
audit undecided. Record the two-sided band separately from intelligence.
"""
import importlib.util
from pathlib import Path
from zipfile import ZipFile

import numpy as np
import pandas as pd

from runners.stage14.common import filehash, read
from . import week11_topup_gat3 as dating
from . import week11_topup_worlds as reports

UNIT = 'TAUD-W9-BND1-dating'
OLD = dating.OLD.parent.parent / 'drive-week9-20261129/BND1-dating'
OPERATOR = dating.dating.gear.REPO / '.agent-state/drive-20261129/week9/bundle/ops/op_band.py'
OPERATOR_HASH = '9b26595cb3d4d9299abb2450904a5b091edce5154a7d39485b8dc7a88e4a0ceb'
FIELDS = ['dec','iid','pid','c_intel','c_amb','c_attr','amb3_1']


def load_operator():
    if filehash(OPERATOR) != OPERATOR_HASH:
        raise ValueError('The registered band operator changed')
    spec = importlib.util.spec_from_file_location('original_dating_band', OPERATOR)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def band_fit(frame, controls, draws):
    # The private module instance keeps the original estimator and both
    # bootstrap loops intact. Extend its model matrix before either loop.
    op = load_operator()
    values = [frame[k].to_numpy() for k in FIELDS]
    if not np.isfinite(np.column_stack([*values,controls])).all():
        raise ValueError('Pass the complete panel before attaching controls')
    indices = list(dating.independent_controls(frame.iid.to_numpy(), controls))
    if indices:
        first = op._Q
        original_build = op._build
        original_fits = op._FITS
        def build(*args):
            matrix, knots = original_build(*args)
            matrix[:,first:] = controls[:,indices]
            centered = pd.DataFrame(matrix).groupby(args[1]).transform(lambda x: x-x.mean()).to_numpy()
            for terms in original_fits.values():
                rank = np.linalg.matrix_rank(centered[:,terms])
                expanded = terms + list(range(first,op._Q))
                if np.linalg.matrix_rank(centered[:,expanded]) != rank + len(indices):
                    raise ValueError('A within-rater control aliases the registered model')
            return matrix, knots
        op._Q = first + len(indices)
        op._FITS = {k:v+list(range(first,op._Q)) for k,v in original_fits.items()}
        op._build = build
    result = op.run(*values, B=draws, seed=39)
    result['decisions'] = {k:op.verdict(result,k,m=.03) for k in ('int_draws','band','inside')}
    return result, indices


def fixture():
    rng = np.random.default_rng(1149)
    rater = np.repeat(np.arange(40),16)
    order = np.tile(np.arange(16),40)
    intel = rng.normal(size=len(order)) + order / 8
    frame = pd.DataFrame(dict(iid=rater, pid=rng.integers(40,size=len(order)), dec=order/16,
        c_intel=intel, c_amb=rng.normal(size=len(order)), c_attr=rng.normal(size=len(order)),
        amb3_1=np.repeat(rng.normal(size=40),16)))
    controls = np.column_stack([order,rater+1,4*(rater+1)])
    ordinary, _ = band_fit(frame,controls[:,:0],30)
    adjusted, kept = band_fit(frame,controls,30)
    if ordinary['c_int']['est']<=.01 or kept!=[0] or abs(adjusted['c_int']['est'])>1e-6:
        raise ValueError('The order-only fixture failed')
    frame.dec += .2*intel
    recovered, _ = band_fit(frame,controls,30)
    np.testing.assert_allclose([recovered['c_int'][k] for k in ('est','lo_r','hi_r','lo_p','hi_p')],.2,atol=1e-5)
    return dict(order_only_removed=True, planted_signal_in_both_bootstraps=True, constant_columns_absorbed=True)


def design(unit):
    if unit != UNIT:
        raise ValueError(unit)
    dating.dating.verify_dictionary()
    expected = {OPERATOR:OPERATOR_HASH, dating.dating.archive():dating.original.PIN,
        OLD/'verify_SUMMARY.json':'6f926e9d7bddc92dd336d9a92dfb2071ee4644b9d37db96c8a36046eb4cc4cc5',
        OLD/'COMPLETE.json':'eb28be6ecd1f66a13f24fab52d74e5e5e2e66d2691a3bd2d65619d4d7b806c61',
        OLD/'LOCAL_REVIEW.json':'2cb5c5a8e888fc1064bd91f106f542cf24ba8fd68c8f28f908fd93ea084c79de'}
    return dict(source='Columbia keyed dating encounters and reviewed data key', cap=180,peak=1.5,
        operations=['execute'],requires=['TAUD-class'],expected=expected, inputs=[*expected, Path(__file__),
        Path(dating.__file__),Path(dating.dating.__file__),Path(dating.original.__file__),
        Path(reports.__file__),Path(__file__).with_name('week11_topup_audit_fit.py')],controls_fixture=fixture())


def run(unit,directory):
    if unit != UNIT:
        raise ValueError(unit)
    with ZipFile(dating.dating.archive()) as z, z.open('Speed Dating Data.csv') as stream:
        raw = pd.read_csv(stream,encoding='latin1',usecols=['iid','pid','dec','intel','amb','attr','amb3_1','round','order'])
    raw['count'] = raw.groupby('iid').iid.transform('size')
    base = dating.original.consensus(raw.dropna(subset=['iid','pid']))
    panel = base.loc[base.dec.isin([0,1]) & base.amb3_1.between(1,10)].dropna(subset=FIELDS)
    replay, _ = band_fit(panel,np.empty((len(panel),0)),2000)
    old = read(OLD/'verify_SUMMARY.json')['readings']
    for term,_,_ in load_operator()._TERMS:
        for stat in ('est','lo_r','hi_r','lo_p','hi_p'):
            np.testing.assert_allclose(replay[term][stat],old[term][stat],rtol=0,atol=1e-9)
    if (any(replay[k]!=old[k] for k in ('n_dates','n_partners','n_raters','B'))
            or any(v['verdict']!=old['decisions'][k]['verdict'] for k,v in replay['decisions'].items())):
        raise ValueError('Historical sample or verdict changed')
    panel = panel.loc[panel.order.gt(0) & panel.order.eq(panel.order.round()) & panel['round'].gt(0)]
    controls = panel[['order','count','round']].to_numpy(dtype=float,copy=True)
    controls[:,2] *= 4
    adjusted, kept = band_fit(panel,controls,2000)
    reading = 'gone' if adjusted['c_int']['clear']=='negative' else 'could not say'
    reports.summary(directory,unit,reading=reading,original=replay,adjusted=adjusted,
        included=[dating.CONTROLS[k] for k in kept],actual_duration_available=False)
