"""Audit the game’s bad-minus-good fading rate at its original first-play clocks.

DESIGN CHECK (LESSONS sections 3–5). Under no rate difference, joint positive
intervals should be rare in the three unplanted pf_accel worlds. Under planted
slower fading after losses the difference should be positive. Exchange ratings
within each player only. Moving ratings between players can lose scale ends.
Kept requires both original lower bounds above zero, both point differences
above their within-player 95th shuffle percentiles, and a one-sided 95% upper
false-positive rate at most .05 in each world. An original upper bound at or
below zero is gone. Unidentified or intermediate results are undecided.
"""
import importlib.util
from pathlib import Path

import numpy as np

from runners.stage14.common import atomic, filehash, now, read
from . import week11_topup_acc1_shuffle as player
from . import week11_topup_acc1_worlds as adapter

UNIT = 'TAUD-S15-W8-ADP1-R48'
OLD = player.OLD.with_name('ADP1-first-plays')
GENERATOR = adapter.BASE / 'block-89/calibration/pf_accel.py'
GENERATOR_HASH = '003cd5e88618ec08c88095bbdafc020b4c6f93ffc923840734e1f028a1c139d8'
PANELS = ('all_players', 'endpoint_sensitivity')
NULLS = ('A0', 'A0b', 'A3')


def source():
    if filehash(GENERATOR) != GENERATOR_HASH:
        raise ValueError('The registered ADP1 generator changed')
    spec = importlib.util.spec_from_file_location('round37_rate_worlds', GENERATOR)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def fixture():
    generator = source()
    generator.P = 32
    clock = np.tile(generator.RT + 1, (generator.P, 1))
    nulls = []
    for name, params in generator.WORLDS:
        expected = generator.simulate(np.random.default_rng(83), params)
        actual = adapter.generated(generator, np.random.default_rng(83), clock, params)
        for a, b in zip(actual, (*expected[:3], expected[-1]), strict=True):
            np.testing.assert_allclose(a, b, rtol=0, atol=2e-15)
        if params['theta'] == 0 and params['gp'] == params['gn']:
            nulls.append(name)
    if tuple(nulls) != NULLS:
        raise ValueError('A planted scenario entered the null calibration')
    return dict(generator_reproduced=6, equal_rate_nulls=nulls, operator=player.fixture())


def design(unit):
    if unit != UNIT:
        raise ValueError(unit)
    inputs = player.game.design('ADP1', 'ADP1-first-plays')['inputs']
    pins = read(OLD / 'LOCAL_REVIEW.json')['pins']
    expected = {p: pins[str(p)] for p in inputs}
    expected.update({
        GENERATOR: GENERATOR_HASH,
        OLD / 'COMPLETE.json': 'c8766c976eb5c7f1c9a093346b33339c241b1fdd4437b4c6f2df97c31a8c2e3f',
        OLD / 'verify_SUMMARY.json': 'f7a5e666a802115ff1c95bbf400de8691218b4f85e30377af23c56f5bf5e49cb',
        OLD / 'LOCAL_REVIEW.json': '3f654761b8772af86da0353f18283edbae2b16f9917a33c3f8d2a08ba94bb5f5',
    })
    return dict(source='Great Brain Experiment first plays and Round 37 pf_accel',
                peak=3.5, cap=7200, operations=['execute'], requires=['TAUD-class'],
                inputs=[*expected, Path(__file__), Path(player.__file__), Path(adapter.__file__),
                        Path(adapter.reports.__file__), Path(__file__).with_name('week11_topup_audit_fit.py')],
                expected=expected, calibration_fixture=fixture())


def paired_fits(plays):
    result = player.game.study(plays, 'ADP1')
    return [result['panels'][panel]['values'][0] for panel in PANELS]


def collect(directory, review, label, count, draw_fit):
    path = directory / (label + '_draws.json')
    saved = read(path) if path.is_file() else dict(label=label, review=review, draws=[])
    if saved['label'] != label or saved['review'] != review or len(saved['draws']) > count:
        raise ValueError('Draw journal belongs to a different review')
    for draw in range(len(saved['draws']), count):
        saved['draws'].append(draw_fit(draw))
        atomic(path, saved)
        atomic(directory / 'CONTROL_PROGRESS.json', dict(at=now(), phase=label, completed=draw+1, requested=count))
    return saved['draws']


def run(unit, directory):
    if unit != UNIT:
        raise ValueError(unit)
    with np.load(player.game.SRC / 'task.npz', allow_pickle=False) as data:
        plays = data['first']
    original = read(OLD / 'verify_SUMMARY.json')
    player.check_replay(player.game.study(plays, 'ADP1'), original)
    ratings, clock = player.game.clock(plays)
    mask = np.isfinite(plays[:, :, 9])
    review = filehash(directory / 'LOCAL_REVIEW.json')

    def permuted(draw):
        plays[:, :, 9][mask] = player.shuffle(ratings, draw).ravel()
        return paired_fits(plays)

    draws = collect(directory, review, 'shuffle', 200, permuted)
    panels = {}
    for j, name in enumerate(PANELS):
        observed = original['panels'][name]
        values = [d[j]['estimate'] for d in draws if 'estimate' in d[j]]
        panels[name] = dict(people=observed['test'], original=observed['values'][0],
                            valid=len(values), shuffle95=float(np.quantile(values, .95)) if values else None)
    del plays, mask
    generator = source()
    worlds = {}
    for idx, label in enumerate(NULLS):
        params = dict(generator.WORLDS)[label]

        def simulated(draw):
            rng = np.random.default_rng([43, 49, idx, draw])
            return paired_fits(adapter.game_table(generator, rng, clock, params))

        draws = collect(directory, review, label, 100, simulated)
        valid = [d for d in draws if all('lower' in fit for fit in d)]
        count = sum(all(fit['lower'] > 0 for fit in d) for d in valid)
        worlds[label] = dict(valid=len(valid), joint_positive=count,
                             upper95=adapter.upper95(count, len(valid)) if valid else None)
    decision = 'could not say'
    if all(v['valid'] == 200 for v in panels.values()) and all(v['valid'] == 100 for v in worlds.values()):
        if any(v['original']['upper'] <= 0 for v in panels.values()):
            decision = 'gone'
        elif (all(v['original']['lower'] > 0 and v['original']['estimate'] > v['shuffle95'] for v in panels.values())
              and all(v['upper95'] <= .05 for v in worlds.values())):
            decision = 'kept'
    adapter.reports.summary(directory, unit, reading=decision, people=len(clock), panels=panels, worlds=worlds,
                            local_files={p.name: filehash(p) for p in directory.glob('*_draws.json')})
