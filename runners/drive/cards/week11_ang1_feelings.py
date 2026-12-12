"""Compare the setting shares of the interaction feelings in diary 0057.

DESIGN CHECK (LESSONS 2, 3, 5). Shared study-day halves preserve the day.
Use the same person's bootstrap weight for both feelings even where item
support differs. Ranks and contrasts require interpretable variance shares.
"""
from pathlib import Path

import numpy as np
import pandas as pd

from runners.stage14.common import atomic, filehash, read
from . import week11_bindings as binding
from . import week11_bundle as bundle
from . import week11_interaction_table as inventory


UNIT = 'ANG1-feelings'
DIARY = '0057'
SEED = 42


def design():
    checked = inventory.design('RGE1-table-0057')
    return dict(inputs=[*checked['inputs'], Path(__file__), Path(inventory.__file__),
                        Path(binding.__file__), bundle.BASE/'ops/op_split.py'],
                expected=checked['expected'], operations=['execute'], peak=2.0, cap=24000,
                requires=['ANG1-bind', 'ANG1-0057'], source='OpenESM 0057 interaction feeling inventory')


def ratings(frame, meta, columns):
    if meta['chosen'] != 'type_interaction':
        raise ValueError('The reviewed activity field did not qualify')
    rated = frame.loc[frame.interaction.eq(1)].dropna(subset=['id', 'day', 'type_interaction'])
    if not rated.type_interaction.isin(binding.KIND).all() or not rated.day.mod(1).eq(0).all():
        raise ValueError('Unbound setting or nonintegral study day')
    for name in columns:
        observed = rated[name].dropna()
        valid = observed.between(0, 100) if name in inventory.SLIDERS else observed.isin(range(1, 7))
        if not valid.all():
            raise ValueError('Answer outside the codebook for '+name)
    rare = [int(k) for k, v in meta['type_codes'].items() if 50*v['rows'] < meta['rows']]
    kinds = rated.type_interaction.mask(rated.type_interaction.isin(rare), 0)
    people = pd.factorize(rated.id, sort=True)[0]
    names = [binding.KIND[k] if k else 'other' for k in sorted(kinds.unique())]
    return rated, people, kinds.to_numpy(int), rated.day.to_numpy(int) % 2, names


def paired_difference(operator, first, second, people, kinds, halves, draws, seed):
    """Keep each marginal item population. Align sufficient sums by the original person."""
    _, pid = np.unique(people, return_inverse=True)
    _, kid = np.unique(kinds, return_inverse=True)
    people_count, kind_count = len(np.unique(pid)), len(np.unique(kid))
    sums, supports = [], []
    for y in (first, second):
        good = np.isfinite(y)
        _, totals, used, _, _ = operator._fit_sums(
            y[good], pid[good], kid[good], halves[good], people_count, kind_count, 1)
        sums.append(totals)
        supports.append(used)
    union = supports[0] | supports[1]
    n = int(union.sum())
    support = dict(people=n, both=int((supports[0] & supports[1]).sum()))
    if min(int(s.sum()) for s in supports) < 100:
        return dict(support=support, difference=None)
    left, right = (s[union] for s in sums)
    rng = np.random.default_rng([seed, 0])
    weights = rng.multinomial(n, np.full(n, 1.0/n), size=draws)
    delta = operator._stats(left)[3][0] - operator._stats(right)[3][0]
    bootstrap = operator._stats(left, weights)[3] - operator._stats(right, weights)[3]
    return dict(support=support, difference=operator._ci(delta, bootstrap))


def interpretable(fit):
    total = fit['var_person_plus_setting'] or {}
    share = fit['setting_share'] or {}
    return total.get('lo') is not None and total['lo'] > 0 and share.get('lo') is not None


def fixture():
    op = bundle.operator('split')
    y, people, kinds, halves = op._toy(51, 160, 0.1, 1.0, T=26)
    same = paired_difference(op, y, y.copy(), people, kinds, halves, 80, SEED)
    assert same['difference'] == dict(est=0., lo=0., hi=0.)
    sparse = y.copy()
    sparse[people == people[0]] = np.nan
    paired = paired_difference(op, y, sparse, people, kinds, halves, 80, SEED)
    marginals = [op.run(item, people, kinds, halves, B=80, seed=SEED, n_shuffle=0)
                 for item in (y, sparse)]
    assert np.isclose(paired['difference']['est'],
                      marginals[0]['setting_share']['est'] - marginals[1]['setting_share']['est'])
    assert paired['support']['both'] < paired['support']['people']
    frame = pd.DataFrame(dict(id=[1,1,2], day=[1,2,2], interaction=[1,1,0],
                              type_interaction=[1,3,2], int_pleasure=[0.,100.,50.]))
    meta = dict(chosen='type_interaction', type_codes={'1':{'rows':1}, '3':{'rows':99}}, rows=100)
    _, _, k, half, _ = ratings(frame, meta, ['int_pleasure'])
    assert k.tolist()==[0,3] and half.tolist()==[1,0]
    return dict(identical_ratings_have_zero_interval=True, unequal_item_support_paired_by_person=True,
                original_slider_range_and_day_halves=True, rare_activities_pooled=True)


def run(directory):
    op = bundle.operator('split')
    names = inventory.feelings(DIARY)
    meta = read(bundle.gear.ROOT/'ANG1-bind/execute_SUMMARY.json')['diaries'][DIARY]
    fields = ['id','day','interaction','type_interaction',*names]
    frame, people, kinds, halves, labels = ratings(binding.get(DIARY, fields), meta, names)
    fits = {}
    for name in names:
        fits[name] = op.run(frame[name].to_numpy(float), people, kinds, halves, names=labels,
                            B=2000, n_shuffle=200, seed=SEED)
    baseline = read(bundle.gear.ROOT/'ANG1-0057/execute_SUMMARY.json')['fit']
    for key in ('counts','var_person_plus_setting','setting_share'):
        if fits['int_angry'][key] != baseline[key]:
            raise ValueError('The original anger comparison changed: '+key)
    pair_names = ('int_angry','int_sad')
    pair = paired_difference(op, *(frame[name].to_numpy(float) for name in pair_names),
                             people, kinds, halves, 2000, SEED)
    eligible = {k:v['setting_share']['est'] for k,v in fits.items() if interpretable(v)}
    rank = None
    if 'int_angry' in eligible:
        rank = 1 + sum(v > eligible['int_angry'] for v in eligible.values())
    if all(k in eligible for k in pair_names):
        if pair['difference'] is None or not np.isclose(pair['difference']['est'],
                eligible['int_angry']-eligible['int_sad']):
            raise ValueError('Paired estimate differs from the two marginal shares')
    else:
        pair['difference'] = None
    atomic(directory/'execute_SUMMARY.json', dict(unit=UNIT, fits=fits, paired=pair,
           rank=rank, eligible=len(eligible), sliders=inventory.SLIDERS))


def check(directory):
    path = directory/'execute_SUMMARY.json'
    data = read(path)
    if data['unit'] != UNIT or set(data['fits']) != set(inventory.feelings(DIARY)):
        raise ValueError('Incomplete interaction feeling inventory')
    return {path.name:filehash(path)}
