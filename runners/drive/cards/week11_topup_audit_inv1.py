"""Recheck personal carry settings using the original shuffle and source-sized null games.

DESIGN CHECK (2026-12-14). Lessons read: LESSONS sections 3–5.
Gates, null/alternative/direction: under the null, personal baseline and
play mood vary, but reward coefficients are identical. Exchanging fitted
settings can still worsen predictions. Under the alternative, an individual's
settings improve last-play predictions beyond both chance references.
Failure direction: fixing average mood across players, or dropping short
histories, can make the null gain too small. Preserve each history and clock.
Verdict bands per arm, exhaustive: kept requires a positive lower bound,
a point above the null world's upper reference and fewer than ten positive
verdicts in 200 historical deals. A nonpositive upper bound with complete
controls is gone. Other cases and mixed cohort conclusions are undecided.
"""
import importlib.util
from pathlib import Path

import numpy as np

from runners.stage14.common import atomic, now, read
from . import week9_personal_nulls as old
from . import week11_topup_taud as audit, week11_topup_worlds as worlds

UNIT = 'TAUD-W9-INV1-own'
PARENT = 'INV1-own'
SHUFFLE = 'NUL10-INV1-own-within-player'
BASE = audit.ROOT.parent / 'drive-week9-20261129'
PUBLIC = audit.STAGE / 'WEEK9'
REPETITIONS = 40


def world_module():
    filename = Path(old.game.common.bundle.operator('carry_forms').__file__).parents[1]/'carry_world.py'
    spec = importlib.util.spec_from_file_location('audit_carry_world', filename)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    if Path(module.op.__file__).resolve() != (filename.parent/'ops/op_carry_forms.py').resolve():
        raise ValueError('Unexpected operator imported by the generator')
    return module


def simulate(cw, rng, people, attempts, clock, weights):
    _, person = np.unique(people, return_inverse=True)
    n = int(person.max()) + 1
    last = np.full(n, attempts.min()-1, dtype=np.int64)
    np.maximum.at(last, person, attempts)
    train = attempts != last[person]
    if len(set(zip(person.tolist(), attempts.tolist()))) != len(person) or (~train).sum() != n:
        raise ValueError('Last-play split is ambiguous')
    s, x = cw.task(rng, len(person))
    pp = cw.draw_people(rng, 'r', n, 'NONE', weights)
    if any(np.ptp(pp[k]) != 0 for k in ('dial','w_CR','w_EV')):
        raise ValueError('The null contains individual reward coefficients')
    latent = (pp['base'][person,None] + cw.MOOD_SD*rng.standard_normal((len(person),1))
              + cw.signal('r',pp,s,x,person,train) + cw.NOISE_SD*rng.standard_normal(s.shape))
    ratings = np.full_like(s,np.nan)
    pos = (np.arange(len(person))[:,None],clock)
    ratings[pos] = cw.rate(rng,latent[pos])
    width = s.shape[1]
    return (np.repeat(person,width),np.repeat(attempts,width),np.tile(np.arange(width),len(person)),
            s.ravel(),x.ravel(),ratings.ravel()), (s != 0).ravel().astype(float)


def design(unit):
    if unit != UNIT:
        raise ValueError(unit)
    cw = world_module()
    people = np.array([0,1,0,1,1])
    plays = np.array([3,1,5,2,3])
    clock = np.tile(cw.RATED,(len(plays),1))
    clock[1,1] -= 1
    data,_ = simulate(cw,np.random.default_rng(43),people,plays,clock,dict(dial=1.,w_CR=2.,w_EV=3.))
    fitted_clock = np.where(np.isfinite(data[-1].reshape(len(plays),-1)))[1].reshape(clock.shape)
    if not np.array_equal(fitted_clock,clock):
        raise ValueError('Constructed observation clock differs')
    old.fixture()
    pins = {}
    inputs = [Path(__file__),Path(__file__).with_name('week11_topup_audit_fit.py')]
    for name in (PARENT,SHUFFLE,'INV0-game'):
        public = PUBLIC/(name+'.json')
        receipt = read(public)
        d = BASE/name
        pins[d/'COMPLETE.json'] = receipt['terminal_sha256']
        pins[d/'LOCAL_REVIEW.json'] = receipt['review_sha256']
        pins[d/'execute_SUMMARY.json'] = receipt['checked_outputs']['execute_SUMMARY.json']
        inputs.append(public)
    historical = read(BASE/SHUFFLE/'LOCAL_REVIEW.json')['pins']
    scientific = {'task.npz','SOURCE.json','VERIFIED.json','op_carry_forms.py','carry_world.py',
                  'pf_carry_base.py','pf_carry_own.py','week9_inv1.py','week9_inv1_variants.py',
                  'week9_personal_nulls.py','week9_phone_controls.py','week9_phone.py','week8_game.py',
                  'week5_md.py','week5_tr1.py','week8_cluster_ols.py','INV1.md'}
    for name,digest in historical.items():
        if Path(name).name in scientific:
            pins[Path(name)] = digest
    if scientific - {p.name for p in pins}:
        raise ValueError('Incomplete historical scientific pins')
    return dict(source='Rutledge repeat plays, verified within-player shuffles and Round 40 carry generator',
                cap=5400,peak=12.,operations=['execute'],requires=['TAUD-class'],
                inputs=[*inputs,*pins],expected=pins)


def run(unit,directory):
    plays,people,attempts,_ = old.game.source()
    orig = read(BASE/PARENT/'execute_SUMMARY.json')['readings']
    shuffled = read(BASE/SHUFFLE/'execute_SUMMARY.json')
    if shuffled['counts']['draws'] != 200:
        raise ValueError('Incomplete historical shuffle')
    _,replay = old.game.personal_readings(PARENT,plays,people,attempts)
    if old.decisions(replay) != old.decisions(orig):
        raise ValueError('Historical decisions or intervals differ')
    bands = old.game.play_groups(people)
    cw = world_module()
    weights = cw.calibrate_base()[0]['r']
    checkpoint = directory/'NULL_WORLDS.json'
    draws = read(checkpoint)['estimates'] if checkpoint.exists() else {}
    rows = []
    for band_index,(band,_,mask) in enumerate(bands):
        _,clock = old.game.phone.game.clock(plays[mask])
        estimates = draws.setdefault(band,[])
        sample = orig[band]
        for rep in range(len(estimates),REPETITIONS):
            rng = np.random.default_rng([43,13,band_index,rep])
            arrays,g = simulate(cw,rng,people[mask],attempts[mask],clock,weights)
            fit = cw.op.run(*arrays,forms=('b',),kappa=sample['update_qualified'],base='print',
                            gamble=g,B=2000,seed=40,return_people=False)
            reading = {} if fit.get('void') else cw.op.verdict(fit,'own_beats_stranger',form='b')
            estimate = reading.get('estimate')
            estimates.append(float(estimate) if estimate is not None and np.isfinite(estimate) else None)
            atomic(checkpoint,dict(estimates=draws,at=now()))
        original = sample['with_base']['comparisons']['b']['own_beats_stranger']
        historical = shuffled['readings']['comparisons'][band+' / with_base / b / own_beats_stranger']
        votes = historical['by_verdict']
        if historical['parent'] != original['verdict'] or sum(votes.values()) != 200:
            raise ValueError('Wrong historical shuffle or original decision')
        bounds = None if None in estimates else np.quantile(estimates,[.025,.975]).tolist()
        comparable = bounds is not None and not votes.get('unsupported',0)
        decision = 'could not say'
        if comparable and original['hi'] <= 0:
            decision = 'gone'
        elif comparable and original['lo'] > 0 and original['estimate'] > bounds[1] and votes.get('met',0) < 10:
            decision = 'kept'
        rows.append(dict(band=band,people=sample['people'],plays=sample['plays'],original=original,
                         shuffle_votes=votes,null95=bounds,valid_worlds=sum(x is not None for x in estimates),
                         reading=decision))
    decisions = {r['reading'] for r in rows}
    worlds.summary(directory,unit,panels=rows,worlds_per_band=REPETITIONS,shuffles=200,
                   reading=rows[0]['reading'] if len(decisions)==1 else 'could not say',
                   limit='Game rewards and moods are simulated. The null matches the play counts and rating clocks, '
                         'and uses a common reward response. Other kinds of player differences may also improve prediction.')
