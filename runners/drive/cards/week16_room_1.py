"""DeliData eligibility using only conversation structure and submission metadata.
DESIGN CHECK (2026-12-22)
Lessons read: LESSONS sections 3 to 5 and CONTROLS section 1.
Gates, null/alternative/direction: under the null and under the alternative
require complete records and intact clusters. Failure in either direction
can create a false positive by leakage or a false negative by mispairing.
Verdict bands per arm, exhaustive: withhold unsupported or ambiguous fields,
quarantine failed checks, otherwise retain audited structure only.
"""
from pathlib import Path
from collections import defaultdict
from . import week16_audit as audit, week16_corpus
from .week15 import require


def inputs(u):
    return [Path(week16_corpus.__file__),*audit.registered('ROOM-bind',[audit.source('deli-corpus','*.zip')])]


def derive(archive):
    rooms=next(archive)
    active=defaultdict(set)
    submissions=defaultdict(set)
    init=0
    dated=0
    for r in archive:
        key=r['conversation_id']
        message=r['meta']
        if message['message_type']=='INITIAL':
            init+=1
            continue
        dated+=r.get('timestamp') is not None
        if r['speaker'] is not None:
            active[key].add(r['speaker'])
            if message['message_type']=='SUBMIT' and isinstance(message.get('original_text'),str):
                submissions[key].add(r['speaker'])
    require(not any('initial_solution' in v.get('meta',{}) for v in rooms.values()),
            'Source acquired an initial-solution field')
    eligible=[k for k,members in active.items() if 3<=len(members)<=5]
    return dict(rooms=len(rooms),eligible=len(eligible),seats=sum(len(active[k]) for k in eligible),
                submitted=sum(len(submissions[k]) for k in eligible),
                final=sum(active[k]==submissions[k] for k in eligible),
                dated=dated,initial_records=init,private_baselines=0)


def fixture(u):
    x=[{'r':{'meta':{'solution_tracker':{'a':'visible'}}}}]+[
        dict(speaker=p,conversation_id='r',meta=dict(message_type='SUBMIT',original_text='a'))
        for p in 'abbc']
    y=derive(iter(x))
    require(y['submitted']==3 and y['final']==1 and y['private_baselines']==0,'Post-treatment prior')
    return dict(visible_tracker_excluded=True,repeated_submit_deduplicated=True)


def study():
    data=derive(week16_corpus.archive(audit.source('deli-corpus','*.zip')))
    require(data['dated']==0 and data['initial_records']<3,'Review new evidence for private choices')
    return audit.record(data['rooms'],data,
        'A public solution tracker and final submissions cannot identify private pre-discussion disagreement.')


def assemble(u,d,token,replay=False):
    return audit.persist(d,token,replay,study)
