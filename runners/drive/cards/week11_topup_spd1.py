"""Audit the difference between attraction and shared interests in initial choices.

DESIGN CHECK (2026-12-14). Lessons read: LESSONS sections 3–5.
Gates, null/alternative/direction: under the null, position explains the difference. The
within-rater contrast should vanish after conditioning on order. Under the
alternative, an independent planted preference survives. Ignoring position
can inflate the contrast. A one-category follow-up cannot discriminate outcomes.
Verdict bands per arm, exhaustive: a wholly reversed adjusted interval is
gone. A crossing interval or missing elapsed duration leaves the full audit
undecided. Report the adjusted direction and follow-up support separately.
"""
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
from zipfile import ZipFile

import numpy as np
import pandas as pd

from runners.stage14.common import filehash, read
from . import week11_topup_gat3 as controls, week9_spd1 as support

UNIT = 'TAUD-W9-SPD1-keyed-bind-fit'
SOURCE = 'Original keyed Columbia speed-dating release and codebook, class P'
ROOT = controls.dating.gear.REPO
BASE = controls.OLD.parent.parent/'drive-week9-20261129'
HASH = 'd7ca58a5e6e73f71c0709e66569c40a2d8cb522b9c1f938c89e152cbb8e0957e'
ARCHIVED = ROOT/'.agent-state/drive-20261209/week11/block-92/reviewed-code'/HASH/'week9_r40_dating.py'
FEATURES = ['attr','shar']


def historical():
    if filehash(ARCHIVED)!=HASH:
        raise ValueError('The registered dating fit changed')
    spec = spec_from_file_location(__package__+'._spd1_registered',ARCHIVED)
    module = module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def pins(unit):
    if unit!=UNIT:
        raise ValueError(unit)
    result = {ARCHIVED:HASH}
    for name, h in [('SPD1-keyed','6c8a802979b83b0d71482854ae772913743bbe7f028aebf33a31f401eda0ff73'),
                    ('SPD1-followup-support','7982d584a34c1167c910d3d27e392224271a945c46fda928f73ae45f766efda5')]:
        directory = BASE/name
        terminal = directory/'COMPLETE.json'
        if filehash(terminal)!=h:
            raise ValueError('SPD1 parent edition changed')
        c = read(terminal)
        result.update({terminal:h, directory/'LOCAL_REVIEW.json':c['review_sha256'],
                       directory/'verify_SUMMARY.json':c['results']['verify_SUMMARY.json']})
    reviewed = read(BASE/'SPD1-followup-support/LOCAL_REVIEW.json')['pins']
    result[controls.dating.archive()] = reviewed[str(controls.dating.archive())]
    result[Path(support.__file__)] = reviewed[str(Path(support.__file__))]
    for module in (controls,controls.dating):
        result[Path(module.__file__)] = filehash(Path(module.__file__))
    return result


def adjusted(op, panel, draws):
    complete = panel.dropna(subset=[*FEATURES,'y','order','count','round']).copy()
    complete = complete.loc[complete.order.gt(0) & complete.order.eq(complete.order.round()) & complete['round'].gt(0)]
    complete = complete.loc[complete.groupby('iid').iid.transform('size')>=2]
    columns = complete[['order','count','round']].to_numpy(dtype=float,copy=True)
    columns[:,2] *= 4
    selected = list(controls.independent_controls(complete.iid,columns))
    names = [controls.CONTROLS[k] for k in selected]
    for k,label in zip(selected,names):
        complete[label] = columns[:,k]
    return op.fit(complete,[*FEATURES,*names],draws=draws),names


def fixture():
    op = historical()
    rng = np.random.default_rng(432)
    position = np.tile(np.arange(1,17),40)
    frame = pd.DataFrame(dict(iid=np.repeat(np.arange(40),16),order=position,count=16,round=16,
                              attr=rng.normal(size=len(position))+position/8,shar=rng.normal(size=len(position))))
    for weight in (0.,1.):
        frame['y'] = position/10 + weight*frame.attr
        fit,cols = adjusted(op,frame,40)
        np.testing.assert_allclose(fit['first_minus_second']['estimate'],weight,atol=1e-10)
        if cols!=['date order']:
            raise ValueError('Rater constants must be absorbed')
    return dict(order_only_removed=True,independent_attraction_recovered=True)


def bind(unit,directory):
    if unit!=UNIT:
        raise ValueError(unit)
    op=historical()
    with ZipFile(controls.dating.archive()) as z, z.open('Speed Dating Data.csv') as stream:
        f=pd.read_csv(stream,usecols=[*op.FIELDS['SPD1'],'order','round'],encoding='latin1',dtype='string')
    f=f.apply(pd.to_numeric,errors='coerce').dropna(subset=['iid'])
    f['count']=f.groupby('iid').iid.transform('size')
    for k in FEATURES:
        f[k]=f[k].where(f[k].between(1,10))
    counts=support.followup_counts(f)
    if counts!=read(BASE/'SPD1-followup-support/verify_SUMMARY.json')['counts']:
        raise ValueError('The documented follow-up categories changed')
    panel=f.loc[f.dec.isin([0,1])].dropna(subset=FEATURES).copy()
    panel[FEATURES]=op.standard(panel,FEATURES)
    panel['y']=panel.dec
    actual=op.fit(panel,FEATURES)
    prior=read(BASE/'SPD1-keyed/verify_SUMMARY.json')['readings']['night']
    if actual!=prior:
        raise ValueError('Historical two-coefficient fit or whole-rater interval changed')
    fit,columns=adjusted(op,panel,2000)
    contrast=fit.get('first_minus_second',{})
    reading='gone' if contrast.get('hi',0)<0 else 'could not say'
    return dict(decision=reading,cells=dict(original=actual,adjusted=fit),included=columns,
                followup=counts,actual_duration_available=False)
