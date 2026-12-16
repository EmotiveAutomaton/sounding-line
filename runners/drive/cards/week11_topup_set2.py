"""Audit personal game slopes at the original rating, attempt and player counts.

DESIGN CHECK (2026-12-14). Lessons read: LESSONS sections 3–5.
Gates, null/alternative/direction: under the null, identical personal slopes
should rarely beat group slopes on unseen choices. Under the alternative a
stable personal response improves held-out ratings. Counting a person's
stable level as a slope can falsely favor the personal fit. Both sides
therefore use the same fitted training-half level. A synthetic response
that sees a future reward would also inflate recovery.
Verdict bands per arm, exhaustive: use the signed original interval and
the exact false-call bounds specified below. The Round 39 game generator has one signed
surprise and no person-specific settings under NONE. Put its common response
on the recorded reward histories and rating clocks, with the original noise,
play offset, scale ends and arbitrary responses. Keep the original half and
predictors in all nine fits. The three-term fit has two additional covariates
whose effects the made game cannot plant. Its control is a sensitivity check.
For each of the nine held-out slope estimates require the original positive
decision and an upper one-sided 95% false-positive bound <= .05 in both the
200 within-player shuffles and 100 made populations (>=190 and >=95 valid).
A wholly negative original is gone. Otherwise the reading is unresolved.
The repeat-player surprise model is primary. Other panels stay separate.
"""
from collections import Counter
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path

import numpy as np
from scipy.stats import binomtest

from runners.stage14.common import atomic, filehash, read
from . import week9_set2 as old, week11_topup_worlds as reports

UNIT = 'TAUD-W9-SET2-phone-recovered-FM'
BASE = old.local.bundle.gear.ROOT
ORIGINAL = BASE / old.PARENT
SHUFFLE = BASE / old.null.UNIT
SIM = old.local.bundle.BASE / 'pf_slopes.py'
OPFILES = ('op_settings_model.py', 'op_person_slopes.py')
SEED = 43192


def generator():
    spec = spec_from_file_location('week11_set2_slopes_world', SIM)
    model = module_from_spec(spec)
    spec.loader.exec_module(model)
    for module, name in zip((model.sm, model.ops), OPFILES):
        if Path(module.__file__).resolve() != SIM.parent/'ops'/name:
            raise ValueError('Unexpected Round 39 operator')
    return model


def drive(model, shocks, clocks):
    carried = model.carry_all(shocks[:, :, None], model.RB, model.RG)[:, :, 0]
    return np.take_along_axis(np.pad(carried, ((0, 0), (1, 0))), clocks, axis=1)


def ratings(model, carried, rng, dial=None):
    med = model.MED['GAME']
    slope = med['dial'] if dial is None else np.asarray(dial)[:, None]
    offset = 5.0 * rng.standard_normal((len(carried), 1))
    latent = med['base'] + slope * carried + offset
    latent += model.CAL['GAME']['noise_sd'] * rng.standard_normal(carried.shape)
    return model.sm.rate(latent, 0., 100., 1., .02, rng)


def fixture():
    m = generator()
    rng = np.random.default_rng(98)
    shocks = rng.normal(size=(60, 12))
    clock = np.tile(np.arange(1, 13), (60, 1))
    carried = drive(m, shocks, clock)
    np.testing.assert_allclose(carried[0], m.sm.carry(shocks[0, :, None], m.RB, m.RG)[:, 0])
    assert not drive(m, shocks, np.zeros((60, 1), int)).any()
    for dial in (np.full(60, 10.), np.tile([2., 18.], 30)):
        a, b = (np.random.default_rng(91) for _ in range(2))
        offset = np.broadcast_to(5*b.standard_normal((60, 1)), shocks.shape)
        people = dict(base=np.full(60, 50.), dial=dial, shares=np.ones((60, 1)),
                      rho_bad=np.full(60, m.RB), rho_good=np.full(60, m.RG))
        expected, _ = m.simulate_fast(people, shocks[:, :, None], m.CAL['GAME']['noise_sd'],
                                      (0., 100., 1.), b, offset=offset, p_out=.02)
        np.testing.assert_array_equal(ratings(m, carried, a, dial), expected)
    return dict(original_generator_equal=True, null_and_planted_dials=True, first_rating_has_no_reward=True)


def design(unit):
    if unit != UNIT:
        raise ValueError(unit)
    pins = {}
    for directory, digest in ((ORIGINAL, '0adff21d85058e73c4fca3e8e650e2e016734836ad5a68d9395ec05c53782fe7'),
                              (SHUFFLE, 'be8e6f26989abafc404f0a0da8d1997bab67714262a02a5506af4ef75ff2ee47')):
        terminal = directory/'COMPLETE.json'
        if filehash(terminal) != digest:
            raise ValueError('Historical terminal changed')
        data = read(terminal)
        review = directory/'LOCAL_REVIEW.json'
        pins.update({terminal:digest, review:data['review_sha256'],
                     directory/'execute_SUMMARY.json':data['results']['execute_SUMMARY.json']})
        if filehash(review) != pins[review]:
            raise ValueError('Historical review changed')
    evidence = read(SHUFFLE/'LOCAL_REVIEW.json')['pins']
    for name, checksum in evidence.items():
        path = Path(name)
        if (path.suffix=='.py' and (path.parent==Path(old.__file__).parent or path==SIM or path.name in OPFILES)
                or path in (old.science.game.SRC/'task.npz',old.science.game.SRC/'SOURCE.json',old.science.RATE)):
            pins[path] = checksum
    if not {SIM, old.science.game.SRC/'task.npz',old.science.RATE,
            *(SIM.parent/'ops'/name for name in OPFILES)} <= pins.keys():
        raise ValueError('Historical source closure is incomplete')
    return dict(source='Rutledge repeat-play game and Round 39 common-surprise world, class P',
                operations=['execute'], cap=21000, peak=4.5, requires=['TAUD-class'], expected=pins,
                inputs=[*pins, Path(__file__),Path(reports.__file__),Path(__file__).with_name('week11_topup_audit_fit.py')],
                fixture_result=fixture())


def frequency(counts, total):
    if sum(counts.values()) != total or set(counts)-{'met','missed','undecided','void'}:
        raise ValueError('Incomplete control')
    n = total-counts.get('void', 0)
    k = counts.get('met', 0)
    upper = binomtest(k,n,alternative='less').proportion_ci(.95).high if n else None
    return dict(met=k, valid=n, total=total, upper95=upper)


def run(unit, directory):
    if unit != UNIT:
        raise ValueError(unit)
    model = generator()
    history = read(ORIGINAL/'execute_SUMMARY.json')
    shuffled = read(SHUFFLE/'execute_SUMMARY.json')['readings']['comparisons']
    rate = read(old.science.RATE)['panels']['all_players']['development_rates'][0]
    _, panels = old.panels_for(old.PARENT)
    output, files = {}, {}
    review = filehash(directory/'LOCAL_REVIEW.json')
    for i, (label, plays, people, attempts) in enumerate(panels):
        standard, y, signs = old.science.history(plays, rate)
        fitted = old.fit_panel(label, people, attempts, y, standard, signs)
        votes = old.null.votes(fitted)
        if any(value != shuffled[name]['parent'] for name, value in votes.items()):
            raise ValueError('Registered real-data verdict did not reproduce')
        names = tuple(fitted)
        for name in names:
            for key in ('d','d_lo','d_hi'):
                original = history['readings'][name]['heldout']['pooled_minus_group_slopes'][key]
                actual = fitted[name]['heldout']['pooled_minus_group_slopes'][key]
                np.testing.assert_allclose(actual, original, rtol=1e-8, atol=1e-8)
        shocks = (plays[:,:,7] - (plays[:,:,3]+plays[:,:,4])/2) * plays[:,:,6]
        scale = np.sqrt(np.mean(shocks**2))
        if not np.isfinite(scale) or scale <= 0:
            raise ValueError('Invalid common reward scale')
        _, clocks = old.science.game.clock(plays)
        carried = drive(model, shocks/scale, clocks)
        path = directory/(label+'-worlds.json')
        checkpoint = read(path) if path.exists() else dict(review=review, label=label, worlds=[])
        if checkpoint['review']!=review or checkpoint['label']!=label or len(checkpoint['worlds'])>100:
            raise ValueError('Invalid checkpoint identity')
        for j in range(len(checkpoint['worlds']),100):
            made = ratings(model, carried, np.random.default_rng([SEED,i,j]))
            result = old.fit_panel(label,people,attempts,made,standard,signs)
            checkpoint['worlds'].append({k:v['decisions']['pooled_vs_group']['verdict'] for k,v in result.items()})
            atomic(path,checkpoint)
        files[path.name] = filehash(path)
        for name in names:
            key = name+' / pooled_vs_group'
            sh = frequency(shuffled[key]['by_verdict'],200)
            null = frequency(Counter(x[name] for x in checkpoint['worlds']),100)
            matched = name.endswith('_surprise')
            clean = (sh['valid']>=190 and null['valid']>=95 and sh['upper95']<=.05 and null['upper95']<=.05)
            original = votes[key]
            reading = 'gone' if original=='missed' else 'kept' if original=='met' and matched and clean else 'could not say'
            output[name] = dict(estimate=fitted[name]['heldout']['pooled_minus_group_slopes'], verdict=original,
                                counts=history['counts'][label], shuffle=sh, worlds=null, matched=matched, reading=reading)
    reports.summary(directory,unit,panels=output,reading=output['repeat_surprise']['reading'],local_files=files)
