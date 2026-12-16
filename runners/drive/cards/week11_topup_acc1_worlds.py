"""Calibrate the held-out acceleration verdict on the first-play rating clocks.

DESIGN CHECK (2026-12-14). Lessons read: LESSONS sections 2, 3 and 5.
Under the null a positive verdict in all three fits is a false positive.
Under the alternative a known acceleration should enter with its planted sign. Failure direction:
using a post-reward value for the first rating can inflate an acceleration
effect; ignoring the scale ceiling can understate false positives. Check the
original generator at its fixed clock before substituting observed clocks.
Verdict bands per arm, exhaustive: report positive calls, other valid calls,
and unidentified fits in every world. For the row, a reversed original fit
with an upper bound at or below zero is gone. A kept reading requires all
three observed lower bounds and shuffle comparisons to pass and the one-sided
95% upper false-positive bound in each null world to be at most 5%. Other
outcomes, including incomplete simulations, are undecided.
"""
import importlib.util
from pathlib import Path

import numpy as np
from scipy.stats import beta

from runners.stage14.common import atomic, filehash, now, read
from . import week11_topup_acc1_shuffle as shuffle
from . import week11_topup_worlds as reports

UNIT = 'TAUD-S15-W8-ACC1-R48'
BASE = shuffle.gear.REPO / '.agent-state/drive-20261209/week11'
SOURCE = BASE / 'block-87/calibration/pf_accel2.py'
DIGEST = '0d990c7535489eb47f95f220b9d7eeb7438575664fc9cf958f0030daadd60a31'
REPLICATES = 100


def world_module():
    if filehash(SOURCE) != DIGEST:
        raise ValueError('November 27 world generator changed')
    spec = importlib.util.spec_from_file_location('acc1_round37_worlds', SOURCE)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def generated(source, rng, after, params):
    """Same reward and noise draws as simulate(), with a pre-reward baseline."""
    n, occasions = after.shape
    shape = (n, source.NT)
    gamble = rng.random(shape) < .5
    certain = np.where(~gamble, rng.uniform(.2, .6, shape), 0.)
    ev = np.where(gamble, rng.uniform(-.3, .5, shape), 0.)
    error = np.where(gamble, np.where(rng.random(shape) < .5, .6, -.6), 0.)
    outcome = certain + ev + error
    acceleration = np.zeros(shape)
    acceleration[:,2:] = np.diff(outcome, n=2, axis=1)
    baseline = .6 + (.25 if params['clip'] else 0.)
    latent = (.10 * source.decay(certain, params['g']) + .08 * source.decay(ev, params['g'])
              + .12 * (source.decay(np.maximum(error, 0), params['gp'])
                       + source.decay(np.minimum(error, 0), params['gn']))
              + params['theta'] * acceleration)
    # Column zero has no reward history. Columns 1..30 count trials completed.
    ratings = baseline + np.take_along_axis(np.pad(latent, ((0,0),(1,0))), after, axis=1)
    ratings += .12 * rng.standard_normal((n,occasions))
    ratings += .1 * rng.standard_normal((n,1))
    if params['clip']:
        np.clip(ratings, 0, .95, out=ratings)
    return certain, ev, error, ratings


def game_table(source, rng, after, params):
    n = len(after)
    trial = np.zeros((n,source.NT,10))
    trial[:,:,9] = np.nan
    positions = after.copy()-1
    if np.any(after[:,0] != 0) or np.any(np.diff(after, axis=1) <= 0) or np.any(after[:,1:] < 2):
        raise ValueError('Unexpected first-play baseline or rating order')
    positions[:,0] = 0
    ratings = np.empty(after.shape)
    for start in range(0,n,512):
        sl = slice(start,start+512)
        certain, ev, error, ratings[sl] = generated(source, rng, after[sl], params)
        trial[sl,:,2] = certain
        trial[sl,:,3] = ev + .6
        trial[sl,:,4] = ev - .6
        trial[sl,:,6] = certain == 0
        trial[sl,:,7] = certain + ev + error
    if params['clip']:
        ratings = (ratings / .95) * 100
    else:
        # An affine change of units leaves slopes' signs and interval tests
        # invariant. Unbounded worlds have no slider endpoints.
        ratings = 1 + 98 * (ratings - ratings.min()) / np.ptp(ratings)
    trial[np.arange(n)[:,None],positions,9] = ratings
    return trial


def fixture():
    src = world_module()
    src.P = 32
    clock = np.tile(src.RT+1,(src.P,1))
    for name, par in src.WORLDS:
        old = src.simulate(np.random.default_rng(19),par)
        new = generated(src,np.random.default_rng(19),clock,par)
        for a,b in zip(new,(old[0],old[1],old[2],old[-1]),strict=True):
            np.testing.assert_allclose(a,b,rtol=0,atol=2e-15)
    clock[:,0] = 0
    par = dict(src.WORLDS)['A1']
    planted = generated(src,np.random.default_rng(42),clock,par)
    zero = generated(src,np.random.default_rng(42),clock,dict(par,theta=0))
    accel = np.diff(planted[0]+planted[1]+planted[2],n=2,axis=1)
    expected = np.take_along_axis(np.pad(accel,((0,0),(3,0))),clock,axis=1)
    np.testing.assert_allclose(planted[-1]-zero[-1],par['theta']*expected,rtol=0,atol=2e-15)
    table = game_table(src,np.random.default_rng(28),clock,dict(src.WORLDS)['A3'])
    ratings, observed = shuffle.game.clock(table)
    if not np.array_equal(observed,clock) or ratings.max()!=100 or ratings.min()<0:
        raise ValueError('Endpoints or baseline were lost in the game adapter')
    return dict(all_six_source_worlds_match=True,baseline_empty=True,planted_sign_and_magnitude=True,endpoint_and_clock=True)


def design(unit):
    if unit!=UNIT:
        raise ValueError(unit)
    proof=fixture()
    expected=shuffle.pins(shuffle.UNIT)
    parent_review=BASE/'reviews'/(shuffle.UNIT+'.json')
    expected[SOURCE]=DIGEST
    expected[parent_review]='b01cad93f1c5306974badee95c9b781f29915fc83e3e45cb223f1d053d9dcf5f'
    return dict(source='Verified first-play clocks and Round 37 acceleration worlds',cap=4800,
                peak=3.,operations=['execute'],requires=[shuffle.UNIT],
                inputs=[*expected, Path(__file__),Path(shuffle.__file__),Path(reports.__file__),
                        Path(__file__).with_name('week11_topup_audit_fit.py')],expected=expected,
                world_fixture=proof)


def upper95(k,n):
    return 1. if k==n else float(beta.ppf(.95,k+1,n-k))


def run(unit,d):
    if unit!=UNIT:
        raise ValueError(unit)
    source=world_module()
    parent=shuffle.gear.ROOT/shuffle.UNIT
    receipt=read(parent/'COMPLETE.json')
    if not receipt['verified'] or receipt['results']['execute_SUMMARY.json']!=filehash(parent/'execute_SUMMARY.json'):
        raise ValueError('Shuffle control has no matching terminal')
    shuffled=read(parent/'execute_SUMMARY.json')['cells']
    with np.load(shuffle.game.SRC/'task.npz',allow_pickle=False) as z:
        _,clock=shuffle.game.clock(z['first'])
    if clock.shape!=(42380,12):
        raise ValueError('Historical population or number of ratings changed')
    review=filehash(d/'LOCAL_REVIEW.json')
    panels={}
    for world_index,(name,params) in enumerate(source.WORLDS):
        if params['theta']!=0:
            continue
        checkpoint=d/(name+'_worlds.json')
        record=read(checkpoint) if checkpoint.is_file() else dict(review=review,world=name,draws=[])
        if record['review']!=review or record['world']!=name or len(record['draws'])>REPLICATES:
            raise ValueError('Wrong calibration checkpoint')
        for i in range(len(record['draws']),REPLICATES):
            rng=np.random.default_rng([43,15,world_index,i])
            plays=game_table(source,rng,clock,params)
            fits=shuffle.three_fits(shuffle.game.study(plays,'ACC1'))
            record['draws'].append([f.get('lower') for f in fits])
            atomic(checkpoint,record)
            atomic(d/'WORLD_PROGRESS.json',dict(at=now(),world=name,completed=i+1,requested=REPLICATES))
        valid=[row for row in record['draws'] if all(v is not None for v in row)]
        count=sum(all(v>0 for v in row) for row in valid)
        panels[name]=dict(replicates=REPLICATES,valid=len(valid),joint_positive=count,
                          upper95=upper95(count,len(valid)) if valid else None,
                          positive_by_fit=[sum(row[j]>0 for row in valid) for j in range(3)])
    reading='could not say'
    if all(s['valid']==200 for s in shuffled.values()) and all(p['valid']==REPLICATES for p in panels.values()):
        if any(s['original']['upper']<=0 for s in shuffled.values()):
            reading='gone'
        elif (all(s['original']['lower']>0 and s['original']['estimate']>s['shuffle_95'] for s in shuffled.values())
              and all(p['upper95']<=.05 for p in panels.values())):
            reading='kept'
    reports.summary(d,unit,reading=reading,people=len(clock),worlds=panels,shuffled=shuffled,
                    shuffle_terminal_sha256=filehash(parent/'COMPLETE.json'),
                    local_files={p.name:filehash(p) for p in d.glob('A*_worlds.json')})
