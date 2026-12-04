"""R56 research-only reruns of SPD2 and BND1. Store the study tables in the raw job area."""
from pathlib import Path
from zipfile import ZipFile

import numpy as np
import pandas as pd

from . import week8_gat3 as source, week9_r40 as common, week9_r40_dating as dating
from . import week9_spd4 as keyed
from .week9_local import checked as check
from .week9_local import summary

FIELDS = list(dict.fromkeys(dating.FIELDS['SPD2'] + ['gender', 'amb', 'attr', 'amb3_1']))


def design(unit):
    if unit != 'SPD3-research-only':
        raise ValueError('Unknown research-only unit')
    schema, archive, _ = source.source()
    band = common.local.bundle.operator('band')
    return common.design('R56 research only, original keyed Columbia release',
                         [schema, archive, Path(source.__file__), Path(dating.__file__), Path(keyed.__file__),
                          Path(band.__file__)], {archive: source.PIN}, 10000, 1.5,
                         requires=['SPD2-keyed', 'BND1-dating'], single=False)


def prepare(frame):
    f = source.consensus(frame.dropna(subset=['iid', 'pid']))
    # Lookup must include both sides of the original roster before dividing raters.
    groups = frame.groupby('iid')[['income', 'career_c', 'gender']]
    lookup = groups.first().where(groups.nunique() == 1)
    f['group'] = f.iid.map(lookup.gender)
    f['career'] = f.pid.map(lookup.career_c)
    income = f.pid.map(lookup.income)
    f['log_income'] = np.log(income.where(income > 0))
    return f.loc[f.dec.isin([0, 1])].copy()


def fixture():
    toy = pd.DataFrame(dict(iid=[1, 2, 3, 4], pid=[3, 4, 1, 2], gender=[0, 0, 1, 1],
                            income=[100, 300, 500, 700], career_c=[1, 2, 3, 4],
                            amb=5, intel=5, attr=5, amb3_1=5, dec=1))
    got = prepare(toy)
    assert np.allclose(np.exp(got.loc[got.group == 0, 'log_income']), [500, 700])
    return dict(full_partner_lookup_before_strata=True, research_only=True)


def run(unit, directory, mode):
    _, archive, receipt = source.source()
    with ZipFile(archive) as bundle:
        key = bundle.read(receipt['codebook_member']).decode('cp1252', errors='replace').casefold()
    # Preserve provider numeric strata without assigning a label by inference.
    raw = keyed.load(FIELDS)
    if 'gender' not in key:
        raise ValueError('Missing original stratum field definition')
    frame = prepare(raw)
    op = common.local.bundle.operator('band')
    results = {}
    for code in (0, 1):
        group = frame.loc[frame.group == code].copy()
        model = group.loc[group.career.between(1, 17)].dropna(subset=['c_intel', 'log_income']).copy()
        model[['log_income', 'c_intel']] = dating.standard(model, ['log_income', 'c_intel'])
        codes = pd.get_dummies(model.career.astype(int), prefix='career', drop_first=True, dtype=float)
        income = dating.fit(model.assign(y=model.dec).join(codes), ['log_income', 'c_intel', *codes.columns])
        cols = ['dec', 'iid', 'pid', 'c_intel', 'c_amb', 'c_attr', 'amb3_1']
        band_rows = group.loc[group.amb3_1.between(1, 10)].dropna(subset=cols)
        band = op.run(*(band_rows[k].to_numpy() for k in cols), seed=39)
        results[str(code)] = dict(income=income, band_counts={k:band[k] for k in ('n_dates','n_partners','n_raters')},
                                  band_terms={k:band[k] for k in ('above','below','dist','c_int','c_attr','amb_linear')},
                                  band={k:op.verdict(band,k,m=.03) for k in ('int_draws','band','inside')})
    summary(directory, mode, dict(source_rows=len(raw), people=raw.iid.nunique()),
            fixture(), dict(research_only=True, provider_strata=results))
