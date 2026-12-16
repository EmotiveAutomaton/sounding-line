"""Reapply the Columbia consensus-choice models with the recorded session controls.

DESIGN CHECK (2026-12-14). Lessons read: LESSONS sections 2, 3 and 5.
Under the null, a consensus slope induced by date order should fall to zero
when position is held fixed. Under the alternative a planted rating effect
should remain. Failure direction: including rater-constant exposure twice can
make an otherwise identifiable slope undefined. An order column identical to
the target makes that target unidentified. Verdict bands per arm, exhaustive:
both cluster intervals above zero, both below, crossing or disagreeing, or
unidentified. Missing actual elapsed duration leaves the full audit undecided.
"""
from pathlib import Path
from zipfile import ZipFile

import numpy as np
import pandas as pd

from runners.stage14.common import read
from . import week8_gat3 as original
from . import week11_topup_gat1 as dating

UNIT = 'TAUD-S15-W8-GAT3-DN-bind-fit'
SOURCE = 'Columbia Speed Dating Experiment, original keyed edition, models B and L'
OLD = dating.gear.ROOT.parent / 'drive-week8-20261127/GAT3-consensus-v2'
CONTROLS = ['date order', 'logged encounters per rater', 'nominal session minutes']


def pins(unit):
    if unit != UNIT:
        raise ValueError(unit)
    dating.verify_dictionary()
    return {
        dating.archive(): original.PIN,
        OLD / 'COMPLETE.json': '6d22b04a1527d88bf6217e158d95ebd115486bfdb17be5d447c4eb0bc2154884',
        OLD / 'verify_SUMMARY.json': 'efc63767f9b255b0788309109663bf51fb69564a32f0abf06f2987fd0a80028f',
        OLD / 'LOCAL_REVIEW.json': 'b6383bd7fdd237a107a4e0a4fd518f9105f452976466a0b53aebdb8c05447bc9',
        Path(original.__file__): '3434cc6897057c52ff7d9bedae867da92421688920f5ac5e6cd3e940d3ffd3a4',
        Path(dating.__file__): read(dating.gear.ROOT / 'TAUD-GAT1-bind-fit/LOCAL_REVIEW.json')['pins'][str(Path(dating.__file__))],
        dating.OLD / 'LOCAL_REVIEW.json': '301346e45815e95d7688723123291967949b40df9e6e7b4901ad0af910040425',
    }


def independent_controls(raters, controls):
    kept = []
    for i in range(controls.shape[1]):
        col = pd.Series(controls[:, i])
        within = col - col.groupby(np.asarray(raters)).transform('mean')
        if not np.any(within):
            continue
        candidate = np.column_stack([*kept, within])
        if np.linalg.matrix_rank(candidate) > len(kept):
            kept.append(within.to_numpy())
            yield i


def fixture():
    raters = np.repeat(np.arange(6), 6)
    position = np.tile(np.arange(6), 6)
    controls = np.column_stack((position, raters, 4*raters))
    keep = list(independent_controls(raters, controls))
    if keep != [0]:
        raise ValueError('Rater-constant controls must be absorbed')
    frame = pd.DataFrame(dict(iid=raters, pid=position, dec=(position % 2)))
    observed = np.column_stack((position % 2, position))
    result = original.analyze(frame, observed, ['signal','position'], draws=8, shuffles=4)
    if not np.allclose(result['point'], [1,0]):
        raise ValueError('Known choice and null order slopes changed')
    if 'status' not in original.analyze(frame, np.column_stack((position,position)), ['cue','position']):
        raise ValueError('A cue identical to order must be unidentified')
    return dict(known_choice_and_null_order=True, rater_constant_exposure=True, aliased_target_refused=True)


def verify_replay(got, expected):
    for key in ('terms','dates','partners','raters'):
        if got.get(key) != expected[key]:
            raise ValueError('Historical consensus sample or predictors changed')
    for key in ('point', 'null'):
        if not np.allclose(got[key], expected[key], rtol=0, atol=1e-10):
            raise ValueError('Historical estimates or shuffle draws changed')
    for cluster in ('rater','partner'):
        a,b = got['intervals'][cluster], expected['intervals'][cluster]
        if a['valid_draws'] != b['valid_draws'] or not np.allclose(a['intervals'], b['intervals'], rtol=0, atol=1e-10):
            raise ValueError('Historical cluster intervals changed')


def bind(unit, directory):
    if unit != UNIT:
        raise ValueError(unit)
    columns = ['iid','pid','wave','dec','like','order','round',*original.RATINGS]
    with ZipFile(dating.archive()) as z, z.open('Speed Dating Data.csv') as source:
        f = pd.read_csv(source, encoding='latin1', usecols=columns).apply(pd.to_numeric, errors='raise')
    # Count all logged encounters before applying the historical partner/rating exclusions.
    f['count'] = f.groupby('iid').iid.transform('size')
    frame = original.consensus(f.dropna(subset=['iid','pid']).reset_index(drop=True))
    controls = frame[['order','count','round']].to_numpy(dtype=float, copy=True)
    controls[:,2] *= 4
    controls_valid = np.isfinite(controls).all(axis=1) & (controls > 0).all(axis=1)
    historical = read(OLD / 'verify_SUMMARY.json')
    result = {}
    for model in ('B','L'):
        names = list(original.RATINGS)
        x = frame[['c_'+k for k in names]].to_numpy()
        if model == 'L':
            names.append('liking')
            x = np.column_stack((x,frame.like.where(frame.like.between(1,10))))
        replay = original.analyze(frame, x, names)
        verify_replay(replay, historical[model])
        valid = np.isfinite(x).all(axis=1) & frame.dec.isin([0,1]).to_numpy() & controls_valid
        subset = frame.loc[valid]
        repeated = subset.groupby('iid').iid.transform('size').to_numpy() >= 2
        xs, cov, subset = x[valid][repeated], controls[valid][repeated], subset.loc[repeated]
        kept = list(independent_controls(subset.iid, cov)) if len(subset) else []
        adjusted = original.analyze(subset, np.column_stack((xs, cov[:,kept])), names+[CONTROLS[i] for i in kept])
        for fitted in (replay, adjusted):
            if 'null' in fitted:
                draws = [draw for draw in fitted['null'] if draw is not None]
                fitted['valid_shuffles'] = len(draws)
                fitted['shuffle_95'] = np.quantile(draws, .95, axis=0).tolist() if len(draws)==200 else None
        result[model] = dict(original=replay, adjusted=adjusted, included=[CONTROLS[i] for i in kept],
                             eligible_with_controls=len(subset), eligible_original=replay['dates'])
    return dict(decision='could not say', cells=result)
