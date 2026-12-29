"""Week 19, MB–MG. Design check dated 28 December 2026.
Lessons 2, 3 and 5 and Controls 6. Leakage inflates null calls and noise hides
plants. Test constructed rivals and recoveries independently. Fail closed on
source drift, a missing condition or disagreement. No partial release.
"""

"""Independent reserve checks and local filing. No external writes."""
from . import week19_reply_cal as cmv,week19_openers as opens,week19_edge as edge
from .week19_release import LOCAL,STAGE,install,sha,need,read,PUB,rc
from .week19_run import F,REPO
from pathlib import Path
import numpy as np
import json

def panel_check(values,decision,spec):
    a=np.asarray(values,float)
    need(a.shape==(200,5) and np.all(np.isfinite(a)) and np.all(a[:,:2]>=0),'Series')
    counts=[sum(float(x)>1.959963984540054 for x in row)for row in a.T]
    n,m,lo,med,hi=counts
    ok=bool(max(n,m)<=10 and n+m<=18 and lo<=med<=hi and med>=spec['recovery'])
    need(spec['gate_dose']==.25 and spec['doses']==[.15,.25,.4] and
         dict(pass_gate=ok,counts=counts,doses=spec['doses'],panels=200)==decision,'Gate recount')
    return dict(counts=counts,passed=ok,minimum=spec['recovery'])
def verified(tag,lib,args,rule):
    p=LOCAL/tag;terminal=rc.local(tag)
    result=read(p/'RESULT.json')
    callback=read(p/'REVIEW.json')
    need(callback['module']==lib and callback['args']==args and not callback['human_fold'] and
         not result['human_fold'] and result['structure']==sha(p/'STRUCTURE.json'),'Separate terminal')
    v=read(p/'STRUCTURE.json')
    if v.get('support',True):
        row=panel_check(v['statistics'],v['decision'],rule)
    else:
        need(lib=='edge' and v['decision'] is None and v['statistics']==[],'Missing bank')
        row=dict(counts=None,passed=False,minimum=rule['recovery'])
    need(row['passed']==result['eligible'],'Eligibility')
    return dict(**row,terminal=terminal['terminal'])
def collect3():
    terminal,s=cmv.verify_frame()
    details=cmv.frame.metadata()
    checks=dict(resolved=s['resolved'],history=s['history'],support=s['support'])
    need(all(checks.values())==s['ready'],'Inconsistent eligibility')
    panel=verified('r3-bank','reply_cal',['cmv'],cmv.SPEC) if s['ready'] else None
    res=dict(receipt=details['receipt'],sources=details['source'],old=details['prior'],frame=terminal,
             prior=sha(STAGE/'CLOCK_GRIDS.json'),checks=checks,control=panel,
             verified=True,study=cmv.frame.UNIT)
    if panel and panel['passed']:
        from . import week19_reply_results
        res['summary']=week19_reply_results.collect()
    return res

def report3(r):
    a=r['checks'];b=r['control']
    failures=[]
    if not a['resolved']:failures.append('The original account sets could not be placed in the valid account namespace.')
    elif not a['history']:failures.append('Joint disclosure on the earlier contributor sets was unsafe.')
    if not a['support']:failures.append('Fewer than eleven independent connected groups support the matched contrast.')
    if b is None:
        status=' '.join(failures)+' The design did not reach simulation.'
    else:
        status=('Calls in 200 panels for the two nulls and the .15, .25 and .40 shifts were '+
                ', '.join(map(str,b['counts']))+'. '+
                ('The bank passed.' if b['passed'] else 'The bank missed its gate.'))
    est='No human contrast was admitted. Missing measurements do not imply zero association.'
    replay='We reconstructed the earlier challenger and commenter memberships, counted linked components and checked the control disposition. No eligible outcome was available to replay.'
    if 'summary'in r:
        v=r['summary']['row']
        est=(f"Whole-account mean difference {v['estimate']:+.8g}, 95% interval "
             f"[{v['lower']:+.8g}, {v['upper']:+.8g}] across {v['n']:,} accounts. "
             "Zero contribution for accounts without an eligible original post. The difference refers to thread membership.")
        replay='Two readers agreed on the matched openings and cluster estimates, including the 2,000-draw interval, within 0.00000001. Both disclosure decisions agreed.'
    return f"""# W19-R3 · Rejection, engagement and subsequent support

## 1. Question and claim

Do reply threads that combine moral rejection and structural engagement persuade more often than curt dismissals? Separately, does a vulnerable disclosure elicit care when a goal is actionable, and sadness or frustration when it is blocked? Descriptive only.

## 2. Source, sample and form

Tan et al. (2016), [Winning Arguments](https://convokit.cornell.edu/documentation/winning.html), local research only. Liu et al. (2021), [ESConv](https://github.com/thu-coai/Emotional-Support-Conversation), CC BY-NC 4.0 for academic research. Both are Class P. The five-site Stack Exchange archive and CANDOR remain Class S on W. The only possible release is a full-roster summary.

## 3. Synthetic calibration and rivals

{status} A valid bank permits at most 10 calls under either null, 18 together and requires monotone recovery with at least 170 calls at .25. [Design](../../design/stage-15/week19/REPLIES.md).

The [five-site source](W19-SPILL-1-hold.md) lacks a verified historical grouping and a timed persuasion measure. ESConv does not establish cross-dialogue person keys, independent pre-reply actionability or a timed response key. The [CANDOR control](W19-LAUGH-1-hold.md) and annotation limits remain in place.

## 4. Estimate and interval

{est}

## 5. Independent check

{replay} [Record](../../../results/phase_2_4_stage_15/WEEK19/REPLIES.json) · [Verification code](../../../runners/drive/cards/week19_reserve_checks.py)

## 6. What changes in ToMpathy

Do not infer emotional state from the mere presence of a quotation. No parameter changes.

## 7. Hard limit

A successful thread cannot tell us which reply changed an opinion or when. A closing survey cannot recover an earlier partner reaction.
"""

def write(name,unit,record,build):
    p=STAGE/(name+'.json')
    install(p,json.dumps(record,sort_keys=True,indent=2,allow_nan=False)+'\n')
    text=build(read(p))
    need(text.count('\n## ')==7,'Seven reporting sections')
    dst=PUB/(unit+'.md')
    install(dst,text)
    return sha(p),sha(dst)
def publish3():return write('REPLIES',cmv.frame.UNIT,collect3(),report3)
def review4():
    p=STAGE/'REPLIES.json'
    need(read(p)==collect3() and (PUB/(cmv.frame.UNIT+'.md')).read_text('utf8')==report3(read(p)),'Tier 3 parity')
    q={k:verified('open-'+k,'openers',[k],opens.SPEC)for k in opens.SIZES}
    if edge.gate():q['edge']=verified('edge-cal','edge',['a1'],edge.RULE)
    return q
def fixture():
    y=np.zeros((200,5));y[:170,3:]=3.;y[:36,2]=2.
    row=dict(counts=[0,0,36,170,170],panels=200,doses=[.15,.25,.4],pass_gate=True)
    need(panel_check(y,row,opens.SPEC)['passed'],'Pass boundary')
    y[:11,0]=3.
    try:panel_check(y,row,opens.SPEC)
    except ValueError:pass
    else:raise AssertionError('Missed contamination')
    r=dict(checks=dict(resolved=True,history=True,support=False),control=None)
    return report3(r).count('\n## ')==7
