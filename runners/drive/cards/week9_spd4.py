"""Compare interest similarity, ambition distance and their interaction within rater."""
from pathlib import Path
from zipfile import ZipFile

import numpy as np
import pandas as pd

from . import week8_gat3 as source, week9_r40 as common, week9_r40_dating as dating
from .week9_local import checked as check
from .week9_local import summary

FIELDS = ['iid', 'pid', 'dec', 'int_corr', 'amb', 'amb3_1']


def design(unit):
    if unit != 'SPD4-compatibility':
        raise ValueError('Unknown compatibility unit')
    schema, archive, _ = source.source()
    band = common.local.bundle.operator('band')
    return common.design('Original keyed Columbia speed-dating release',
                         [schema, archive, Path(source.__file__), Path(dating.__file__), Path(band.__file__)],
                         {archive: source.PIN}, 6000, 1., requires=['SPD0-binding', 'BND1-dating'], single=False)


def load(fields):
    _, archive, rec = source.source()
    with ZipFile(archive) as bundle, bundle.open(rec['csv_member']) as stream:
        raw = pd.read_csv(stream, encoding='latin1', usecols=fields, dtype='string')
    if 'income' in raw:
        raw['income'] = raw.income.str.replace(',', '', regex=False)
    return raw.apply(pd.to_numeric, errors='coerce')


def panel(frame):
    frame = frame.dropna(subset=['iid', 'pid']).copy()
    frame['amb'] = frame.amb.where(frame.amb.between(1, 10))
    # Only ambition is used. Each other rater supplies one vote, including repeated encounters.
    frame['attr'] = frame['intel'] = np.nan
    frame = source.consensus(frame)
    good = frame.dec.isin([0, 1]) & frame.int_corr.between(-1, 1) & frame.amb3_1.between(1, 10)
    work = frame.loc[good].dropna(subset=['c_amb']).copy()
    if work.empty:
        return work.assign(gap=[], product=[], y=[])
    band = common.local.bundle.operator('band')
    partner = band._zscore_units(work.c_amb.to_numpy(float), work.pid.to_numpy())
    own = band._zscore_units(work.amb3_1.to_numpy(float), work.iid.to_numpy())
    work['gap'] = np.abs(partner - own)
    work['product'] = work.int_corr * work.gap
    work['y'] = work.dec
    return work


def fixture():
    rng = np.random.default_rng(40)
    i = np.repeat(np.arange(20), 8)
    x, gap = rng.normal(size=(2, len(i)))
    p = pd.DataFrame(dict(iid=i, interest=x, gap=gap, product=x*gap, y=i+.2*x-.4*gap+.3*x*gap))
    known = dating.fit(p, ['interest', 'gap', 'product'], draws=25)
    assert np.allclose([v['estimate'] for v in known['terms'].values()], [.2, -.4, .3])
    assert 'gender' not in FIELDS
    return dict(known_interaction=True, same_unit_standardization_as_BND1=True)


def run(unit, directory, mode):
    raw = load(FIELDS)
    work = panel(raw)
    result = dating.fit(work, ['int_corr', 'gap', 'product'])
    summary(directory, mode, dict(source_rows=len(raw), occasions=len(work), people=work.iid.nunique()),
            fixture(), dict(model=result))
