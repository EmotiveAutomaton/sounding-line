"""Within-rater outcome shuffles of the commissioned SPD1 and SPD2 contrasts.

DESIGN CHECK (2026-12-04). Lessons read: LESSONS §§2–5.
Gates, null/alternative/direction: under the null, shuffling a rater's yes
decisions breaks their association with partner ratings. Under the alternative
the registered contrast may reproduce less often after shuffling. A shuffle
across raters increases the variance of personal yes counts. Keep those counts,
the partner lookup, and the missing positions fixed. The one-outcome follow-up
has no supported contrast; a within-rater shuffle cannot add a response.
Verdict bands per arm, exhaustive: a positive lower limit meets the registered
direction, a negative upper limit misses, and zero in the interval is undecided.
An incomplete bootstrap or unsupported original is reported separately.
"""
from collections import Counter
from pathlib import Path
import numpy as np

from runners.stage14.common import atomic, read
from . import week9_r40 as common, week9_r40_dating as dating, week9_dating_checks as checks

PARENTS={f'NUL10-{card}-within-rater':card+'-keyed' for card in ('SPD1','SPD2')}


def design(unit):
    parent=PARENTS[unit]
    card=parent.split('-')[0]
    dependencies=[parent]
    if card=='SPD1':
        dependencies.append('SPD1-followup-support')
    info=dating.design(card,parent)
    return common.design('Columbia keyed speed-dating archive, registered within-rater choice comparisons',
        [*info['inputs'],Path(__file__),Path(checks.__file__),
         *(common.gear.ROOT/n/'execute_SUMMARY.json' for n in dependencies)],
        info['expected'],3500,1.5,requires=dependencies)


def vote(model):
    value=model.get('first_minus_second')
    if value is None or model['requested_draws']!=model['valid_draws']:
        return 'unsupported'
    return 'met' if value['lo']>0 else ('missed' if value['hi']<0 else 'undecided')


def fixture():
    good=dict(first_minus_second={'lo':.1,'hi':.4},requested_draws=3,valid_draws=3)
    assert vote(good)=='met' and vote(good|dict(valid_draws=2))=='unsupported'
    assert vote(good|dict(first_minus_second={'lo':-.2,'hi':0}))=='undecided'
    assert vote(good|dict(first_minus_second={'lo':-.3,'hi':-.1}))=='missed'
    return dict(checks.fixture(),incomplete_bootstrap_separate=True)


def run(unit,directory,mode):
    parent=PARENTS[unit]
    card=parent.split('-')[0]
    source=dating.read_fields(card)
    model='night' if card=='SPD1' else 'model'
    baseline=read(common.gear.ROOT/parent/'execute_SUMMARY.json')['readings'][model]
    panel,terms=dating.choice_panel(card,source)
    panel=panel.dropna(subset=['iid','y',*terms]).reset_index(drop=True)
    panel=panel.loc[panel.groupby('iid').iid.transform('size')>=2].reset_index(drop=True)
    observed=dating.fit(panel,terms)
    if observed!=baseline:
        raise ValueError('Unshuffled whole-rater model differs from its archived output')
    follow=card=='SPD1'
    if follow:
        support=read(common.gear.ROOT/'SPD1-followup-support/execute_SUMMARY.json')
        if support['readings']['two_documented_outcomes']:
            raise ValueError('The follow-up now has a supported contrast and needs its registered reading')
    key='attractiveness minus shared interests' if follow else 'income minus consensus intelligence'
    choices=panel.y.to_numpy(dtype=float,copy=True)
    groups=list(panel.groupby('iid').indices.values())
    if sum(map(len,groups))!=baseline['occasions']:
        raise ValueError('Fitted roster differs from the original observation count')
    rng=np.random.default_rng(40)
    tally=Counter()
    for index in range(1,201):
        panel['y']=checks.shuffled(choices,groups,rng)
        tally[vote(dating.fit(panel,terms))]+=1
        atomic(directory/'SHUFFLE_PROGRESS.json',dict(completed_shuffles=index,target=200))
    original=vote(baseline)
    assert sum(tally.values())==200
    common.finish(directory,dict(people=baseline['people'],occasions=baseline['occasions'],draws=200),
        dict(fixture(),original_reproduced=True,followup_unsupported=follow),
        dict(comparisons={key:dict(parent=original,by_verdict=dict(tally),same_as_parent=tally[original])}))
