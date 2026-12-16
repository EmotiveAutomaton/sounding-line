"""First-play acceleration audit, the registered 200 within-player shuffles.

DESIGN CHECK (2026-12-14). Lessons read: LESSONS sections 2, 3 and 5.
Under the null the original slope should be ordinary among shuffled slopes.
Under the alternative the positive slope should exceed its shuffled upper tail.
Failure direction: mixing ratings across players can inflate evidence by losing
scale endpoints or personal rating frequencies. Keep each player's trials,
rating clock, 12 values, and assigned development or test membership intact.
Verdict bands per arm, exhaustive: above the shuffle threshold, at or below it,
or undefined. This control alone cannot close the ACC1 audit. The matched
no-acceleration simulations from the earlier packet are a separate component.
"""
from pathlib import Path

import numpy as np

from runners.stage14.common import atomic, filehash, freeze, now, read
from . import week8_game as game
from . import week11_income_gear as gear

UNIT = 'TAUD-S15-W8-ACC1-R48-bind-shuffles'
SOURCE = 'Rutledge et al., first plays from the verified Great Brain Experiment source'
OLD = gear.ROOT.parent / 'drive-week8-20261127/ACC1-first-plays'
SEED = 2026121401


def pins(unit):
    if unit != UNIT:
        raise ValueError(unit)
    old = read(OLD / 'LOCAL_REVIEW.json')['pins']
    needed = [game.SRC / name for name in ('task.npz','VERIFIED.json','SOURCE.json')]
    needed.extend((Path(game.__file__), Path(game.md.__file__), gear.REPO / 'docs/design/stage-15/week8/ACC1_ADP1.md'))
    return {**{p: old[str(p)] for p in needed},
            OLD / 'LOCAL_REVIEW.json':'e2a0f7d397dac24f5a822cffd33298b2e52c0f63ced0caaca9803f065ae66f7a',
            OLD / 'COMPLETE.json':'90c185f9afd09544b2db124833ce2103a61bdbf427f42719db745102a0062166',
            OLD / 'verify_SUMMARY.json':'d715ca186b30e219a4521a2ab16048031af3768f932685ff396372dc79dd21ba'}


def shuffle(ratings, draw):
    rng = np.random.default_rng([SEED, draw])
    return rng.permuted(ratings, axis=1)


def fixture():
    x = np.arange(6*12).reshape(6,12)
    copied = shuffle(x, 7)
    if not np.array_equal(np.sort(copied, axis=1), x) or not np.array_equal(copied, shuffle(x, 7)):
        raise ValueError('Whole-player multiset or restart mismatch')
    if np.array_equal(copied, shuffle(x, 8)) or len(set(map(tuple,copied % 12))) < 2:
        raise ValueError('Players or draws share a permutation')
    return dict(operator=game.fixture(), own_ratings=True, independent_players=True, replayable_draw=True)


def three_fits(result):
    return [*result['panels']['all_players']['values'], *result['panels']['endpoint_sensitivity']['values']]


def check_replay(actual, baseline):
    if {k:v for k,v in actual.items() if k!='panels'} != {k:v for k,v in baseline.items() if k!='panels'}:
        raise ValueError('Historical game roster or split changed')
    for key, panel in baseline['panels'].items():
        got = actual['panels'][key]
        if any(got[k]!=panel[k] for k in ('train','test','development_rates')):
            raise ValueError('Historical rate selection or endpoint exclusions changed')
    for got, expected in zip(three_fits(actual), three_fits(baseline), strict=True):
        if got.keys()!=expected.keys() or any(not np.isclose(got[k],expected[k],rtol=0,atol=1e-10) for k in expected):
            raise ValueError('Historical held-out point or player interval changed')


def bind(unit, directory):
    if unit != UNIT:
        raise ValueError(unit)
    with np.load(game.SRC/'task.npz',allow_pickle=False) as src:
        plays = src['first']
    original = read(OLD/'verify_SUMMARY.json')
    check_replay(game.study(plays,'ACC1'), original)
    source_reviews = filehash(directory/'LOCAL_REVIEW.json')
    mask = np.isfinite(plays[:,:,9])
    ratings, _ = game.clock(plays)
    history = []
    for draw in range(200):
        path = directory / f'shuffle-{draw:03d}.json'
        if not path.is_file():
            plays[:,:,9][mask] = shuffle(ratings, draw).ravel()
            fits = game.study(plays,'ACC1')
            if any(fits['panels'][p][k]!=original['panels'][p][k] for p in original['panels'] for k in ('train','test')):
                raise ValueError('Shuffling changed the held-out or endpoint roster')
            freeze(path,dict(draw=draw, review=source_reviews, values=three_fits(fits)))
        saved=read(path)
        if saved['draw']!=draw or saved['review']!=source_reviews or len(saved['values'])!=3:
            raise ValueError('Wrong checkpoint provenance')
        history.append(saved['values'])
        atomic(directory/'SHUFFLE_PROGRESS.json',dict(at=now(),completed=draw+1,requested=200))
    cells={}
    for j,(key,observed) in enumerate(zip(('common','two_rates','endpoint'),three_fits(original),strict=True)):
        valid=[row[j] for row in history if 'estimate' in row[j]]
        values=[row['estimate'] for row in valid]
        cells[key]=dict(original=observed,valid=len(valid),
                        shuffle_95=float(np.quantile(values,.95)) if len(valid)==200 else None,
                        reached=sum(v>=observed['estimate'] for v in values),
                        positive_intervals=sum(row['lower']>0 for row in valid))
    return dict(decision='shuffle component complete; source-sized made worlds outstanding',cells=cells,
                participants=len(plays),draws=200,local_files={p.name:filehash(p) for p in directory.glob('shuffle-*.json')})
