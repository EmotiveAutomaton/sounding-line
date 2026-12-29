"""Week 19, MB–MG. Design check dated 28 December 2026.
Lessons 2, 3 and 5 and Controls 6. Leakage inflates null calls and noise hides
plants. Test constructed rivals and recoveries independently. Fail closed on
source drift, a missing condition or disagreement. No partial release.
"""

"""Protocol MC. The integrity check stops when a new arm needs a score."""
from .week19_release import LOCAL,STAGE,need,read,sha,install,PUB,rc
from .week19_run import R
from .week19_holds import recount
from . import week19_holm_check as double
from scipy.special import ndtr
import numpy as np
import json

SLOTS=['DERIVE-1','SPILL-1','MEANING-1','MODEL-1','LAUGH-1']
def adjust(p):
    x=np.array(p,float)
    need(x.shape==(5,) and np.isfinite(x).all() and ((x>=0)&(x<=1)).all(),'Family')
    index=np.argsort(x,kind='stable')
    ans=np.ones(5)
    ans[index]=np.minimum(1.,np.maximum.accumulate(x[index]*np.arange(5,0,-1)))
    return ans.tolist()
def fixture():
    targets=[[.01,.02,.025,.3,1.],[.009,.009,1.,1.,1.],[1.]*5,[0.,1.,.2,1.,.5]]
    for x in targets:need(adjust(x)==double.closed_test(x),'Closed testing')
    need(abs(adjust(targets[0])[2]-.08)<1.e-13 and adjust(targets[3])[0]==0.,'Known answer')
    return True

def lab_hold():
    item=recount('rays-cal-el')
    need(not item['pass_gate'],'Everyday Life has qualified and needs a human evaluation')
    return item

def lab_report(x):
    table=' | '.join(map(str,x['counts']))
    return f"""# W19-DERIVE-1 · Everyday emotion ratings

## 1. Question and claim

Does a set of reusable emotion directions predict ratings from unseen people better than a continuous factor representation? This comparison addresses the rating instrument separately from voice and need cues.

## 2. Source, sample and form

[Emotions in Everyday Life](https://osf.io/h2jp3/), Class P, local tests only. The simulation uses the full person roster with the availability pattern across 18 rating columns. The original column spelling was retained. No item values or individual estimates are released.

## 3. Synthetic calibration and rivals

The table counts calls per 200 panels. The nulls test a continuous world and permutation within person. The planted world mixes twelve directions. The measured rule requires a held-out density improvement and stable training directions. Limits are 10 calls per null and 18 combined, with monotone recovery and at least {x['minimum']} calls at {x['primary']}.

| Continuous | Shuffled | 0.15 | 0.25 | 0.40 |
|---:|---:|---:|---:|---:|
| {table} |

## 4. Estimate and interval

**Withheld.** The control bank failed. No human estimate or interval was calculated.

## 5. Independent check

The verifier rehashed 200 saved records and independently counted threshold crossings. No human score was eligible for replay. [Table](../../../results/phase_2_4_stage_15/WEEK19/DERIVE_EL.json) · [Verifier](../../../runners/drive/cards/week19_holm.py)

## 6. What changes in ToMpathy

No change to the number of emotion directions or the interpretation of intensity.

## 7. Hard limit

This is a measurement failure. It does not resolve which representation people use. The [other four designs](W19-DERIVE-1-hold.md) retain their separate controls.
"""
def compute():
    fixture()
    need(R['m']==5 and R['holm']==SLOTS and R['alpha']==.05,'Registration')
    verified=read(LOCAL.parent/'local-review-01/REPLAY.json')
    need(sha(LOCAL.parent/'local-review-01/REPLAY.json')=='023266d640651b57f01a329c7d425598b7067b11192059b35f3f19764b10f79c','Replay')
    expected={name:pin for name,pin in verified['sha256'].items()if name.endswith('.json')}
    for k,pin in verified['sha256'].items():
        need(sha((STAGE if k.endswith('.json') else PUB)/k)==pin,'Report changed')
    expected['AUDIT_CONTROLS.json']='5f5719b91a7d92ec43e3635a4198c34ac00859ca30b141258e980b1f86f24bbe'
    need(sha(STAGE/'AUDIT_CONTROLS.json')==expected['AUDIT_CONTROLS.json'],'Audit')
    expected['SPILL_MINIMUM.json']='423a4b272f60f215fd04ed9a7d64c72f9219468c59bf3dea78597c1d12ada961'
    need(sha(STAGE/'SPILL_MINIMUM.json')==expected['SPILL_MINIMUM.json'] and
         not read(STAGE/'SPILL_MINIMUM.json')['eligible'],'Additional score required')
    el=lab_hold()
    install(STAGE/'DERIVE_EL.json',json.dumps(el,sort_keys=True,indent=2,allow_nan=False)+'\n')
    install(PUB/'W19-DERIVE-1-everyday.md',lab_report(read(STAGE/'DERIVE_EL.json')))
    expected['DERIVE_EL.json']=sha(STAGE/'DERIVE_EL.json')
    for k in SLOTS[:4]:
        rows=read(STAGE/(k+'_CONTROLS.json'))
        need(all(row['pass_gate']==(label=='SAPA')for label,row in rows.items()),'Review holds')
    need(not read(LOCAL/'history-sd/RESULT.json')['eligible'],'History')
    need(read(STAGE/'LAUGH-1_CONTROLS.json')['qualified']==[],'Review modes')
    pos=read(STAGE/'SPILL_PACE.json')
    need(pos['controls']['pass_gate'] and pos['target']=='universe','Approved')
    early=pos['verified']['early']
    z=float(early['z'])
    need(np.isfinite(z),'Eligible position')
    # Each unavailable test remains at one. A single admitted cohort has unit weight.
    p=[1.,float(2*ndtr(-abs(z))),1.,1.,1.]
    mult=adjust(p)
    ref=read(LOCAL/'check-pace-source/RESULT.json')
    independent=double.independent(ref['z'])
    need(np.max(np.abs(np.asarray((p,mult))-independent))<1.e-8 and
         np.array_equal(np.asarray(mult)<=.05,np.asarray(independent[1])<=.05),'Holm implementations')
    joint=early['estimate']>=.020 and early['lower']>0 and early['decreasing'] and mult[1]<=R['alpha']
    contrary=early['upper']<0 and mult[1]<=R['alpha']
    result='pace criteria met' if joint else 'against' if contrary else 'missed'
    return dict(positions=SLOTS,m=5,alpha=.05,verified=True,inputs=expected,qualified=[[],['a1'],[],[],[]],
                raw=p,adjusted=mult,decisions=['withheld',result,'withheld','withheld','withheld'],
                full_claims_met=0,from_print=0)
def report(data):
    rows=[]
    for k,arm,p,q,s in zip(data['positions'],data['qualified'],data['raw'],data['adjusted'],data['decisions']):
        rows.append(f"| {k} | {', '.join(arm) or 'none'} | {p:.8g} | {q:.8g} | {s} |")
    lines='\n'.join(rows)
    return f"""# W19-CHECK19-holm · Family decision

## 1. Question and claim

Which registered predictions satisfy their error control and measurement conditions? Five positions were fixed before scoring. The descriptive studies and earlier publications have no position.

## 2. Sources and whole-universe form

Only the July Lichess opening-pace comparison supplied an eligible estimate. Its normalized weight is one. Each unsupported position retains probability one for multiplicity accounting. These entries carry no measured effect.

## 3. Calibration and competing explanations

See the independent arm reviews for [emotion directions](W19-DERIVE-1-hold.md), [everyday ratings](W19-DERIVE-1-everyday.md), [carryover](W19-SPILL-1-hold.md), [secondary checks](W19-SPILL-1-secondary.md), [meaning](W19-MEANING-1-hold.md), [traits](W19-MODEL-1-hold.md) and [laughter](W19-LAUGH-1-hold.md). A successful simulation could not override a disclosure hold or a missing measurement.

## 4. Estimate and 95% interval

The [pace report](W19-SPILL-1-pace.md) gives the released estimate, interval and prior-game rule. Two-sided probabilities use the player-cluster standard error. The table applies Holm at 0.05. A positive pace claim also requires a lower bound above zero, a difference of at least 0.020 SD and a decreasing lag profile.

| Position | Cohort | Unadjusted | Adjusted | Decision |
|---|---|---:|---:|---|
{lines}

## 5. Independent check

A separate module computed two-sided tail areas from the second estimator and tested all 31 nonempty intersections. It agreed with the ordered step-down implementation on the five decisions and probabilities within 0.00000001. [Record](../../../results/phase_2_4_stage_15/WEEK19/HOLM.json) · [Independent module](../../../runners/drive/cards/week19_holm_check.py)

## 6. What changes in ToMpathy

No parameter change. One eligible measure cannot establish every part of a multi-source prediction.

## 7. Hard limit

No full multi-part prediction was verified. Four positions lack an admitted comparison. They provide no evidence for a null effect. This family contains our own archive tests only. No published result counts toward it.
"""
def main():
    data=compute()
    path=STAGE/'HOLM.json'
    install(path,json.dumps(data,sort_keys=True,allow_nan=False,indent=2)+'\n')
    out=PUB/'W19-CHECK19-holm.md'
    install(out,report(read(path)))
    print(sha(path),sha(out))
if __name__=='__main__':main()
