"""Independent verification of three registered Round 45 estimates.

DESIGN CHECK. LESSONS sections 2 to 5. The null of an unchanged estimator
predicts agreement at three decimals. Any rounded difference in either
direction fails reproduction. Reject mismatched samples and undefined fits.
Whole-person intervals are descriptive. No bundle operator is loaded.
"""
import gzip
import json
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.special import expit
from scipy.spatial.distance import cdist

from runners.stage14.common import read
from . import week12 as w, week12_inventory as inv
from .week11_r44_common import summary

ATLAS = 'S15-W7-ATL-DIARIES'
APPRAISAL = 'SL-IN1'
GALLERY = 'SL-PMAP-rhythm'
FILES = {ATLAS: ['0003_hawks_ts.tsv', '0003.json'],
         APPRAISAL: ['generation.parquet'],
         GALLERY: ['PROFILES.json.gz', 'ROSTER.json']}


def inputs(bound):
    key, leg, _, ref, pins, _, _ = bound
    if leg not in ('replay','halves','early') or ref.get('reading', 'kept') != 'kept':
        raise ValueError('Require a registered replay')
    out = []
    for name in FILES[key]:
        path, = [p for p in pins if p.name == name]
        out.append(path)
    if key == ATLAS and read(out[1])['sha256'] != pins[out[0]]:
        raise ValueError('Diary and codebook disagree')
    return out


def design(bound):
    from .week12_hard import LIST
    inputs(bound)
    key, _, fit, _, pins, public, review = bound
    if read(public)['aggregate']['decision'] != 'kept':
        raise ValueError('Prior required')
    return w.plan(fit['source'], pins, [LIST], 1200, 1.2,
                  [Path(__file__), Path(inv.__file__), public, review])


def weights(n, rng):
    yield np.ones(n)
    for _ in range(2000):
        yield np.bincount(rng.integers(n, size=n), minlength=n)


def occurrence(x, y, person, draws):
    # Fit on individual prompts. Center the between-person column for stability.
    avg = np.bincount(person, weights=x) / np.bincount(person)
    within = x - avg[person]
    z = np.column_stack((np.ones(len(x)), within, avg[person] - avg.mean()))
    if np.unique(person[within != 0]).size < 20:
        raise ValueError('Insufficient variation in stress')
    for counts in draws:
        mult = counts[person]
        b = np.zeros(3)
        for _ in range(60):
            p = expit(z @ b)
            info = (z.T * (mult * p * (1-p))) @ z
            if np.linalg.cond(info) > 1e12:
                raise ValueError('Singular occurrence fit')
            delta = np.linalg.solve(info, z.T @ (mult * (y-p)))
            b += delta
            if np.max(np.abs(delta)) < 1e-9:
                break
        else:
            raise ValueError('Nonconvergence')
        yield b[1] * np.sqrt(np.average(within**2, weights=mult))


def atlas(files, rng,side=None,early=False):
    from .week12_hard import half
    f = pd.read_csv(files[0], sep='\t', dtype=str, keep_default_na=False,
                    usecols=['id', 'argument_stress', 'irritated']+(['day'] if early else []))
    f = f.loc[~f.id.isin(['', 'NA'])].copy()
    cols = ['argument_stress', 'irritated']
    for col in cols:
        f[col] = pd.to_numeric(f[col].replace({'TRUE':'1','FALSE':'0','True':'1','False':'0',
                                               '':None,'NA':None,'nan':None,'NaN':None}))
    f = f.dropna()
    if early:
        f['day']=pd.to_numeric(f.day)
        if not f.day.mod(1).eq(0).all():
            raise ValueError('Incomplete argument day')
        day=f.groupby('id').day
        counts=day.transform('nunique')
        later=day.rank(method='dense')>(counts+1)//2
        f=f.loc[(counts>=2)&later.eq(side)]
    elif side is not None:
        f=f.loc[f.id.map(half).eq(side)]
    ids, keys = pd.factorize(f.id, sort=True)
    n = len(keys)
    return n, len(f), list(occurrence(f.argument_stress.to_numpy(float),
                 (f.irritated > 1).to_numpy(float), ids, weights(n, rng) if side is None else [np.ones(n)]))


def nearest(query, gallery):
    a, b = np.asarray(query, float), np.asarray(gallery, float)
    if a.shape != b.shape or a.ndim != 2 or len(a) < 2 or any(
            (~np.isfinite(x).any(axis=1)).any() for x in (a,b)):
        raise ValueError('Absent profile')
    use = np.isfinite(b).any(axis=0)
    a, b = a[:,use], b[:,use]
    m = np.nanmean(b, axis=0)
    b = np.where(np.isfinite(b), b, m)
    scale = b.std(axis=0)
    use = scale > 1e-12
    def normalize(x):
        return ((np.where(np.isfinite(x), x, m)-m)[:,use] / scale[use])
    dist = cdist(normalize(a), normalize(b), 'sqeuclidean')
    winners = np.isclose(dist, dist.min(axis=1)[:,None], rtol=1e-12, atol=1e-12)
    return np.diag(winners) / winners.sum(axis=1)


def gallery(files, rng,side=None,early=False):
    from .week12_hard import half
    with gzip.open(files[0], 'rt', encoding='utf8') as stream:
        profiles = json.load(stream)['profiles']
    roster = read(files[1])['writers']
    if side is not None:
        roster=[k for k in roster if half(k)==side]
    n = len(roster)
    if len(set(roster)) != n:
        raise ValueError('Duplicate writer')
    def match(channel):
        return nearest(*[[profiles[k][t][channel] for k in roster] for t in (0,1)])
    delta = match('rhythm') - match('lean')
    if side is not None:
        return n,None,[delta.mean()]
    return n, None, [np.average(delta, weights=v) for v in weights(n, rng)]


ITEMS = {
    'fear': '-goal_support predict_conseq urgency -self_control',
    'anger': 'other_responsblt other_control -goal_support urgency self_control',
    'sadness': '-goal_support -self_control -accept_conseq',
    'disgust': 'standards social_norms other_responsblt not_consider',
}
STYLE = ('suddenness familiarity predict_event goal_relevance chance_responsblt '
         'self_responsblt chance_control attention effort').split()


def standardize(v):
    x = np.asarray(v, float)
    s = x.std(axis=0, ddof=1)
    return (x-x.mean(axis=0)) / np.where(s>1e-12, s, 1.)


def partial(frame):
    panels = []
    for label, fields in ITEMS.items():
        g = frame.loc[frame.emotion.eq(label)].sort_values('text_id')
        signs = np.array([-1 if k.startswith('-') else 1 for k in fields.split()])
        scores = standardize(g[[k.lstrip('-') for k in fields.split()]])
        cov = np.column_stack((scores @ signs, g.unpleasantness, g.confidence,
                               g[STYLE].mean(axis=1), g.intensity))
        panels.append(pd.DataFrame(standardize(cov)).assign(writer=g.prolific_id.to_numpy(),
                                                            prompt=label))
    data = pd.concat(panels, ignore_index=True)
    x = np.column_stack((pd.get_dummies(data.prompt, dtype=float), data[[0,1,2,3]]))
    y = data[4].to_numpy()
    ids, keys = pd.factorize(data.writer, sort=True)
    if not np.isfinite(y).all() or np.linalg.matrix_rank(x) != 8:
        raise ValueError('Appraisal design')
    return x, y, ids, len(keys)


def slope(x, y, w):
    root = np.sqrt(w)
    coef, _, rank, _ = np.linalg.lstsq(x*root[:,None], y*root, rcond=None)
    if rank != x.shape[1]:
        raise ValueError('Indeterminate appraisal slope')
    return coef[4]


def appraisal(files, rng,side=None,early=False):
    from .week12_hard import half
    columns = set(STYLE + 'emotion text_id prolific_id intensity confidence unpleasantness'.split())
    columns.update(k.lstrip('-') for s in ITEMS.values() for k in s.split())
    f = pd.read_parquet(files[0], columns=sorted(columns))
    if f.text_id.duplicated().any() or f.prolific_id.isna().any():
        raise ValueError('Missing key or repeated report')
    if side is not None:
        f=f.loc[f.prolific_id.map(half)==side]
    x, y, ids, n = partial(f)
    if side is not None:
        return n,len(y),[slope(x,y,np.ones(len(y)))]
    return n, len(y), [slope(x, y, v[ids]) for v in weights(n, rng)]


def fixture():
    group = np.repeat(np.arange(24), 8)
    x = np.tile([0]*4 + [2]*4, 24) + group%3
    y = np.tile([1,0,0,0,1,1,1,0], 24)
    v = np.ones(24)
    assert np.isclose(next(occurrence(x, y, group, [v])), np.log(3))
    assert np.isclose(next(occurrence(x, 1-y, group, [v])), -np.log(3))
    assert np.allclose(nearest([[0],[1],[2]], [[0],[0],[2]]), [.5,1/3,1])
    assert np.allclose(nearest([[2],[1],[0]], [[0],[1],[2]]), [0,1,0])
    assert np.allclose(nearest([[1,None],[1,None]], [[1,0],[1,None]]), .5)
    rng = np.random.default_rng(440)
    columns = set(STYLE + ['unpleasantness','confidence'])
    columns.update(k.lstrip('-') for s in ITEMS.values() for k in s.split())
    f = pd.DataFrame(rng.normal(size=(160,len(columns))),columns=sorted(columns))
    f['emotion'] = np.repeat(list(ITEMS), 40)
    f['prolific_id'] = f.index%40
    f['text_id'] = f.index
    f['intensity'] = 0.
    f['intensity'] = partial(f)[0][:,4]
    a, b, _, n = partial(f)
    assert n == 40 and np.isclose(slope(a,b,np.ones(len(a))),1.)
    return dict(log_three=True, reversed_sign=True, ties=True, profile_slope=True)


NOTES = {
    ATLAS: ('OpenESM 0003, complete paired reports of argument stress and irritation.',
            'Fit a logistic regression of irritation above one on argument stress relative to the person’s mean and the mean itself. Scale the first slope by the within-person standard deviation.',
            'The ratings were simultaneous. This check cannot determine which came first.'),
    APPRAISAL: ('Crowd-enVENT writers who reported fear, anger, sadness or disgust.',
                'Standardize ratings within prompt. Predict intensity from the signed appraisal score, adjusting for prompt, unpleasantness, confidence and response style. Keep the original scales in each resample.',
                'Each writer rated both the situation and its intensity. A shared reporting habit can affect both.'),
    GALLERY: ('CoAuthor writers with both session profiles in the original gallery.',
              'Scale both halves by the second half. Match each first profile to its nearest second profile by squared distance, splitting ties equally. Subtract lean accuracy from rhythm accuracy. Keep the gallery fixed when drawing writers.',
              'Device and setting may help identify writers. The same profiles are used again.')
}


def run(bound, u, d, classify):
    key, leg, fit, ref, _, _, _ = bound
    sample, method, limit = NOTES[key]
    fun = {ATLAS:atlas, APPRAISAL:appraisal, GALLERY:gallery}[key]
    if leg!='replay':
        early=leg=='early'
        if early and key!=ATLAS:
            raise ValueError('No diary clock')
        unit='people' if key==ATLAS else 'writers'
        rows=[dict(label='Filed estimate',val=ref['estimate'],iv=ref['interval'],n=ref['people'],
                   unit=unit,obs=ref.get('observations',ref.get('reports')) or '')]
        labels=('Earlier days','Later days') if early else ('Person half zero','Person half one')
        for j,label in enumerate(labels):
            n,obs,values=fun(inputs(bound),None,j,early)
            if n<2 or len(values)!=1 or not np.isfinite(values).all():
                raise ValueError('Invalid subgroup')
            rows.append(dict(label=label,n=n,obs=obs or '',val=values[0],unit=unit))
        if early:
            if rows[1]['n']!=rows[2]['n']:
                raise ValueError('Unequal paired day support')
        elif sum(r['n'] for r in rows[1:])!=ref['people']:
            raise ValueError('Incomplete person split')
        kept=all(np.sign(r['val'])==np.sign(ref['estimate']) for r in rows[1:])
        basis=('Divide each person’s distinct report days in order. Require at least two days and keep the middle day in the earlier part.' if early else
               'Group by the first SHA-256 byte of the original person key. Refit within each group.')
        summary(d,u,source=fit['source'],sample=sample,method=method.split(' Keep ')[0],limit=limit,
                decision='sign kept' if kept else 'sign changed',basis=basis+' Compare only the sign.',quantities=rows)
        return
    n, count, values = fun(inputs(bound), np.random.default_rng(451218))
    if n != ref['people'] or count != ref.get('observations', ref.get('reports')):
        raise ValueError('Sample size differs from the original')
    if len(values) != 2001 or not np.isfinite(values).all():
        raise ValueError('Incomplete draws')
    sizes = dict(n=n, unit='people' if key==ATLAS else 'writers', obs=count or '')
    summary(d, u, source=fit['source'], sample=sample, method=method, limit=limit,
            decision='reproduces' if classify(values[0],ref['estimate'],False) else 'differs',
            basis='Agreement uses only the two point estimates rounded to three decimals. The new 95% interval resamples whole people 2,000 times.',
            quantities=[dict(label='Filed estimate',val=ref['estimate'],iv=ref['interval'],**sizes),
                        dict(label='Independent replay',val=values[0],iv=np.quantile(values[1:],[.025,.975]),**sizes)])
