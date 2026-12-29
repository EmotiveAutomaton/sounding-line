"""Week 19, MB–MG. Design check dated 28 December 2026.
Lessons 2, 3 and 5 and Controls 6. Leakage inflates null calls and noise hides
plants. Test constructed rivals and recoveries independently. Fail closed on
source drift, a missing condition or disagreement. No partial release.
"""

import json
import numpy as np
from .week19_release import PUB,STAGE,LOCAL,install,b,rc,read,sha,need,F
from .week19_holds import recount
from .week19_chess_cal import read_frame
from .week19_clocks import TOTAL

LABELS={'early':'Opening pace after 1 to under 5 minutes',
        'gradient':'Early minus 15 to 30 minutes',
        'strict':'Early pace with both elapsed bounds met',
        'lead':'Previous game placebo across lags'}
def parity(a,c):
    need(a['human_fold'] and c['human_fold'] and not a['release'] and not c['release'],'Evaluation')
    need(a['n']==c['n'] and a['target']==c['target']=='universe','Universe')
    need(set(a['summary'])==set(c['summary'])==set(LABELS),'Contrasts')
    for k in ['pretrend_adjusted','decreasing']:
        need(isinstance(a[k],bool) and a[k]==c[k],'Pretrend or lag mismatch')
    for k in LABELS:
        first,second=[np.asarray(x['summary'][k],float) for x in [a,c]]
        need(first.shape==second.shape==(3,) and np.all(np.isfinite(first)) and first[1]<=first[2]
             and np.all(np.sign(first)==np.sign(second)) and max(abs(first-second))<1.e-8,'Interval mismatch')
    need(abs(a['z']-c['z'])<1.e-8 and np.sign(a['z'])==np.sign(c['z'])==np.sign(a['summary']['early'][0]),
         'Primary statistic mismatch')

def collect():
    controls=recount('chess-cal-pace')
    need(controls['pass_gate'] and controls['arm']=='SPILL-1-a1','Control')
    tags=['chess-clocks','chess-layout','chess-match','chess-whole-history','chess-pace',
          'check-pace-source','check-pace-clock']
    terms={tag:rc.local(tag)['terminal']for tag in tags}
    def result(tag):return read(LOCAL/tag/'RESULT.json')
    a,c,clock=[result(tag)for tag in tags[-3:]]
    parity(a,c)
    history=result('chess-whole-history')
    n,matches,_,_=read_frame()
    need(history['eligible'] and not history['matched_candidates'] and
         n==history['n']==a['n']==clock['universe'] and 'a1' in F['forms']['W19-SPILL-1']['sources'],
         'Full edition and history')
    need(clock['exact'] and clock['verified_games']==TOTAL==result('chess-clocks')['games']
         and clock['verified_rows']==len(np.unique(matches[:,:,[1,3]]//2))>0,'Raw replay')
    u=frozenset(range(n))
    need(b.gate.strict(u,(),[u]),'Partition floor')
    output={}
    with b.gate.support() as (_,second,forms):
        for k in LABELS:
            mu,lo,hi=map(float,a['summary'][k])
            vals=dict(n=n,estimate=mu,lower=lo,upper=hi)
            if k=='early':
                vals.update(z=float(a['z']),pretrend_adjusted=a['pretrend_adjusted'],decreasing=a['decreasing'])
            tab=[(1,'summary',[second.Entry(vals,u)])]
            main=forms.choose(dict(fine=[],coarse=[],summary=tab),u,())
            alt,_=second.decide(tab,u,())
            need(main==alt and len(main.get('summary',[]))==1 and main['summary'][0]==vals,'R48')
            output[k]=main['summary'][0]
    return dict(source='July 2026',form='summary',target='universe',controls=controls,
                receipts=terms,games=TOTAL,draws=2000,verified=output)

def report(data):
    rows=data['verified']
    primary=rows['early']
    n=primary['n']
    tab='\n'.join(f"| {label} | {rows[k]['estimate']:+.8g} | [{rows[k]['lower']:+.8g}, {rows[k]['upper']:+.8g}] |"
                 for k,label in LABELS.items())
    control=' | '.join(map(str,data['controls']['counts']))
    diff=('The prior-game check triggered subtraction of the previous difference from the subsequent one.'
          if primary['pretrend_adjusted'] else 'The prior-game check did not trigger subtraction.')
    decay=('The three point estimates decrease in order.' if primary['decreasing'] else
           'The three point estimates do not decrease in order.')
    return f"""# W19-SPILL-1 · Opening pace against another opponent

## 1. Question and claim

After losing from an even or better position, does a player move faster against another opponent than after losing from far behind? The registered prediction requires a positive difference of at least 0.020 standard deviations and decay with time. This report covers pace only. The family decision belongs to the five-test Holm calculation.

## 2. Source, sample and whole-universe form

[Lichess open database](https://database.lichess.org/), July 2026, CC0 1.0, Class O. Both readers covered {data['games']:,} games. Each contrast averages over all {n:,} player accounts. An account with no eligible match contributes zero. This measures a population shift and includes the probability of having a match.

We oriented the evaluation to the losing side. Acute losses ended normally at or above −50 centipawns before the loss or by flag while ahead. Controls ended normally at or below −300. We matched within player, time control, pregame rating decile and elapsed band without reusing losses. Consecutive starts had to be untied, on the same UTC day for the loss and return, against different opponents, with base times of at most 300 seconds. We subtracted elapsed play reconstructed from both final clocks and increments. The strict sensitivity additionally requires the start gap to exceed the maximum playable duration.

## 3. Synthetic calibration and confound rivals

Calls per 200 panels on the matched chronology. The first simulation preserves serial dependence, player differences and diurnal variation. The second tests the prior game. Recovery requires a decreasing pattern across the three lags with an eight-minute decay time. Limits are 10 calls per null, 18 combined and at least 185 recoveries at 0.25 with monotone power.

| Stationary | Prior game | 0.15 | 0.25 | 0.40 |
|---:|---:|---:|---:|---:|
| {control} |

## 4. Estimates and 95% intervals

Acute minus outplayed, in units of the preceding games’ standard deviation. Pace is minus the natural log of one plus mean seconds spent on the focal player's second through fifth moves, correcting for increments. A positive contrast means faster play. Intervals use 2,000 whole-player bootstrap draws. The lead rule requires a two-sided significant difference exceeding one quarter of the absolute subsequent contrast. {diff} {decay}

| Whole-roster contrast | Estimate | 95% interval |
|---|---:|---:|
{tab}

## 5. Independent check

A second tokenizer reread the original game file and reproduced every opening clock used. A separate reader rebuilt eligibility, chronological matches and estimates. All matched loss identities agreed. Signs, test statistics and interval endpoints agreed within 0.00000001. Two release implementations agreed on the whole-roster form. [Table](../../../results/phase_2_4_stage_15/WEEK19/SPILL_PACE.json) · [Verifier](../../../runners/drive/cards/week19_chess_release.py)

## 6. What changes in ToMpathy

No parameter change. Opening speed alone does not establish aggression, emotion or an intention to resign.

## 7. Hard limit

The opponent changes, but the player chooses whether to return. The adjusted clock estimates elapsed time. The strict comparison bounds overlap. Neither distinguishes selection from a continuing state. A minimum in White’s perspective cannot recover both players’ evaluation paths, and normal termination does not identify a voluntary resignation. The intervening-win question needs a separate three-game design. The [other sources](W19-SPILL-1-hold.md) have their own tests.
"""
def main():
    dst=STAGE/'SPILL_PACE.json'
    install(dst,json.dumps(collect(),sort_keys=True,indent=2,allow_nan=False)+'\n')
    out=PUB/'W19-SPILL-1-pace.md'
    install(out,report(read(dst)))
    print(sha(dst),sha(out))
if __name__=='__main__':main()
