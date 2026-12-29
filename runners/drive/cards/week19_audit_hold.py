"""Week 19, MB–MG. Design check dated 28 December 2026.
Lessons 2, 3 and 5 and Controls 6. Leakage inflates null calls and noise hides
plants. Test constructed rivals and recoveries independently. Fail closed on
source drift, a missing condition or disagreement. No partial release.
"""

from .week19_release import PUB,STAGE,LOCAL,b,need,sha,read,install,rc
from .week19_holds import recount
from .week19_secondary import check
import json
PIN='b6710d630ad68996e00f4d5dba302e24128e3258775525069f56f40bf9e5c94f'
def assess():
    d=b.path('_handoffs/repo-requests/DC-20261228-R49/W19-FEEDBACK-KEYS/READY.json')
    need(sha(d)==PIN,'Evidence edition')
    ready=read(d)
    need(not ready['data_rows_accessed'],'Codebook only')
    for rec in ready.values():
        if type(rec)==dict and 'path' in rec and 'sha256' in rec:b.pinned(rec)
    bw=ready['findings']['bwr2a']
    need(len(bw['fields'])==12 and bw['binding']=='item-only' and bw['numeric_direction'] is None and bw['missing_codes'] is None,'Recheck scale evidence')
    key=rc.local('model-rebind')
    src=read(LOCAL/'model-rebind/RESULT.json')['sources']
    need(src['0057']['authorization']=='prior atom below 11' and
         src['0056']['authorization']=='paired audit requires both histories','Paired audit')
    inventory,prior=check('diary-history-census')
    v=inventory['bw']
    need(v['history']['history_resolved'] and v['whole_floor']['person']
         and v['counts']==dict(person=337),'Need roster')
    controls=recount('audit-cal-bw')
    need(not controls['pass_gate'],'Review new bank')
    return dict(bind=key['terminal'],history=prior,controls=controls,paired_gate=False,
                diary_roster_gate=True,coding_gate=False,codebook_receipt=PIN,scored=False)
def report(data):
    counts=' | '.join(str(x)for x in data['controls']['counts'])
    return f"""# W19-NONFUNG-AUDIT-1 · Equal weight per person

## 1. Question and claim

Does the contest versus exclusion difference survive removing criticism items and weighting each person equally? The separate need diary asks about anger and sadness, without a direct measure of pushing or withdrawal.

## 2. Source, sample and whole-universe form

OpenESM 0057 and 0056 form a paired audit. For 0057, reconstructing the earlier routing and day rules yielded a nonempty joint group smaller than eleven. A full-roster release preserves that group. The paired audit therefore stops before scoring. This gives no separate verdict about the 0056 partition.

The [bwr2a need diary](https://osf.io/bwr2a/) is Class P under CC BY 4.0. Its full baseline of 337 participants would include people with no match as zero contributions. The two earlier references record unavailable coding and contain no released membership split. The separate full-roster check passed.

## 3. Synthetic calibration

Calls per 200 simulated panels under reliability 0.65. The limits are 10 per null and 18 combined. Recovery must reach 185 at 0.25.

| First null | Shared intensity | 0.15 | 0.25 |
|---:|---:|---:|---:|
| {counts} |

The first null and the combined false-call limit failed. Recovery also fell below the registered minimum.

## 4. Estimate and interval

**Withheld.** Even a descriptive estimate needs a signed scale. The retained dictionary identifies the twelve items but does not establish their numeric direction, missing codes or skip rules. Neither the direction of a deficit nor a valid observation can be inferred safely. No human contrast or interval was calculated.

## 5. Independent check

Two methods checked the original historical intersection. A separate pass verified the whole diary roster and earlier references. An independent recount reproduced the synthetic decisions. There is no human score to rebuild. [Record](../../../results/phase_2_4_stage_15/WEEK19/AUDIT_CONTROLS.json) · [Verifier](../../../runners/drive/cards/week19_audit_hold.py)

## 6. What changes in ToMpathy

No change. These checks supply no evidence for or against the behavioral prediction.

## 7. Hard limit

To revisit the backup, supply the response anchors, missing values and skip rules for the three daily needs and nine affect items in the seven follow-ups. Any descriptive review must retain this calibration failure. The original audit separately requires a disclosure-safe design or a certified correction to the historical partition.
"""
def main():
    table=STAGE/'AUDIT_CONTROLS.json'
    install(table,json.dumps(assess(),indent=2,sort_keys=True,allow_nan=False)+'\n')
    dest=PUB/'W19-NONFUNG-AUDIT-1.md'
    install(dest,report(read(table)))
    print(sha(table),sha(dest))
if __name__=='__main__':main()
