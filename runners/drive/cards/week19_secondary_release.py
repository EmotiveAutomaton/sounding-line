"""Week 19, MB–MG. Design check dated 28 December 2026.
Lessons 2, 3 and 5 and Controls 6. Leakage inflates null calls and noise hides
plants. Test constructed rivals and recoveries independently. Fail closed on
source drift, a missing condition or disagreement. No partial release.
"""

import json
from .week19_secondary import win,timing
from .week19_release import STAGE,install,read,sha,need,PUB
def report(rows):
    peer=rows['win']['banks']['peer']
    lower=rows['win']['banks']['lower']
    need(not peer['qualified'] and lower==dict(qualified=False,reason='support') and
         rows['timing']['whole_days'],'Changed eligibility')
    line=' | '.join(map(str,peer['counts']))
    return f"""# W19-SPILL-1 · Intervening wins and newcomer feedback

## 1. Question and claim

Would a win against a much lower-rated opponent leave more of the short-term change than a win against a peer? Is a newcomer more responsive to reliable feedback in the first four posts than in posts ten through twenty?

## 2. Sources and form

Class O, Lichess open database, July 2026, CC0 1.0. The three-game sequence uses a loss, a win and a return against three different opponents. The analysis fixes the original player universe. The secondary rule defines a lower-rated opponent as at least 200 points below the player. A peer is at or above the player's rating. We excluded the intermediate gap. These cutoffs operationalize a secondary question and have no separate confirmatory weight.

Class S, the five Stack Exchange dumps on W. The sequence check linked accounts across sites before counting first posts. It retained the whole AccountId universe. Neither the content nor a participant breakdown is released.

## 3. Calibration and timing

We matched losses within player, pregame rating decile, time control, type of intervening win and lag band. The three games had to occur in order on the same UTC day, with at least a minute on each transition and at most thirty minutes from loss end to the third start. The lower-rated condition did not have eleven independent contributors in every required lag. It was withheld before estimation.

For the peer condition, the table counts calls per 200 simulated panels. Limits are 10 per null, 18 pooled and monotone recovery with at least 185 calls at 0.25 and a decreasing lag profile.

| Stationary | Reversed | 0.15 | 0.25 | 0.40 |
|---:|---:|---:|---:|---:|
| {line} |

All five vote streams use whole calendar days for up and down votes. Millisecond post times cannot place same-day votes before the next post. A prior-day-only rule would change the feedback window. The archive has been asked to check the timing semantics and historical groups.

## 4. Estimate and interval

**Withheld.** Neither win condition qualified. The newcomer comparison lacks an authenticated feedback time and a reconciled historical partition. No human contrast or interval follows from these checks. The [one-step comparison](W19-SPILL-1-pace.md) stands separately.

## 5. Independent check

The [verifier](../../../runners/drive/cards/week19_secondary.py) rechecked matching, independent support and decision counts against the frozen banks and confirmed the five timing flags. No secondary human estimate was made. [Table](../../../results/phase_2_4_stage_15/WEEK19/SPILL_SUPPORT.json)

## 6. What changes in ToMpathy

No change to how a win resets an inferred state or how feedback affects a new participant.

## 7. Hard limit

Winning and returning are selected behaviors. A reliable answer needs more supported sequences and a sensitive measurement. The voting comparison additionally needs evidence of feedback available at the decision. Final reception cannot establish that order.
"""
def main():
    data=dict(win=win(),timing=timing())
    text=report(data)
    table=STAGE/'SPILL_SUPPORT.json'
    install(table,json.dumps(data,indent=2,sort_keys=True,allow_nan=False)+'\n')
    target=PUB/'W19-SPILL-1-secondary.md'
    install(target,report(read(table)))
    print(sha(table),sha(target))
if __name__=='__main__':main()
