"""The open Round 42 meaning comparison on one seeded American Time Use Survey episode per respondent.
DESIGN CHECK (2026-12-10). Lessons read: LESSONS sections 2, 3 and 5. Gates, null/alternative/direction: Under the null a nonlinear response scale can produce an apparent product on raw points. Under the alternative the rank association increases with mastery on any monotone response scale. Failure direction: fitting a respondent's own activity score leaks their outcome, and choosing episodes by rating biases the contrast. Verdict bands per arm, exhaustive: a supported source-specific calibration permits the registered operator verdicts; otherwise report descriptive estimates or the cost hold.
"""
from pathlib import Path
import numpy as np
from runners.stage14.common import read,atomic,filehash
from . import week11_open_sources as src,week11_bundle as bundle
def design(unit):
    if unit!='MNP2-tus':raise ValueError(unit)
    d=src.tus.design('TUS1-product');d['inputs'] += [Path(src.__file__),Path(src.tus.__file__),bundle.BASE/'ops/op_thirds.py'];d.update(cap=28000,peak=4.,requires=['CAL4-MNP2-tus']);return d
def fixture():
    prior=src.tus.fixture();op=bundle.operator('thirds')
    x=op._simulate(np.random.default_rng(52),450,'product');a=op.run(*x,B=45,n_shuffle=0,seed=17,min_cell=11)
    assert a and a['tau_contrast']['est']>0
    return dict(crossfit=prior,planted_rank_contrast=True)
def run(unit,d,mode):
    if unit!='MNP2-tus' or mode!='execute':raise ValueError((unit,mode))
    cal=read(bundle.gear.ROOT/'CAL4-MNP2-tus/execute_SUMMARY.json')
    f,ix=src.tus_episodes();p=f.person.to_numpy()
    trained=src.tus.bundle.operator('product').crossfit_scores(f.y.to_numpy(),f.activity,f.group,p,seed=src.tus.SEED)
    y=f.WUMEANING.to_numpy()[ix];a=trained['a'][ix];b=trained['b'][ix]
    if len(y)!=cal['people'] or np.bincount(y.astype(int),minlength=7).tolist()!=cal['answer_counts']:raise ValueError('Calibration has a different episode sample')
    op=bundle.operator('thirds');fit=op.run(y,a,b,B=2000,n_shuffle=200,min_cell=11,y_max=6,seed=42,names=('episode meaning','activity score','company score'))
    if fit is None:
        atomic(d/'execute_SUMMARY.json',dict(unit=unit,people=len(y),decision='No supported cells.',fit=None));return
    reads={};raw={}
    for k in ('raw_lift_larger_high','raw_lift_against'):raw[k]=op.verdict(fit,k,m=0.)
    if 'margin_product' in cal:
        for k,m in [('product_like',cal['margin_product']),('sum_like',cal['margin_sum']),('against',cal['margin_product'])]:reads[k]=op.verdict(fit,k,m=m)
    atomic(d/'execute_SUMMARY.json',dict(unit=unit,people=len(y),fit=fit,operator_readings=reads,raw_descriptions=raw,decision='The calibrated false-positive and planted-recovery rates must be applied separately to each contrast before an empirical verdict. No new source is claimed.'))
def check(u,d):
    p=d/'execute_SUMMARY.json';assert read(p)['unit']==u
    return {p.name:filehash(p)}
