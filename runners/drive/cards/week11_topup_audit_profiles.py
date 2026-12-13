"""Deal the complete comparison half across writers in the PMAP rhythm gallery.

DESIGN CHECK (2026-12-12). Lessons read: LESSONS sections 2, 3 and 5.
Gates, null/alternative/direction: under the null, reassigning complete
writer profiles retains the rhythm advantage. Under the alternative, the
correct pairing exceeds the dealt band. Failure direction: separately
dealing the two channels can give the difference a higher null variance.
Verdict bands per arm, exhaustive: an effect inside the dealt upper bound
is gone. Without a source-sized matched world, a surviving effect is
inconclusive under the audit rule.
"""
from pathlib import Path

import numpy as np

from runners.stage14.common import read
from . import timing_pmap_stats as stats, timing_p6
from . import week11_topup_taud as audit, week11_topup_worlds as worlds

BASE = audit.ROOT.parent/'drive-wave-20261017-w1/PMAP-rhythm'
PUBLIC = audit.STAGE/'DRIVE/PMAP-rhythm.json'


def design():
    old = read(PUBLIC)['verification']
    complete = BASE/'COMPLETE.json'
    plan = BASE/'PLAN.json'
    prior = Path(read(plan)['inputs']['pmap_completion'])
    profile = 'output/PROFILES.json.gz'
    pins = {complete:old['complete_sha256'],plan:old['plan_sha256'],
            prior:read(plan)['pins'][str(prior)],prior.parent/profile:read(prior)['outputs'][profile]}
    pins.update({BASE/n:h for n,h in read(complete)['outputs'].items() if n in ('output/ROSTER.json','output/REAL.json')})
    a = np.eye(6)
    if stats.identify(a,a)['accuracy']!=1 or stats.identify(a,np.roll(a,1,axis=0))['accuracy']!=0:
        raise ValueError('Whole-profile deal fixture failed')
    return dict(source='Original complete 45-writer PMAP rhythm and handling gallery',
                operations=['execute'],cap=480,peak=.55,requires=['TAUD-class','TAUD-SL-EV1'],
                inputs=[Path(__file__),Path(stats.__file__),Path(timing_p6.__file__),PUBLIC,*pins],expected=pins)


def run(unit,directory):
    root = Path(read(BASE/'PLAN.json')['inputs']['pmap_completion']).parent
    roster = read(BASE/'output/ROSTER.json')['writers']
    profiles = timing_p6.gzread(root/'output/PROFILES.json.gz')['profiles']
    original = read(BASE/'output/REAL.json')
    panels = []
    scores = []
    for channel in ('rhythm','lean'):
        a,b = [np.asarray([profiles[w][half][channel] for w in roster],float) for half in (0,1)]
        fit = stats.identify(a,b)
        if not np.allclose(fit['scores'],original[channel]['identification']['scores'],rtol=0,atol=1e-12):
            raise ValueError('Original gallery scores differ')
        panels.append((a,b)); scores.append(fit['accuracy'])
    n = len(roster); rng = np.random.default_rng(43)
    draws = []
    for _ in range(200):
        deal = rng.permutation(n)
        rhythm,lean = [stats.identify(a,b[deal])['accuracy'] for a,b in panels]
        draws.append(rhythm-lean)
    old = read(PUBLIC)['primary']
    point = scores[0]-scores[1]
    if not np.isclose(old['effect'],point,rtol=0,atol=1e-12):
        raise ValueError('Original paired channel advantage differs')
    band = np.quantile(draws,[.025,.975])
    worlds.summary(directory,unit,people=n,original=dict(effect=point,ci95=[old['ci_low'],old['ci_high']]),
                   null95=band,excess=point-band[1],reading='gone' if point<=band[1] else 'could not say',
                   world='The dealt band preserves complete profiles and ties. No matched source-sized made world was verified.',
                   limit='Typing rhythm can reflect the recording device and setting. Both halves come from the same corpus.')
