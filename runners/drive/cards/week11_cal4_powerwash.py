"""Source-sized invented worlds for the Round 42 cleaning-game kernel.

DESIGN CHECK (2026-12-10). Lessons read: LESSONS sections 2, 3 and 5.
Gates, null/alternative/direction: Under the null the signed older progress
weight stays around zero. Under the alternative its sum turns negative at the
registered planted sizes.
Failure direction: a low source signal can give a false negative on the smallest plant, and shuffled padding can give a false positive.
Verdict bands per arm, exhaustive: no finite noise or margin, null passes above
0.10, or recovery below 0.50 at the smallest plant leaves the reading descriptive.
Otherwise the native verdict uses the larger of 0.10 and the null 95th percentile.
"""
import math
from pathlib import Path
import time

import numpy as np

from runners.stage14.common import atomic, filehash, read
from . import week11_bundle as bundle
from . import week11_cal4 as cal
from . import week11_cleaning as shape


def design(unit):
    if unit != 'CAL4-GEN3-pws':
        raise ValueError(unit)
    spec = shape.design(unit)
    spec['inputs'].append(Path(cal.__file__))
    return spec


def edits(h, noise):
    # The original world, fit, bootstrap, planted sizes and decision code stay
    # in the copied script. Its source-shape adapter aligns sparse responses and
    # confines the registered permutation to genuine observations.
    return [
        ('P, T = 200, 19',
         'from runners.drive.cards import week11_cleaning as schedule_adapter\n'
         'from functools import lru_cache\n\n'
         'SCHEDULE = None\n'
         '@lru_cache(maxsize=1)\n'
         'def schedule():\n'
         '    return SCHEDULE if SCHEDULE is not None else schedule_adapter.source()\n\n'
         f'P, T = {len(h.lengths)}, {int(h.lengths.max())}'),
        ('A_COEF, NOISE = 10.0, 6.0', f'A_COEF, NOISE = 10.0, {noise!r}'),
        ('rng.standard_normal((P, 1))',
         'rng.standard_normal((int(schedule().person.max()) + 1, 1))[schedule().person]'),
        ('A = np.tile(np.arange(1, T + 1), (P, 1))\n    person = np.arange(P)\n    half = person % 2',
         'h = schedule()\n    A, person, half = h.after, h.person, h.half\n    y = h.rated(y)'),
        ('kr = ok.kernel(y, e, A, person, half, 0.5,',
         'kr = schedule_adapter.kernel(ok, h.lengths, y, e, A, person, half, 0.5,')]


def fixture():
    from tempfile import TemporaryDirectory
    b = shape.fixture()
    base = bundle.BASE/'pf_kernel_every.py'
    n, t = 40, 12
    ticks = np.tile(np.arange(1, t + 1), (n, 1))
    h = shape.Histories(np.zeros((n,t,1)), np.zeros((n,t)), ticks, np.full(n,t), np.arange(n), np.arange(n)%2)
    with TemporaryDirectory() as temp:
        orig = cal.load('pf_every_original_fixture', base)
        path = cal.copyedit(base, Path(temp), edits(h, 6.))
        made = cal.load('pf_every_source_fixture', path)
        made.SCHEDULE = h
        orig.P, orig.T = n,t
        for f in orig.FS:
            for x,y in zip(orig.world(np.random.default_rng(904),f), made.world(np.random.default_rng(904),f)):
                np.testing.assert_array_equal(x,y)
        orig.B = made.B = 30
        orig.B_SHUF = made.B_SHUF = 25
        orig.NSHUF = made.NSHUF = 4
        assert orig.job((0,0)) == made.job((0,0))
    return dict(**b, simulated_equal_length_world_and_reading_match=True)


def run(unit, directory, mode):
    if unit != 'CAL4-GEN3-pws' or mode != 'execute':
        raise ValueError((unit,mode))
    h = shape.source()
    share = cal.signal_fraction(h.rated(h.signals[:,:,0]), h.y)
    record = dict(unit=unit, people=len(np.unique(h.person)), sessions=len(h.lengths),
                  exposures=int(h.lengths.sum()), ratings=int(np.isfinite(h.y).sum()),
                  min_length=int(h.lengths.min()), max_length=int(h.lengths.max()),
                  within_session_signal_fraction=float(share), worlds=[], margin=None)
    summary = directory/'execute_SUMMARY.json'
    if not 0 < share < 1:
        atomic(summary, dict(record, disposition='The within-session signal share gives no finite positive noise scale.'))
        return
    noise = 10*math.sqrt((1-share)/(12*share))
    path = cal.copyedit(bundle.BASE/'pf_kernel_every.py', directory, edits(h,noise))
    bundle.operator('kernel')
    m = cal.load('pf_every_source_shape', path)
    m.SCHEDULE = h
    if (m.N_REP, m.B, m.B_SHUF, m.NSHUF, m.FS) != (100, 400, 100, 20, (0., .1, .2, .4)):
        raise ValueError('The registered simulation size or planted cases have changed')
    record.update(noise=noise, script_sha256=filehash(path), diff_sha256=filehash(path.with_suffix('.py.diff')),
                  limit='Only scheduled mood responses are sampled. Uniform simulated progress and a linear immediate signal are assumptions of the supplied world.')
    calibrations = []
    for i,plant in enumerate(m.FS):
        cache = directory/f'world-{i}.json'
        results = read(cache) if cache.is_file() else []
        for j in range(len(results),m.N_REP):
            start = time.process_time()
            results.append(m.job((i,j)))
            if j == 0 or (j+1)%5 == 0:
                atomic(cache, results)
            if i == 0 and j == 0:
                elapsed = time.process_time()-start
                record['projected_cpu_seconds'] = elapsed*len(m.FS)*m.N_REP
                if record['projected_cpu_seconds'] > read(directory/'LOCAL_REVIEW.json')['cap']*.98:
                    atomic(summary, dict(record, disposition='The measured full-world projection exceeds the reviewed reservation. The pilot supplies no margin.'))
                    return
        atomic(cache,results)
        calibrations.append(dict(plant=plant,worlds=len(results),met=sum(r['vmet'] for r in results),
                                 void=sum(r['void'] for r in results),shuffle_met=sum(r['sh'] for r in results),
                                 shuffles=sum(r['shn'] for r in results)))
    ratios = [r['lr'] for r in read(directory/'world-0.json')]
    if all(v is not None and np.isfinite(v) for v in ratios):
        record['margin'] = max(.1,float(np.quantile(-np.array(ratios),.95)))
    record['worlds'] = calibrations
    atomic(summary,record)


def check(unit, directory):
    files = shape.check(unit, directory)
    rec = read(directory/'execute_SUMMARY.json')
    for key, label in [('script_sha256','pf_kernel_every.py'),('diff_sha256','pf_kernel_every.py.diff')]:
        if key in rec:
            if filehash(directory/label) != rec[key]:
                raise ValueError('Changed source-sized simulation script or difference')
            files[label] = rec[key]
    if rec['worlds'] and [r['worlds'] for r in rec['worlds']] != [100]*4:
        raise ValueError('Incomplete source-shaped simulation')
    return files
