"""Replay the first-play Rutledge models at their original scope for the Round 43 audit.

Design check: the MD1 fixture compares the batched fit with the original scalar
estimator at each response. Shuffle ratings inside person and inside each side
of the train/test split, preserving the held-out design and all exclusions.
MD3 checks the exact choice-position and count columns in the old fixed-effects
model. A session-constant column is absorbed by the participant intercept
because the roster contains one complete first play per person.
"""
from pathlib import Path
import numpy as np

from runners.stage14.common import read, filehash
from . import week5_md as md, week5_md_analysis as analysis, week5_md12_ic as instrument
from . import week11_topup_taud as audit, week11_topup_worlds as worlds

OLD = audit.ROOT.parent / 'drive-week5-20261107'
SOURCE = OLD / 'MD-source.h1'
TASK = SOURCE / 'output/task.npz'
PARENTS = {'MD1': 'MD12-full-continuation', 'MD3': 'MD3-first-gear-continuation-3'}
RECORDS = {'MD1': 'MD12_PRIMARY', 'MD3': 'MD3_PRIMARY'}


def deal(y, rng):
    parts = []
    for values in (y[:, :10], y[:, 10:]):
        index = rng.random(values.shape).argsort(axis=1)
        parts.append(np.take_along_axis(values, index, axis=1))
    return np.column_stack(parts)


def operator(xlist, responses):
    """Summed sufficient statistics of the original normalized least-squares fits."""
    count = len(responses)
    yy = np.stack(responses, axis=-1)
    train_y = yy[:, :10].reshape(-1, count)
    test_y = yy[:, 10:].reshape(-1, count)
    scores, gains = [], []
    for x in xlist:
        train_x = np.ascontiguousarray(x[:, :10, :5].reshape(-1,5))
        test_x = np.ascontiguousarray(x[:, 10:, :5].reshape(-1,5))
        gram = train_x.T @ train_x
        cross = train_x.T @ train_y
        test_gram = test_x.T @ test_x
        test_cross = test_x.T @ test_y
        errors = []
        for width in (4, 5):
            xx, xy = gram[:width,:width], cross[:width]
            scale = np.sqrt(xx.diagonal()).clip(1e-15)
            beta = np.linalg.lstsq(xx / scale[:,None] / scale, xy / scale[:,None], rcond=1e-12)[0] / scale[:,None]
            if width == 4:
                scores.append((beta * (xx @ beta - 2 * xy)).sum(axis=0))
            errors.append((test_y**2).sum(axis=0) + (beta * (test_gram[:width,:width] @ beta - 2 * test_cross[:width])).sum(axis=0))
        if np.any(errors[0] <= 0):
            raise ValueError('Undefined test error')
        gains.append((errors[0]-errors[1])/errors[0])
    idx = np.argmin(scores,axis=0)
    return np.asarray(gains)[idx, np.arange(count)], idx


def check_choice_design(plays, x):
    choices = plays[:,:,6]
    count = np.cumsum(choices,axis=1)-choices
    if choices.shape[1]!=30 or not np.array_equal(x[:,:,5],count) or not np.all(x[:,:,6]==np.arange(30)):
        raise ValueError('Original decision counts or positions differ')


def fixture(card):
    rng = np.random.default_rng(43)
    if card == 'MD1':
        y = rng.normal(size=(24,12))
        xs = [rng.normal(size=(24,12,7)) for _ in range(3)]
        dealt = deal(y,rng)
        for start,end in ((0,10),(10,12)):
            assert np.array_equal(np.sort(y[:,start:end]),np.sort(dealt[:,start:end]))
        actual, index = operator(xs,[y,dealt])
        for j,response in enumerate((y,dealt)):
            bank=[md.stats(x,response) for x in xs]
            scalar=instrument.estimate(bank,'MD1.ic',1.)
            assert np.isclose(actual[j],scalar[0]) and md.GAMMAS[index[j]]==scalar[2]
    else:
        p = rng.normal(size=(12,30,15))
        p[:,:,6] = rng.integers(2,size=(12,30))
        x = analysis.dynamic_features(p,.65)
        check_choice_design(p,x)
        x[:,1,5] += 1
        try:
            check_choice_design(p,x)
        except ValueError:
            return
        raise AssertionError('Changed decision count accepted')


def design(unit):
    card=unit.split('-')[-1]
    fixture(card)
    record=audit.STAGE/'WEEK5'/(RECORDS[card]+'.json')
    parent=OLD/PARENTS[card]
    proof=read(record)['evidence']
    pins={parent/'COMPLETE.json':proof['complete_sha256'],parent/'PLAN.json':proof['plan_sha256'],
          parent/'output/RESULT.json':read(parent/'COMPLETE.json')['outputs']['output/RESULT.json']}
    for name in ('output/task.npz','output/SOURCE.json','output/VERIFIED.json'):
        pins[SOURCE/name]=read(SOURCE/'COMPLETE.json')['outputs'][name]
    if read(SOURCE/'output/SOURCE.json')['archive_sha256']!=md.ZIP_SHA:
        raise ValueError('Original release changed')
    return dict(source='Rutledge CC0 phone-game first plays, original verified task projection',
                peak=5.,cap=10000,operations=['execute'],requires=['TAUD-class'],
                inputs=[record,SOURCE/'COMPLETE.json',Path(__file__),Path(md.__file__),Path(analysis.__file__),
                        Path(instrument.__file__),Path(__file__).with_name("week11_topup_audit_fit.py"),*pins],expected=pins)


def run(unit, directory):
    card=unit.split('-')[-1]
    result=read(OLD/PARENTS[card]/'output/RESULT.json')
    with np.load(TASK,allow_pickle=False) as source:
        plays=source['first']
    if card=='MD1':
        xs,y,generator,counts=instrument.fixed_design(plays)
        prior=result['pooled']['MD1']
        null=next(response for multiple,response in instrument.planted_worlds(xs,y,generator,'MD1.ic')[0] if multiple==0)
        fitted,idx=operator(xs,[y,null])
        if not np.isclose(fitted[0],prior['gain'],atol=1e-9,rtol=0) or idx[0]!=generator:
            raise ValueError('Original gain or training-selected decay did not replay')
        simulated=[]
        for start in range(0,200,8):
            batch=[deal(y,np.random.default_rng(20261212+j)) for j in range(start,start+8)]
            gains,_=operator(xs,batch)
            simulated.extend(gains.tolist())
        worlds.summary(directory,unit,people=counts['main_participants'],estimate=fitted[0],
                       interval=prior['gain_interval'],shuffles=len(simulated),
                       at_least_observed=int(np.sum(simulated>=fitted[0])),null_gain=fitted[1],
                       shuffle_upper=float(np.quantile(simulated,.95)),reading='could not say',
                       limit='The original gain was under its registered one-percent point threshold. A permutation check alone cannot establish that prediction.')
    else:
        prior=result['primary']
        x=analysis.dynamic_features(plays,prior['gamma'])
        check_choice_design(plays,x)
        scale=x.reshape(-1,8).std(axis=0,ddof=1).clip(1e-10)
        scale[3:5]=np.std(x[:,:,3]+x[:,:,4],ddof=1)
        fit=analysis.logistic_fixed(x/scale,plays[:,:,6])
        effect=fit['beta'][3]
        if not np.allclose(fit['beta'][3:5],prior['slopes'],atol=1e-7,rtol=0):
            raise ValueError('Original standing slopes did not replay')
        ci=prior['intervals_lower_upper_contrast'][0]
        worlds.summary(directory,unit,people=int(fit['informative'].sum()),estimate=effect,interval=ci,
                       decisions_per_person=plays.shape[1],null_trajectories=len(prior['dynamic_null_slopes']),
                       bar=prior['bar'],reading='kept' if ci[0]>prior['bar'] else 'could not say',
                       limit='The first-play model holds trial position and prior choice count. All 30 trials share one session intercept per person. The result concerns game choices only.')
