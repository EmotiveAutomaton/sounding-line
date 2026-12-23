"""Separate streaming TSV review of patient and beep counts.
DESIGN CHECK (2026-12-22)
Lessons read: LESSONS sections 3 to 5 and CONTROLS section 1.
Gates, null/alternative/direction: under the null and under the alternative
require complete records and intact clusters. Failure in either direction
can create a false positive by leakage or a false negative by mispairing.
Verdict bands per arm, exhaustive: withhold unsupported or ambiguous fields,
quarantine failed checks, otherwise retain audited structure only.
"""
import csv
from collections import Counter
from . import week16_audit as audit
from .week15 import require


def inputs(u):
    return audit.registered('WASH-bind',[audit.source('openesm-0014','*.tsv')])


def recount(rows):
    missing={'','NA','NaN','nan','NULL','<NA>','N/A'}
    people=set()
    requirements='parkinson_onoff beep_start slowness mobility_well walk_well act_problemless relaxed cheerful'.split()
    off,on=Counter(),Counter()
    full=0
    for row in rows:
        key=row['id'].strip()
        if key in missing:
            continue
        people.add(key)
        if any(row[k].strip() in missing for k in requirements):
            continue
        full+=1
        status=float(row['parkinson_onoff'])
        if status==1:
            off[key]+=1
        elif status==3:
            on[key]+=1
    both=off & on
    return dict(patients=len(people),complete=full,stable=on.total()+off.total(),
                off=off.total(),on=on.total(),both=len(both),five_both=sum(v>=5 for v in both.values()))


def fixture(u):
    r=dict.fromkeys('id beep_start slowness mobility_well walk_well act_problemless relaxed cheerful'.split(),'1')
    sample=[dict(r,parkinson_onoff=str(n)) for n in [1]*5+[3]*5+[2,4]]
    require(recount(sample)['five_both']==1 and recount(sample[1:])['five_both']==0,'Five stable beeps')
    return dict(minimum=5,transitions=0)


def independent():
    with audit.source('openesm-0014','*.tsv').open(encoding='utf-8-sig',newline='') as f:
        c=recount(csv.DictReader(f,delimiter='\t'))
    require(c['five_both']<12,'Support changed. Check the comparison before reading responses')
    return audit.record(c['patients'],c,'The stable-state support limit applies before requiring a prior beep.')


def assemble(u,d,token,replay=False):
    return audit.persist(d,token,replay,independent)
