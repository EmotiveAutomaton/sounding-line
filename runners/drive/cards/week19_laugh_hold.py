"""Week 19, MB–MG. Design check dated 28 December 2026.
Lessons 2, 3 and 5 and Controls 6. Leakage inflates null calls and noise hides
plants. Test constructed rivals and recoveries independently. Fail closed on
source drift, a missing condition or disagreement. No partial release.
"""

import json
from .week19_bind import path
from .week19_release import PUB,STAGE,LOCAL,install,sha,read,need,rc
from .week19_holds import recount
ROOT='_handoffs/repo-requests/DC-20261228-R49/'
PINS={'W19-LAUGH-SUPPORT':'8571d5d6a66cc87d6a8e97bb4e9cab56a5a5d71f515bf6b469ef5e6c92eeb9e8',
      'W19-AMI-ADDRESSING':'d1b57919c5aa898a2dd34c65650759d821fdc4af0160c5ac1557da0821778572'}

def validate():
    for k,v in PINS.items():
        need(sha(path(ROOT+k+'/READY.json'))==v,'Changed support receipt')
    inputs={}
    for tag in ['room-layout-ami','room-layout-icsi','room-layout-candor-repair1','support-ami','support-icsi']:
        record=rc.local(tag)
        d=LOCAL/tag
        result=read(d/'RESULT.json')
        need(not result['human_fold'] and sha(d/'STRUCTURE.json')==result['structure'],'Structure drift')
        inputs[tag]=record['terminal']
    a=read(LOCAL/'support-ami/STRUCTURE.json')
    i=read(LOCAL/'support-icsi/STRUCTURE.json')
    need(a['scenario_coverage']==22 and not a['recipient_dictionary'] and not a['reply_independence'],'AMI')
    need(i['enrolled_components']==1 and i['exact_j']==0 and not i['compound_key'],'ICSI')
    rows={k:recount('mode-support-'+k) for k in ('ami','candor')}
    for k in rows:
        d=LOCAL/('mode-support-'+k)
        need(not read(d/'RESULT.json')['admit'] and read(d/'STRUCTURE.json')['ideal_labels'],'Feasibility only')
    need(rows['ami']['pass_gate'] and not rows['candor']['pass_gate'],'Review bank decisions')
    return dict(inputs=inputs,receipts=PINS,synthetic=rows,human_fold=False,qualified=[],holm_slot=5)

def report(t):
    tab='\n'.join('| '+k.upper()+' | '+' | '.join(map(str,r['counts']))+' |' for k,r in t['synthetic'].items())
    return f"""# W19-LAUGH-1 · What can the recordings identify?

## 1. Question and claim

Can five laugh functions predict a subsequent response beyond affiliation and available acoustic cues? None of the three sources supports the registered human comparison.

## 2. Source, sample and whole-universe form

The AMI Meeting Corpus (Carletta et al., 2005) contributed XML annotations only. The graph used 171 meetings and 34 speaker components before identifying 138 four-role meetings. ICSI contributed meeting annotations and speaker metadata. The annotation sources use CC BY 4.0. CANDOR (Class S) remained sealed on the workstation. The target in each case is the whole source population. No headset recording was aligned to a word or exported.

## 3. Synthetic calibration and confound rivals

Each entry counts calls in 200 simulated panels with ideal mode labels. The first null has a single affiliation signal. The second assigns responses across components. Limits are 10 per null and 18 together, with monotone recovery of at least 180 at 0.25. These are checks of what a perfectly labeled instrument could do.

| Design | Affiliation | Reassigned | 0.15 | 0.25 | 0.40 |
|---|---:|---:|---:|---:|---:|
{tab}

AMI passes this feasibility test. CANDOR fails recovery. All 75 ICSI meetings belong to one connected component even with exact enrollment tags. A held-out component comparison there cannot be calibrated.

## 4. Estimate and interval

**Withheld.** No human evaluation fold opened. No human estimate or interval follows from these simulations. Keep the fifth family position.

## 5. Independent check

A second calculation read the saved statistics and rechecked all calls. Separate XML inspection found nonempty addressing fields in 22 AMI scenario meetings. The manual documents 18 meetings. Neither count identifies the recipient codes or establishes coding before the reply. Rechecking the ICSI acts found no standalone joke tag and no verified compound grammar. There was no human score to rebuild. [Control table](../../../results/phase_2_4_stage_15/WEEK19/LAUGH-1_CONTROLS.json) · [Verifier](../../../runners/drive/cards/week19_laugh_hold.py)

## 6. What changes in ToMpathy

No parameter changes. A delayed reply alone cannot identify the function of a laugh.

## 7. Hard limit

AMI needs an authenticated recipient dictionary and reply-independent timing. ICSI needs independent speaker components as well as a joke codebook. CANDOR needs validated speaker-specific boundaries that resolve 400 and 500 milliseconds and a sensitive instrument. One-second summaries cannot resolve these cutoffs.
"""
def main():
    dst=STAGE/'LAUGH-1_CONTROLS.json'
    install(dst,json.dumps(validate(),sort_keys=True,indent=2,allow_nan=False)+'\n')
    out=PUB/'W19-LAUGH-1-hold.md'
    install(out,report(read(dst)))
    print(sha(dst),sha(out))
if __name__=='__main__':main()
