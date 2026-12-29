"""Week 19, MB–MG. Design check dated 28 December 2026.
Lessons 2, 3 and 5 and Controls 6. Leakage inflates null calls and noise hides
plants. Test constructed rivals and recoveries independently. Fail closed on
source drift, a missing condition or disagreement. No partial release.
"""

import json
import numpy as np
from .week19_release import PUB,STAGE,read,sha,need,install,LOCAL
from .week19_secondary import check
from .week19_chess_cal import read_frame

def collect():
    path=LOCAL/'minimum-coverage'
    data,pin=check(path.name)
    mask=path/'work/inclusion.npy'
    need(data['mask']==sha(mask) and data['support'],'Coverage')
    n,t,g,bins=read_frame()
    ok=np.load(mask,allow_pickle=False)
    need(ok.shape==g.shape and all(len(np.unique(g[(bins==j)&ok]))>=11 for j in range(3)),'Independent support')
    out=read(path/'RESULT.json')
    scores=np.asarray(out['tests'])
    need(scores.shape==(200,5) and np.isfinite(scores).all(),'Series')
    counts=[sum(a>1.959963984540054 for a in row) for row in scores.T.tolist()]
    a,b,u,v,w=counts
    eligible=max(a,b)<=10 and a+b<=18 and u<=v<=w and v>=185
    need(not eligible and not out['eligible'] and counts==out['decision']['counts'],'Revisit risk evaluation')
    return dict(terminal=pin,counts=counts,eligible=eligible,scored=False)

def report(x):
    show=' | '.join(map(str,x['counts']))
    return f"""# W19-SPILL-1 · Variation in annotated minimum evaluations

## 1. Question and claim

Is play after an acute loss more variable than after being outplayed? We checked whether the available game summary could detect this change.

## 2. Source, sample and form

Class O. [Lichess open database](https://database.lichess.org/), July 2026, CC0 1.0. We retained the complete account roster, the original loss matches, and the observation mask. Both previous and subsequent games had to have annotations and the same focal color across both sides of each pair. We read availability without scoring the recorded minima.

## 3. Calibration and confound rivals

Calls per 200 synthetic panels. The proposed measure was the squared deviation of the game minimum from the pre-event center, in units of pre-event dispersion. The simulation maintained player effects, serial dependence, time of day and the observed availability pattern. Recovery requires decreasing lag estimates, at least 185 calls at 0.25 and monotone power. Limits are 10 per null and 18 combined.

| Stationary | Lead | 0.15 | 0.25 | 0.40 |
|---:|---:|---:|---:|---:|
| {show} |

## 4. Estimate and interval

**Withheld.** The calibration failed. There is no measured human contrast or interval for this endpoint.

## 5. Independent check

A second calculation checked the original match indices and annotation support across all three lags and recounted the saved test statistics. No human score was eligible for replay. [Table](../../../results/phase_2_4_stage_15/WEEK19/SPILL_MINIMUM.json) · [Verifier](../../../runners/drive/cards/week19_minimum_release.py)

## 6. What changes in ToMpathy

No risk parameter update. The [pace comparison](W19-SPILL-1-pace.md) has its own controls.

## 7. Hard limit

The minimum is recorded from White’s perspective. It cannot reconstruct the trajectory of advantages for both players. Annotation coverage also selects games. A definition based on game minima alone requires its own successful control bank.
"""
def main():
    data=collect()
    dst=STAGE/'SPILL_MINIMUM.json'
    install(dst,json.dumps(data,sort_keys=True,indent=2)+'\n')
    out=PUB/'W19-SPILL-1-minimum.md'
    install(out,report(read(dst)))
    print(sha(dst),sha(out))
if __name__=='__main__':main()
