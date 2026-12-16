"""Round 44 diary projections and constructed checks for trait keys and partner ranks."""
from pathlib import Path
import numpy as np
import pandas as pd
from runners.stage14.common import read, filehash
from . import week11_topup_diary as diary, week11_income_gear as gear

SOURCE = diary.SOURCE
RANK = {'work': {1:'above', 3:'level', 2:'below', 4:'below'},
        'home': {8:'above', 9:'level', 7:'below'}}
REVERSED = {4, 5, 6, 7, 8, 13, 14, 15}
FACETS = gear.ROOT/'T23-facets-bind/local-facets.tsv'


def pins(unit):
    assert RANK['work'][4] == 'below' and RANK['home'][8] == 'above'
    assert set(RANK['work']).isdisjoint(RANK['home'])
    assert score_adjectives(pd.DataFrame({f'ialneuro_{j}':[1 if j in REVERSED else 5]
                                         for j in range(1,17)})).iat[0] == 5
    original = {'U11-bind':'T23-facets-bind','U11-bind-0056':'T81-bind-0056','U21-bind':'T21-bind'}
    result = diary.pins(original[unit])
    result[Path(diary.__file__)] = filehash(Path(diary.__file__))
    if unit == 'U11-bind':
        result[FACETS] = read(FACETS.parent/'COMPLETE.json')['results'][FACETS.name]
    return result


def score_adjectives(frame):
    items = []
    for j in range(1,17):
        x = frame[f'ialneuro_{j}']
        if not x.dropna().isin(range(1,6)).all():
            raise ValueError('Unbound Neuroticism response')
        items.append(6-x if j in REVERSED else x)
    return pd.concat(items, axis=1).mean(axis=1, skipna=False)


def scores(k):
    cols = diary.traits.BASELINE if k == '0057' else [f'ialneuro_{n}' for n in range(1,17)]
    base = pd.read_csv(diary.static(k),sep='\t',dtype={'id':str},usecols=['id',*cols]).set_index('id')
    if not base.index.is_unique or base.index.hasnans:
        raise ValueError('Ambiguous baseline')
    if k == '0056':
        return score_adjectives(base).to_frame('Neuroticism')
    old = pd.read_csv(FACETS,sep='\t',dtype={'id':str}).set_index('id')
    if set(old.index) != set(base.index):
        raise ValueError('Different facet roster')
    for name, pair in diary.FACETS.items():
        first, second = [base['bfi2s_'+str(abs(j))] for j in pair]
        value = ((6-first if pair[0]<0 else first) + (6-second if pair[1]<0 else second))/2
        np.testing.assert_allclose(value,old.loc[base.index,name],equal_nan=True)
    return diary.traits.traits(base)


def interactions(k):
    cols = diary.fields(k,diary.FEELINGS + diary.FEATURES + ['int_pleasure'])
    f = diary.interactions(k,cols)
    if k == '0057':
        f['pleasure6'] = np.floor(f.int_pleasure/20)+1
    return f


def traits(k):
    f = interactions(k)
    values = scores(k)
    used = values.loc[values.index.isin(f.id)]
    scales = {}
    for name, v in used.items():
        scales[name] = dict(complete=int(values[name].count()), with_interaction=int(v.count()),
                            mean=float(v.mean()), sample_sd=float(v.std()))
    outcomes = {}
    for name in diary.fields(k,diary.FEELINGS) + (['pleasure6'] if k=='0057' else []):
        y = f[name].dropna()
        counts = y.value_counts().reindex(range(1,7),fill_value=0)
        outcomes[name] = dict(n=len(y), share=(counts/len(y)).tolist(),
                              shape='pile' if y.eq(1).mean()>.5 else 'open')
    return dict(decision='Scores keyed on complete items. Standardize within each interaction roster.',
                cells=dict(traits=scales, outcomes=outcomes, people=int(f.id.nunique()), rows=len(f),
                           links=used.corr().to_dict(), facet_match=3 if k=='0057' else 0))


def ranked(k):
    cols = [*diary.PARTNERS, 'status_criticised','int_angry','int_ashamed','int_sad']
    # Partner selection does not require a prompt number.
    raw = diary.previous.get(k,['id','interaction',*cols])
    f = raw[raw.interaction.eq(1)].copy()
    f['partner'] = f[diary.PARTNERS].bfill(axis=1).iloc[:,0]
    if not f.partner.dropna().isin(diary.previous.PARTNER).all():
        raise ValueError('Unbound partner')
    return f


def roles(k):
    f = ranked(k)
    result = {}
    for setting, mapping in RANK.items():
        rank = f.partner.map(mapping)
        cells = {}
        for level in ('above','level','below'):
            a = f[rank.eq(level) & f.status_criticised.gt(1)]
            floors = {name:float(a[name].dropna().eq(1).mean()) if a[name].count() else None
                      for name in ('int_angry','int_ashamed','int_sad')}
            cells[level] = dict(rows=len(a),people=int(a.id.nunique()), floors=floors)
        groups = f[rank.isin(['above','level']) & f.status_criticised.gt(1)].groupby('id')
        cells['both'] = int(groups.partner.apply(lambda x:x.map(mapping).nunique()).eq(2).sum())
        result[setting] = cells
    return result


def bind(unit, directory):
    if unit == 'U21-bind':
        return dict(decision='First listed partner, separate work and home ranks.',
                    cells={k:roles(k) for k in ('0057','0056')})
    return traits('0056' if unit.endswith('0056') else '0057')
