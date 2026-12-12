"""MNP2 on the Rochester Adult Longitudinal Study, OSF export v1.

DESIGN CHECK (LESSONS sections 2, 3 and 5). Before opening scores, choose 2002,
the first of two waves on the same people. Each person contributes once. A
scale bend can change a raw lift. The registered comparison uses the difference
between two within-third rank correlations. The published panel simulation
uses a different scale and sample. Report this source's comparisons with their
own denominators, shuffles and limits. A failed fit gives a support count.
"""
from pathlib import Path

import numpy as np
import pandas as pd

from runners.stage14.common import atomic, filehash, read
from . import week11_bundle as bundle

UNIT = 'MNP2-rochester'
SCORES = ('Purplife_1POMP', 'Envtmas_1POMP', 'LGS1_TOT')
ORIGINAL = 'raw/RALSWBLGSitems.csv'
SCRIPT = 'documentation/1. build for RALS generativity & well-being with POMP item level.R'
SOURCE_PINS = {
    ORIGINAL: '07d564d2039b7776efe0c9b59785728e649d404a25407bd4de364778cef1203e',
    SCRIPT: '540391ce650825ea6ab23dc293b5e95b9c7159442a50b203dfd0cdcabe2d9cc8',
    'SOURCE.json': 'bab11f710f87bca58a470f8cf4cc742141d52b5a439d5d4a864c627d5e515867',
    'SCHEMA.json': '04e1827ba870d9e52376be01ba7aa4f6bcba2e6ff364d14444727043811da4f2',
    'MANIFEST.json': '0ab5cf2d1730e0c11c5f7d1a163b32a191e47038ae053b07af03ea321c8932b7',
    'REPORTING_R48.md': '13db950ad5977de969f8e7e873e57ee8e4a1bf30af9b10ed7b55be7ab10fc6c9',
}
MARGINS = {'product_like': .10, 'sum_like': .15, 'against': .10,
           'raw_lift_larger_high': 0., 'raw_lift_against': 0.}


def source():
    root = Path(read(bundle.gear.REPO / '.agent-state/data_collection_root.json')['root'])
    return root / 'open/rals-generativity-wellbeing'


def design():
    folder = source()
    receipt = folder.parents[1] / '_handoffs/repo-requests/DC-20261209-R42/02-rochester/EVIDENCE.json'
    evidence = read(receipt)
    terms = evidence['term_disposition']
    if (evidence['person_key'] != 'ID' or
            {f['year_2002'] for f in evidence['field_bindings']} != set(SCORES) or
            evidence['scale_units']['nominal_range'] != [0, 1] or
            evidence['missing_codes']['stored'] != 'NA' or
            terms['r48_class'] != 'P' or terms['provider_reporting_bar'] != 'none found'):
        raise ValueError('Rochester source receipt differs from the registered first-wave design')
    operator = bundle.BASE / 'ops/op_thirds.py'
    pins = {folder / name: digest for name, digest in SOURCE_PINS.items()}
    pins[receipt] = '4e67396c7049d927857ca25b58279052757c8437c7ae1af4c39bebc4abda8e5c'
    pins[operator] = bundle.materialize()[operator]
    return dict(source='Rochester Adult Longitudinal Study, OSF v1. Three released 2002 scores, one record per person. Local tests only.',
                inputs=[*pins, Path(__file__), Path(bundle.__file__)], expected=pins,
                operations=['execute'], requires=[], peak=1.0, cap=5000)


def complete_scores(frame):
    keys = frame['ID']
    if keys.isin(['', 'NA']).any() or keys.isna().any() or keys.duplicated().any():
        raise ValueError('Missing or repeated ID in the original wide export')
    numeric = frame.loc[:, list(SCORES)].replace('NA', np.nan).apply(pd.to_numeric, errors='raise')
    # pandas also treats an empty string as NaN during conversion. Only NA is documented.
    if not numeric.isna().equals(frame.loc[:, list(SCORES)].eq('NA')):
        raise ValueError('Unexpected missing code in a registered Rochester field')
    for name in SCORES:
        if not numeric[name].dropna().between(0, 1).all():
            raise ValueError('Original Rochester score exceeds its documented range')
    return numeric


def fixture():
    toy = pd.DataFrame([['a','0','1','0.5'], ['b','NA','0.1','1']], columns=['ID', *SCORES])
    checked = complete_scores(toy)
    assert len(checked.dropna()) == 1 and checked.iloc[0, 0] == 0
    for column, value in [('ID','a'), (SCORES[0],''), (SCORES[0],'-9'), (SCORES[1],'1.1')]:
        bad = toy.copy()
        bad.loc[1, column] = value
        try:
            complete_scores(bad)
        except ValueError:
            continue
        raise AssertionError('Invalid key or score passed the Rochester fixture')
    op = bundle.operator('thirds')
    y, a, b = op._simulate(np.random.default_rng(52), 450, 'product')
    scaled = (y-y.min()) / (y.max()-y.min())
    first = op.run(scaled, a, b, B=45, n_shuffle=0, seed=17, min_cell=11, y_max=1.)
    curved = op.run(scaled**2, a, b, B=45, n_shuffle=0, seed=17, min_cell=11, y_max=1.)
    assert first['tau_contrast']['est'] > 0 and first['tau_contrast'] == curved['tau_contrast']
    return dict(first_wave_only=True, valid_zero_preserved=True, missing_and_duplicate_checks=True,
                planted_positive_rank_contrast=True, strictly_increasing_scale_invariance=True)


def run(directory):
    frame = pd.read_csv(source() / ORIGINAL, usecols=['ID', *SCORES], dtype=str, keep_default_na=False)
    scores = complete_scores(frame)
    n = len(scores.dropna())
    result = dict(unit=UNIT, year=2002, people=len(scores), complete=n,
                  missing_by_field={name:int(scores[name].isna().sum()) for name in SCORES},
                  excluded_incomplete=len(scores)-n, fit=None, readings={})
    if n >= 3:
        op = bundle.operator('thirds')
        fit = op.run(*(scores[name].to_numpy() for name in SCORES), B=2000, n_shuffle=200, seed=42,
                     min_cell=11, y_max=1., names=('purpose', 'environmental mastery', 'generativity'))
        result['fit'] = fit
        result['readings'] = {k:op.verdict(fit, k, m=m) for k,m in MARGINS.items()}
    atomic(directory / 'execute_SUMMARY.json', result)


def check(directory):
    path = directory / 'execute_SUMMARY.json'
    result = read(path)
    assert result['unit'] == UNIT and result['year'] == 2002
    assert result['people'] == result['complete'] + result['excluded_incomplete']
    if result['fit'] is not None:
        counts = result['fit']['counts']
        assert counts['n'] == result['complete'] and counts['n_dropped'] == result['excluded_incomplete']
        assert counts['n_shuffle'] == 200 and counts['B'] == 2000 and counts['min_cell'] == 11
        assert set(result['readings']) == set(MARGINS)
    return {path.name:filehash(path)}
