"""SET2 within-player shuffled ratings across the registered game panels.

DESIGN CHECK (2026-12-04). Lessons §§3–5. A timing-dependent predictive gain
may be lower after the within-player shuffle. The null retains each player's
observed ratings in the panel and keeps rewards and trial positions fixed.
The original bounds define met, missed, undecided and unsupported. Personal
levels can repeat even after removing the order of ratings.
"""
from collections import Counter
from pathlib import Path

import numpy as np

from runners.stage14.common import atomic, filehash, read
from . import week9_r40 as common, week9_phone as phone, week9_block2_game as game
from . import week9_phone_controls as shuffle

UNIT='SET2-NUL10-within-player'


def design(original,parent):
    record=common.gear.ROOT/parent/'execute_SUMMARY.json'
    return common.design(original['source'],[*original['inputs'],Path(__file__),
                         Path(shuffle.__file__),record],original['expected'],45000,12.,requires=[parent])


def permutation(ratings, groups, draw, panel):
    rng=np.random.default_rng([40,draw,panel])
    return shuffle.permute(ratings.ravel(),groups,rng).reshape(ratings.shape)


def fixture():
    ids=np.array([0,0,1]); y=np.array([[1.,2.],[3.,np.nan],[5.,6.]])
    groups=shuffle.outcome_groups(np.repeat(ids,2),y.ravel())
    moved=permutation(y,groups,1,1)
    assert np.array_equal(np.isnan(moved),np.isnan(y))
    for k in np.unique(ids):
        assert np.array_equal(np.sort(moved[ids==k],axis=None),np.sort(y[ids==k],axis=None),equal_nan=True)
    assert np.array_equal(moved,permutation(y,groups,1,1),equal_nan=True)
    return dict(registered_player_margins=True,fixed_missing_ratings=True,repeat_draw_reproducible=True)


def votes(models):
    return {model+' / '+decision:v['verdict'] for model,data in models.items()
            for decision,v in data['decisions'].items()}


def run(directory,counts,panels,rate,fit,parent):
    truth=read(common.gear.ROOT/parent/'execute_SUMMARY.json')
    frames={}; groups={}; controls={}
    for label,plays,ids,attempts in panels:
        x,y,sign=phone.history(plays,rate)
        controls[label]=game.control(y,x[:,:,2])
        counts[label]=dict(people=len(np.unique(ids)),plays=len(plays),ratings=y.size)
        frames[label]=(ids,attempts,y,x,sign)
        if label!='four_or_more':
            groups[label]=shuffle.outcome_groups(np.repeat(ids,y.shape[1]),y.ravel())
    if counts!=truth['counts'] or not all(np.isclose(controls[k],truth['control'][k],rtol=1e-12,atol=1e-12) for k in controls):
        raise ValueError('Original game panel counts or reward control differ')
    repeat_ids,_,repeat_y,_,_=frames['repeat']
    four=np.bincount(repeat_ids)[repeat_ids]>=4
    four_ids,_,four_y,_,_=frames['four_or_more']
    if not (np.array_equal(repeat_ids[four],four_ids) and np.array_equal(repeat_y[four],four_y,equal_nan=True)):
        raise ValueError('The four-play panel differs from its original repeat-play subset')
    baseline={}
    for label,(ids,attempts,y,x,sign) in frames.items():
        models=fit(label,ids,attempts,y,x,sign)
        baseline.update(votes(models))
    if baseline!=votes(truth['readings']):
        raise ValueError('Original registered and descriptive decisions differ before shuffling')
    tally={k:Counter() for k in baseline}
    progress=directory/'SHUFFLE_PROGRESS.json'
    review=filehash(directory/'LOCAL_REVIEW.json')
    completed=0
    if progress.exists():
        previous=read(progress)
        completed=previous['completed_shuffles']
        if not (previous['review']==review and 0<=completed<=200 and set(previous['tallies'])==set(tally)
                and all(sum(v.values())==completed for v in previous['tallies'].values())):
            raise ValueError('Stored shuffle checkpoint has different inputs or counts')
        tally={k:Counter(v) for k,v in previous['tallies'].items()}
    for draw in range(completed+1,201):
        changed={}
        for panel,label in enumerate(('heldout_first','repeat')):
            ids,_,y,_,_=frames[label]
            changed[label]=permutation(y,groups[label],draw,panel)
        changed['four_or_more']=changed['repeat'][four]
        outcomes={}
        for label,(ids,attempts,y,x,sign) in frames.items():
            outcomes.update(votes(fit(label,ids,attempts,changed[label],x,sign)))
        if set(outcomes)!=set(tally):
            raise ValueError('A shuffle changed the registered comparison roster')
        for key,value in outcomes.items():
            tally[key][value]+=1
        atomic(progress,dict(review=review,completed_shuffles=draw,target=200,tallies=tally))
    comparisons={k:dict(parent=v,by_verdict=dict(tally[k]),same_as_parent=tally[k][v]) for k,v in baseline.items()}
    return common.finish(directory,dict(people=counts['repeat']['people'],plays=counts['repeat']['plays'],draws=200,
                         panels={k:counts[k] for k in frames}),dict(fixture(),unshuffled_decisions_reproduced=True,
                         group_reward_checks=controls),dict(comparisons=comparisons))
