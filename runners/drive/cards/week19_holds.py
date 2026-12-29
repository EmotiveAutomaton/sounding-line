"""Week 19, MB–MG. Design check dated 28 December 2026.
Lessons 2, 3 and 5 and Controls 6. Leakage inflates null calls and noise hides
plants. Test constructed rivals and recoveries independently. Fail closed on
source drift, a missing condition or disagreement. No partial release.
"""

"""Reproduce only synthetic operating characteristics. No human outcome input."""
from .week19_run import R,LOCAL,STAGE,need,sha,read
from .week19_release import install,PUB
from .week19_reconcile import local
import json
INVENTORIES={
    'MODEL-1':{'SAPA':'model-cal-sd','Sun':'model-cal-sun','C2':'model-cal-c2',
               'C2b':'model-cal-c2b','C2c method check':'model-method-c2c'},
    'MEANING-1':{'ATUS':'meaning-atus-repair1','0063':'meaning-control-0063',
        '0075':'meaning-control-0075','bwr2a':'meaning-control-bw'},
    'DERIVE-1':{'VIVAE':'rays-cal-c3','EmoGator':'rays-cal-a2','bwr2a':'rays-cal-bw','CREMA-D':'rays-cal-crema'},
    'SPILL-1':{'Stack Exchange':'spill-sensitivity-stack','STAC':'spill-sensitivity-c4'}}
QUESTIONS={
    'MODEL-1':('Would distinguishing sister aspects improve prediction beyond five broad trait scores? The prediction was a gain in unseen respondents.',
      'Class P. SAPA uses CC0. The Sun survey has no stated licence and was used locally for tests. C2, C2b, C2c and bwr2a use CC BY 4.0. The laboratory check uses the repeated behaviors and distinguishes two reporters. The archive supplies no ten-aspect key there.',
      'The first control checks a five-domain world. The second checks an unrotated or common-slope rival. The laboratory row instead tests whether reporter differences can predict variation across situations.',
      'SAPA cleared its simulation, but the joint historical partition already contains an atom below the required floor. Adding the whole roster cannot repair it. Other tested designs failed the control screen. The diary lacks verified gender coding and a direct daily meaning endpoint.',
      'A complete history with admissible intersections is required for SAPA. The control failures require separately registered and validated measurements. Do not treat scores from two reporters as ten traits.'),
    'MEANING-1':('Does activity and company predict meaning at matched happiness? The registered comparison predicted higher meaning for required work than television and for chosen than assigned company.',
      'Class P. The US Bureau of Labor Statistics time-use files are public domain. OpenESM 0063 uses CC BY-NC 4.0 and remains local. OpenESM 0075 uses modified CC0 with no reidentification. Both need diaries use CC BY 4.0.',
      'The two controls simulate a hedonic world and a curved relation. ATUS uses the screened repeated-episode layout, preserving zero contribution in the full roster. The need diary is a proxy check only.',
      'The eligible masks did not pass both false-call limits and recovery. In the other diary, the life-satisfaction measure is static across days. It cannot identify the proposed daily contrast.',
      'A new design must resolve curvature and measurement error before estimating activity differences. The static measure needs an actual repeated endpoint.'),
    'DERIVE-1':('Do stable directions explain emotion vectors beyond a continuous low-rank rival? The prediction requires recovery of planted directions as well as stability across intensity.',
      'Class P. VIVAE, EmoGator v2, bwr2a and CREMA-D use separate speaker or diary layouts. VIVAE and CREMA-D remain on W. No audio, item text or participant records are included.',
      'The controls simulate isotropic structure and shuffled association. Detection requires the registered likelihood and stability conditions jointly.',
      'These four designs failed the direction recovery screen. This report covers only these four. A separate everyday-life check retains its own decision.',
      'No empirical ray count, switching mechanism or radial invariance follows from these simulations. Resolve recovery before evaluation.'),
    'SPILL-1':('Does an adverse event carry into an unrelated encounter? The prediction was a short-lived effect that declines across three time ranges.',
      'Class S. Five Stack Exchange dumps remained on W. Class P. The situated STAC edition under CC BY-NC-SA 4.0 also remained on W. Only simulation calls are tabulated.',
      'The controls simulate stationary skill with drift and a reverse-time lead. Each exposure opportunity receives an ideal matched neutral observation. STAC uses simulated minutes. A positive detection also requires the lag gradient.',
      'Even the favorable matching designs fell short. These are diagnostic simulations only. They do not open the observed comparisons or settle the independent July chess arm.',
      'A final vote score is not timestamped feedback. Trade dialogue order does not establish an elapsed minute scale or inventory at the decision. The newcomer reliability test remains separate.')}
def recount(tag):
    r=local(tag)
    data=read(LOCAL/tag/'RESULT.json')
    p=R['arms'][data['arm']]
    return dict(arm=data['arm'],doses=p['doses'],primary=p['gate_dose'],minimum=p['recovery'],
                counts=r['control'],pass_gate=r['eligible'],terminal=r['terminal'],review=r['review'])
def make(unit,rows):
    question,source,method,decision,limit=QUESTIONS[unit]
    lines=[]
    for name,r in rows.items():
        values=[str(r['counts'][0]),str(r['counts'][1])]
        recovery=', '.join(f'{dose:g} → {calls}'for dose,calls in zip(r['doses'],r['counts'][2:]))
        values.extend([recovery,str(r['minimum'])+' at '+str(r['primary']),'pass' if r['pass_gate'] else 'hold'])
        lines.append('| '+name+' | '+' | '.join(values)+' |')
    tab='\n'.join(lines)
    return f"""# W19-{unit} · Control and disclosure holds

## 1. Question and claim

{question}

## 2. Source, sample and whole-universe form

{source} Each registered target includes the full source roster. No human observation entered an evaluation fold for these rows.

## 3. Synthetic calibration and rival checks

{method} Each column counts calls in 200 simulations per setting. The maximum is 10 per null and 18 across both. Recovery may not fall as the simulated effect increases.

| Design | First null | Second null | Dose → calls | Minimum calls | Control |
|---|---:|---:|---|---|---|
{tab}

## 4. Primary estimate and interval

**Withheld.** {decision} No human estimate or confidence interval is available for these rows. This is a measurement decision with no directional verdict.

## 5. Independent check

A separate calculation verified every panel hash, recounted decisions from the saved statistics and applied all three limits. There was no human estimate to rebuild. See the [control table](../../../results/phase_2_4_stage_15/WEEK19/{unit}_CONTROLS.json) and [verification script](../../../runners/drive/cards/week19_holds.py).

## 6. What changes in ToMpathy

No change. A failed instrument cannot establish or disprove a behavioral prediction.

## 7. Hard limit

{limit}
"""
def main():
    local('history-sd')
    need(not read(LOCAL/'history-sd'/'RESULT.json')['eligible'],'History changed')
    local('meaning-layout')
    need(not read(LOCAL/'meaning-layout'/'RESULT.json')['diary_has_change'],'Diary changed')
    for unit,inputs in INVENTORIES.items():
        rows={label:recount(tag)for label,tag in inputs.items()}
        need(all(r['pass_gate']==(label=='SAPA') for label,r in rows.items()),'Review results again')
        target=STAGE/(unit+'_CONTROLS.json')
        install(target,json.dumps(rows,indent=2,allow_nan=False)+'\n')
        out=PUB/('W19-'+unit+'-hold.md')
        install(out,make(unit,read(target)))
        print(unit,sha(out))
if __name__=='__main__':main()
