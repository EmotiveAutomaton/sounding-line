"""Classify registered quantities before any Round 43 audit refit.

DESIGN CHECK (2026-12-12). Lessons read: LESSONS sections 2, 3 and 5.
Gates, null/alternative/direction: under the null, another arm’s shuffle gives
no control for this endpoint. Under the alternative, a matching record gives
the specified shuffle depth for this operator and roster. Failure direction:
accepting the wrong control increases the retained count above its true value.
Verdict bands per arm, exhaustive: skip complete controls, list sealed rows,
wait for a reader, review group tables only, or schedule the audit. Duplicate,
missing or changed entries refuse the edition. No scientific claim follows.
"""
from collections import Counter
import csv
from datetime import date
import re

from runners.stage14.common import filehash, freeze, read
from .week11_topup_gear import ROOT, REPO

INPUT = REPO/'.agent-state/drive-20261209/week11/source-entries/round43/RESULTS_TABLE_2026-12-12.csv'
SHA = 'cb2d05daf553db0cc94afbfde41ef24f588123403814a6770dabc0c0bcd363a3'
STAGE = ROOT.parent.parent
# Classify by the statistic. A recorded act can have a linguistic predictor.
FORM = {
'A': """SL-MD1 SL-TR1-carry SL-ES1a-0057 SL-ES1c-0057 SL-ES1e-0057
SL-ES1a-0056 SL-ES1c-0056 SL-ES1-table-0057 S15-W6-LD3-0057-20261120
S15-W6-LD1-0056-20261120 S15-W6-LB1-0060-20261120 S15-W6-LB3-0072-20261120
S15-W6-LB2-0042-20261120 S15-W6-LB2-0043-20261120 S15-W6-LB4-0070-20261120
S15-W6-LB4-0076-20261120 S15-W6-LB6-0063-20261120 S15-W6-PRD1-20261121
S15-W6-PSD1-20261122 S15-W7-ATL-DIARIES S15-W8-ACC1-R48 S15-W8-ADP1-R48
W9-INV1-own W9-INV4-0057-all-prompts W9-SET2-phone-recovered-FM W10-LEK1-game""",
'B': """SL-D12-accept SL-D17 SL-D29 SL-DR1-context SL-PMAP-rhythm SL-CA5 SL-CA5r SL-S4b-rel
SL-IN1 SL-SP1 SL-SP2 SL-IN5 SL-TR1 SL-IN11 SL-IN12 SL-IN13A S15-W6-SC2-CANDOR-20261120
S15-W6-PST-0056-MORE-20261121 S15-W7-SLD4-ANGER-TRAITS S15-W8-SLD8-R48 S15-W8-LKG2-R48 W10-TRD1-levels-routing1""",
'C': """SL-D20 SL-EV2 SL-WA0-h1 SL-IN6-u S15-W6-LA6-COMPLETE-20261119
W9-TMP6r-known-roster-hundred-turns W9-TOP1-registered-writers""",
'D': """SL-D11 SL-D33 SL-D38 SL-EV1 SL-V2 SL-S6 SL-B2 SL-MD3
S15-W6-KP1-COMPLETE-20261121 S15-W6-WLG1-20261121 S15-W7-LGH3-ICSI-CONTEXT S15-W8-GAT3-DN
W9-BND1-dating W9-SPD1-keyed CAD2 CRV1-pitch CRV1-timing GAT1 W10-OWN1-all-heldback-b2""",
}
SEALED={'S15-W7-SLD4-ANGER-TRAITS','S15-W8-SLD8-R48','W9-TOP1-registered-writers'}
AGGREGATE={'CAD2','W9-TMP6r-known-roster-hundred-turns','S15-W6-SC2-CANDOR-20261120'}
W7={'GAT1':'GAT2_RESTRICTED_RETURN_AND_SPARK_READINESS_20261124',
    'CAD2':'CAD2_ORIGINAL_WORD_TIMING_RETURN_20261126','CRV1-pitch':'CRV1_PAIRED_CLIP_PITCH_RETURN_20261125',
    'CRV1-timing':'CRV1_ROSSLUND_PAIRED_TIMING_20261126'}
CONTROL='W10-NUL11-TRD1-diagonal'
CONTROL_PATH=REPO/'docs/exchange/r48'/(CONTROL+'.md')


def mapping():
    result={study:form for form,studies in FORM.items() for study in studies.split()}
    if len(result)!=74 or sum(len(s.split()) for s in FORM.values())!=74:raise ValueError('Duplicate or missing route')
    return result


def date_source(study, original):
    if original=='W7':return STAGE/'WEEK7'/(W7[study]+'.json')
    if original in ('W9','W10'):return STAGE/('WEEK'+original[1:])/(study.removeprefix(original+'-')+'.json')
    date.fromisoformat(original)
    return None


def lookup():
    if filehash(INPUT)!=SHA:raise ValueError('Results-table edition changed')
    with INPUT.open(encoding='utf-8-sig',newline='') as f:rows=list(csv.DictReader(f))
    project=[r for r in rows if r['repository']=='sounding-line']
    selected=[r for r in project if re.search(r'\bgreen\b',r['colour'],re.I)]
    if (len(rows),len(project),len(selected))!=(1723,983,74):raise ValueError('Unexpected source scope')
    if {r['study'] for r in selected}!=mapping().keys():raise ValueError('Reviewed roster differs')
    return selected


def design(unit):
    if unit!='TAUD-class':
        from . import week11_topup_audit_fit as fit
        return fit.design(unit)
    dates=[date_source(r['study'],r['date']) for r in lookup()]
    return dict(source='December 12 results table and dated original control records',operations=['execute','verify'],
                peak=.12,cap=180,requires=['T20-qualify'],inputs=[INPUT,*filter(None,dates),CONTROL_PATH],expected={INPUT:SHA})


def fixture():
    routes=mapping()
    assert routes['SL-D11']=='D' and routes['SL-D12-accept']=='B' and routes['SL-D20']=='C'
    assert SEALED.isdisjoint(AGGREGATE) and (SEALED|AGGREGATE)<=routes.keys()
    return dict(unique_routes=len(routes),source_subset_only=True,stable_order_within_day=True)


def classification():
    routes=mapping()
    result=[]
    for r in lookup():
        u=r['study'];form=routes[u];when=r['date'];src=date_source(u,when)
        if src:
            meta=read(src);when=next(meta[k] for k in ('terminal_at','completed','at') if k in meta)[:10]
        complete=u=='W10-TRD1-levels-routing1'
        evidence='No complete control record verified for this exact quantity.'
        if complete:
            doc=CONTROL_PATH.read_text('utf8')
            if '2,000 shuffled copies' not in doc or '1,578 people' not in doc:raise ValueError('Control record changed')
            evidence=CONTROL+' repeats the original whole-person deal 2,000 times. Baseline traits and diary ratings use different forms.'
        if u=='SL-D11':evidence='Original D11 includes decision position, menu size and elapsed time. Full-session length and decision count still need checking.'
        if u=='SL-D12-accept':evidence='The randomization on preferred options has a different endpoint from acceptance-rate reliability.'
        if u in ('W9-INV4-0057-all-prompts','W9-INV1-own'):
            evidence='The exact NUL10 within-person shuffle exists. Confirm its source-sized null-world companion.'
        status=('sealed; listed only' if u in SEALED else 'complete controls; skip' if complete else
                'reader required' if form=='C' else 'existing group tables only' if u in AGGREGATE else 'audit required')
        result.append(dict(study=u,day=when,form=form,quantity=r['question'],status=status,
                           control_evidence=evidence,aggregate_only=u in AGGREGATE|SEALED))
    return sorted(result,key=lambda r:r['day'])


def run(unit,d,mode):
    if unit!='TAUD-class':
        from . import week11_topup_audit_fit as fit
        return fit.run(unit,d,mode)
    rows=classification()
    result=dict(unit=unit,edition_sha256=SHA,all_rows=1723,repository_rows=983,green_rows=len(rows),
                by_form=dict(Counter(r['form'] for r in rows)),by_status=dict(Counter(r['status'] for r in rows)),rows=rows)
    if mode=='execute':freeze(d/'execute_SUMMARY.json',result)
    elif read(d/'execute_SUMMARY.json')!=result:raise ValueError('Independent reread differs')
    else:freeze(d/'verify_SUMMARY.json',dict(verified=True,rows=len(rows),source_sha256=SHA))


def check(unit,d):
    if unit!='TAUD-class':
        from . import week11_topup_audit_fit as fit
        return fit.check(unit,d)
    if read(d/'execute_SUMMARY.json')['rows']!=classification() or not read(d/'verify_SUMMARY.json')['verified']:
        raise ValueError('Unverified classification')
    return {n:filehash(d/n) for n in ('execute_SUMMARY.json','verify_SUMMARY.json')}
