"""Audit the profile of a common fading rate across held-out plays.

DESIGN CHECK (2026-12-14). Lessons read: LESSONS sections 3–5.
Gates, null/alternative/direction: under the null, a stable player level or
a true endpoint should seldom give a whole interval in the interior. Under
the alternative the historical known-answer case recovers a planted half.
Shuffling inside players retains their rating levels. Holding out ratings
from the same play would bias skill upward, so keep the original whole-play
folds. Each new population uses the actual consecutive two- or four-play
prefix and its signed rating-to-rating shocks.
Verdict bands per arm, exhaustive: use the original interval strictly inside
(.05,.95) and at most .20 floor mass. A kept result also needs >=190/200
valid shuffles and >=95/100 valid null populations of each kind, with the
one-sided 95% upper false-call bound <=.05 in each. An original interval
wholly in one endpoint region is gone. Otherwise the result is undecided.
Both repeat-play panels must pass for the joint reading. One play has no
opposing fold. Seeds and checkpoints are separate by panel and null.
"""
from collections import Counter
from pathlib import Path

import numpy as np

from runners.stage14.common import atomic, filehash, read
from . import week10_lek_game as original, week11_topup_set2 as sim

UNIT='TAUD-W10-LEK1-game-bind-fit'
SOURCE='Great Brain Experiment repeat plays and Round 39 common-setting game world'
OLD=original.parent.local.bundle.gear.ROOT.parent/'drive-week10-20261205/LEK1-game'
SCENARIOS=(('shuffle',200),('no_signal',100),('immediate',100),('persistent',100))


def pins(unit):
    if unit!=UNIT:
        raise ValueError(unit)
    review=OLD/'LOCAL_REVIEW.json'
    h='da80c87c97325df1fdd72580fad222f5ef52253d0fef238b83621917c3a309a2'
    if filehash(review)!=h:
        raise ValueError('Historical rate-profile edition changed')
    # The historical Week 10 launcher is not part of this Week 11 executable.
    # Pin every data, simulator and fitting dependency used in the replay.
    source_dir=Path(original.__file__).parent
    result={Path(f):v for f,v in read(review)['pins'].items()
            if Path(f).parent==source_dir or Path(f).suffix=='.npz'
            or Path(f).name in ('SOURCE.json','pf_slopes.py','op_settings_inv.py','op_settings_model.py','op_person_slopes.py')}
    receipt=read(OLD/'COMPLETE.json')
    digest='db01b745619844047f1f4679fa31f457421f53679a78b4b329a3ce81cfe9617d'
    if receipt['review_sha256']!=h or receipt['results']!={'execute_SUMMARY.json':digest}:
        raise ValueError('Historical rate-profile review or result changed')
    result.update({review:h,OLD/'COMPLETE.json':filehash(OLD/'COMPLETE.json'),OLD/'execute_SUMMARY.json':digest,
                   Path(sim.__file__):filehash(Path(sim.__file__))})
    return result


def classification(profile,floor):
    if profile.get('void') or profile.get('valid_draws')!=2000 or floor>.2:
        return 'void'
    low,high=profile['best_interval']
    if low>.05 and high<.95:
        return 'met'
    return 'missed' if high<=.05 or low>=.95 else 'undecided'


def made(model,source,shocks,scenario,rng):
    if scenario=='shuffle':
        panel=source.reshape(len(source),-1)
        return rng.permuted(panel,axis=1).reshape(source.shape)
    raw=shocks.reshape(-1,shocks.shape[-1])
    if scenario=='no_signal':
        carry=np.zeros_like(raw)
    elif scenario=='immediate':
        carry=raw
    elif scenario=='persistent':
        carry=raw.cumsum(axis=1)
    else:
        raise ValueError(scenario)
    return sim.ratings(model,carry,rng).reshape(source.shape)


def fixture():
    x=np.arange(4*2*12).reshape(4,2,12)
    shuffled=made(None,x,x,'shuffle',np.random.default_rng(30))
    np.testing.assert_array_equal(np.sort(shuffled.reshape(4,-1),axis=1),x.reshape(4,-1))
    if np.array_equal(shuffled,x):
        raise ValueError('Constructed shuffle retained all positions')
    return original.fixture() | dict(shuffle_preserves_player_margins=True)


def bind(unit,directory):
    if unit!=UNIT:
        raise ValueError(unit)
    model=sim.generator()
    parent=original.parent
    op=parent.local.bundle.operator('settings_inv')
    plays,who,attempts,_=parent.game.source()
    y,shocks=parent.game.increments(plays)
    scale=shocks.std()
    historic=read(OLD/'execute_SUMMARY.json')
    np.testing.assert_allclose(parent.game.control(y,shocks),historic['surprise_control'],atol=1e-10,rtol=0)
    review=filehash(directory/'LOCAL_REVIEW.json')
    files={};cells={'1':{'original':historic['panels']['1'],'reading':'unsupported'}}
    for k in (2,4):
        idx=np.flatnonzero(parent.prefixes(who,attempts,k))
        idx=idx[np.lexsort((attempts[idx],who[idx]))]
        ids=who[idx].reshape(-1,k)
        if not np.all(ids==ids[:,:1]) or not np.all(attempts[idx].reshape(-1,k)==np.arange(1,k+1)):
            raise ValueError('An actual consecutive play prefix changed')
        target=y[idx].reshape(-1,k,12)
        x=(shocks[idx]/scale).reshape(target.shape)
        earlier=historic['panels'][str(k)]
        profile=original.summarize(*original.loss_grid(op,target,x))
        if any(earlier[key]!=val for key,val in profile.items()) or len(ids)!=earlier['players']:
            raise ValueError('Original held-out grid or whole-player interval did not reproduce')
        original_vote=classification(profile,earlier['floor_share'])
        results={}
        for i,(scenario,total) in enumerate(SCENARIOS):
            out=directory/f'{k}-{scenario}.json'
            saved=read(out) if out.exists() else dict(review=review,plays=k,scenario=scenario,votes=[])
            if (saved['review'],saved['plays'],saved['scenario'])!=(review,k,scenario) or len(saved['votes'])>total:
                raise ValueError('Different checkpoint identity')
            for draw in range(len(saved['votes']),total):
                trial=made(model,target,x,scenario,np.random.default_rng([43194,k,i,draw]))
                result=original.summarize(*original.loss_grid(op,trial,x))
                saved['votes'].append(classification(result,(trial==0).mean()))
                atomic(out,saved)
            files[out.name]=filehash(out)
            results[scenario]=sim.frequency(Counter(saved['votes']),total)
        clean=all(v['valid']>=.95*v['total'] and v['upper95']<=.05 for v in results.values())
        reading='kept' if original_vote=='met' and clean else 'gone' if original_vote=='missed' else 'could not say'
        cells[str(k)]=dict(original=earlier,controls=results,reading=reading)
    verdicts={cells[k]['reading'] for k in ('2','4')}
    joint='kept' if verdicts=={'kept'} else 'gone' if verdicts=={'gone'} else 'could not say'
    return dict(decision=joint,cells=cells,local_files=files)
