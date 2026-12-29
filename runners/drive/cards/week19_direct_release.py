"""Week 19, MB–MG. Design check dated 28 December 2026.
Lessons 2, 3 and 5 and Controls 6. Leakage inflates null calls and noise hides
plants. Test constructed rivals and recoveries independently. Fail closed on
source drift, a missing condition or disagreement. No partial release.
"""

from .week19_release import install,PUB,STAGE,LOCAL,b,rc,sha,read,need
from .week19_direct_primary import controls
from .week19_wash_direct import LABELS
import json
import numpy as np
TITLES={'tonic':'Drug minus placebo, raw baseline pupil','serial':'Reduction in signed choice persistence',
        'decision':'Decision pupil against uncertainty','feedback':'Feedback pupil against uncertainty',
        'carry':'Attenuation of the previous feedback interaction'}
def collect(k):
    auth=controls(k)
    results=[]
    pins=[]
    for name in ('primary','check'):
        p=LOCAL/('wash-direct-'+name+'-'+k)
        receipt=rc.local(p.name)
        pins.append(receipt['terminal'])
        need(read(p/'REVIEW.json')['parameters']['check']==auth,'Approved controls')
        results.append(read(p/'RESULT.json'))
    a,c=results
    need(a['n']==c['n']==read(LOCAL/('history-'+k)/'RESULT.json')['n'] and
         a['support']==c['support'] and a['target']==c['target']=='universe','Roster')
    need(set(a['summary'])==set(c['summary'])==set(auth['endpoints']),'Endpoints')
    n=a['n']
    u=frozenset(range(n))
    seen=(u,)
    need(b.gate.strict(u,seen,[u]),'Full-history release')
    output={}
    with b.gate.support()as (_,ind,forms):
        for what in auth['endpoints']:
            v=np.asarray(a['summary'][what])
            check=np.asarray(c['summary'][what])
            need(np.isfinite(v).all()and v[1]<=v[0]<=v[2]and np.max(abs(v-check))<1e-8
                 and np.array_equal(np.sign(v),np.sign(check)),'Independent parity')
            mu,lo,hi=map(float,v)
            table=[(1,'summary',[ind.Entry(dict(n=n,estimate=mu,lower=lo,upper=hi),u)])]
            gate=forms.choose(dict(fine=[],coarse=[],summary=table),u,seen)
            double,_=ind.decide(table,u,seen)
            need(gate==double and len(gate.get('summary',[]))==1,'R48')
            output[what]=gate['summary'][0]
    return dict(control=auth,verified=output,receipts=pins,observations=a['support'])
def report(table):
    cal=[];quant=[]
    for src,title in [('c1','C1'),('urai','Urai')]:
        rec=table[src]
        for key,values in zip(LABELS[src],rec['control']['totals']):
            got=key in rec['verified']
            cal.append('| '+TITLES[key]+' | '+' | '.join(map(str,values))+(' | pass |'if got else ' | held |'))
            if got:
                row=rec['verified'][key]
                value,lo,hi=[row[t]for t in ('estimate','lower','upper')]
                direction='positive' if lo>0 else 'negative' if hi<0 else 'unresolved'
                quant.append(f"| {title} | {TITLES[key]} | {value:.7g} | [{lo:.7g}, {hi:.7g}] | {row['n']} | {rec['observations']} | {direction} |")
    def show(lines):return '\n'.join(lines)
    return f"""# W19-WASH-1 · Direct measures

## 1. Question and claim

Does atomoxetine raise baseline pupil size and reduce previous-choice persistence? Does decision or feedback dilation track uncertainty, with higher tonic pupil weakening the feedback effect on the next choice? Positive numbers follow those predictions. These are descriptive comparisons.

## 2. Source, sample and form

Class P. [de Gee et al.](https://zenodo.org/records/16779024) and [Urai, Braun and Donner](https://doi.org/10.6084/m9.figshare.4300043.v8), CC BY 4.0. We derived trial histories, participant coefficients and new summaries. Every released measure includes the whole subject roster. People receive equal weight. The two samples and their scales are distinct.

## 3. Synthetic calibration and confound controls

Calls per 200 simulations. Drift includes practice and response time. Shift preserves circular order within runs. The limits are 10 calls per null and 18 combined. Recovery must reach 180 at 0.30 and must not fall at a larger dose.

| Measure | Drift | Shift | 0.25 | 0.30 | 0.40 | Decision |
|---|---:|---:|---:|---:|---:|---|
{show(cal)}

## 4. Estimates and 95% intervals

Studentized intervals use 2,000 draws of whole participants. C1 measures original pupil units and the difference in signed choice coefficients. Urai uses standardized negative absolute coherence for uncertainty. Attenuation reverses the sign of the prior baseline by prior feedback coefficient for the next switch.

| Source | Measure | Estimate | Interval | People | Trials | Reading |
|---|---|---:|---:|---:|---:|---|
{show(quant)}

## 5. Independent check

The second reader rebuilt trial order, exclusions, lags and scores from the source. Singular-value projection agreed with pivoted QR on signs, estimates and both interval endpoints to 0.00000001. Both whole-roster disclosure implementations agreed. [Table](../../../results/phase_2_4_stage_15/WEEK19/WASH_DIRECT.json) · [Generator](../../../runners/drive/cards/week19_direct_release.py) · [Control and estimand plan](../../design/stage-15/week19/WASH_DIRECT.md).

## 6. What changes in ToMpathy

No parameter update. Keep decision-time uncertainty distinct from the effect of feedback on a later choice. See also the [separate interaction estimates](W19-WASH-1.md).

## 7. Hard limit

**Descriptive.** A shift within a run largely preserves a visit mean. The drift control therefore matters for the treatment comparison. A row marked held has no human estimate because its controls failed. Only a separately validated instrument could reopen it. The [C1b hold](W19-WASH-1-hold.md) remains in place. Neither concurrent associations nor the cross-visit difference establishes a learning mechanism.
"""
def main():
    target=STAGE/'WASH_DIRECT.json'
    install(target,json.dumps({k:collect(k)for k in ('c1','urai')},indent=2,sort_keys=True,allow_nan=False)+'\n')
    output=PUB/'W19-WASH-1-direct.md'
    install(output,report(read(target)))
    print(sha(target),sha(output))
if __name__=='__main__':main()
