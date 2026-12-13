"""Audit the Jester split-half topic profiles using only frozen numeric inputs.

DESIGN CHECK (2026-12-12). Lessons read: LESSONS sections 2, 3 and 5.
Gates, null/alternative/direction: under the null, dealing an entire later-half
score profile to another person reproduces the paired correlation.
Under the alternative the original pairing has higher mean correlation.
Failure direction: permuting each rating independently changes the profile's
own covariance and may exaggerate the apparent advantage of the true pairing.
Verdict bands per arm, exhaustive: within or below the dealt upper bound is
gone; above it is inconclusive without a matching bundled control world.
"""
from pathlib import Path

import numpy as np

from runners.stage14.common import read
from . import week3_jester_preference as original
from . import week11_topup_taud as audit, week11_topup_worlds as worlds

DIRECTORY=audit.ROOT.parent/'drive-week3-20261025/CA5.r.h1-preference'
RECORD=audit.STAGE/'DRIVE/CA5R_H1_PREFERENCE_20261026.json'


def sources():
    plan=read(DIRECTORY/'PLAN.json')
    prior=read(RECORD)
    pins={DIRECTORY/'PLAN.json':prior['plan_sha256'],DIRECTORY/'COMPLETE.json':prior['complete_sha256']}
    args=plan['inputs']
    rating_receipt=Path(args['source_complete'])
    topic_receipt=Path(args['topics_complete'])
    for receipt in (rating_receipt,topic_receipt):
        pins[receipt]=plan['pins'][str(receipt)]
    rated=read(rating_receipt)['outputs']
    root=rating_receipt.parent/'output'
    pins[root/'RATINGS_INDEX.json']=rated['output/RATINGS_INDEX.json']
    index=read(root/'RATINGS_INDEX.json')
    chunks=[root/entry['file'] for entry in index['chunks']]
    for chunk in chunks:
        pins[chunk]=rated[chunk.relative_to(root.parent).as_posix()]
    weights=Path(args['topics'])
    pins[weights]=read(topic_receipt)['outputs']['output/TOPICS.json']
    return pins,chunks,weights


def design():
    pins,_,_=sources()
    test=np.eye(12)
    matched=original.correlations(test,test)[0].mean()
    mixed=original.correlations(test,np.roll(test,1,axis=0))[0].mean()
    if not np.isclose(matched,1) or mixed>=0:
        raise ValueError('Whole-profile deal did not break the constructed match')
    return dict(source='Jester full-population rating matrix and frozen lexical-topic weights',
                operations=['execute'],cap=900,peak=1.6,requires=['TAUD-class','TAUD-SL-V2'],
                inputs=[Path(__file__),Path(original.__file__),RECORD,*pins],expected=pins)


def run(unit,directory):
    _,chunks,weights=sources()
    ratings=np.concatenate([np.load(p,allow_pickle=False) for p in chunks])
    halves,residuals=original.prepare(ratings,np.asarray(read(weights)['weights']))
    left,right=[h.profiles(e) for h,e in zip(halves,residuals)]
    real=original.correlations(left,right)[0];n=len(real);effect=real.mean()
    prior=read(RECORD)['aggregate']
    if prior['persons']!=n or not np.isclose(effect,prior['item']['real_mean'],rtol=0,atol=1e-10):
        raise ValueError('Frozen preference recurrence differs from the original')
    rng=np.random.default_rng(43)
    dealt=[original.correlations(left,right[rng.permutation(n)])[0].mean() for _ in range(200)]
    draws=[real[rng.integers(n,size=n)].mean() for _ in range(2000)]
    band=np.quantile(dealt,[.025,.975])
    worlds.summary(directory,unit,people=n,original=dict(effect=effect,ci95=np.quantile(draws,[.025,.975])),
        null95=band,excess=effect-band[1],reading='gone' if effect<=band[1] else 'could not say',
        world='No supplied simulation matches this complete-profile deal on the released topic scores.',
        limit='Joke topics use frozen lexical features. The estimate concerns recurrence in the jokes each participant rated.')
