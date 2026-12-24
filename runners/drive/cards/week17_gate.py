"""Stage three eligibility. Never open a test source to decide a failed control.DESIGN CHECK (2026-12-23)
Lessons read: LESSONS sections 2 to 5 and CONTROLS sections 1 and 6.
Gates, null/alternative/direction: under both the null and the alternative,
require valid clocks, keys, sources and independent groups. Leakage biases gain in the positive
direction, while broken links can cause a false negative. Refuse both before interpretation.
Verdict bands per arm, exhaustive: refuse an invalid execution, hold an
unqualified or unsafe contrast, otherwise release only the declared scope.

"""
from pathlib import Path
import math
from runners.stage14.common import filehash,read
from .week15 import require,digest
from . import week17 as w


# (ordered world names, null count, pooled limit, minimum recovery by cell)
RULES={
  'DERIVE-1':('text timbre small target large',2,18,{3:150,4:185}),
  'SOCIAL-1':('rate silence small medium large',2,18,{3:160}),
  'SOCIAL-2':('inertia bounded small medium large',2,18,{3:160}),
  'PERSON-1':('domains halo small medium large',2,20,{3:165}),
  'NONFUNG-1':('two-axes small medium large',1,None,{2:165}),
  'WASH-1':('arm pupil small medium large',2,18,{}),
  'SOCIAL-3':('burst jargon small medium large',2,None,{3:165}),
  'SOCIAL-4':('fatigue truncation small medium large',2,None,{}),
  'PERSON-2':('round-robin',1,None,{}),
  'PERSON-3':('selection small medium large',1,None,{}),
  'PERSON-4':('baseline small medium large',1,None,{}),
  'PERSON-5':('habit gaps',2,None,{}),
  'PERSON-6':('random-priority',1,None,{}),
  'NONFUNG-2':('preceding',1,None,{}),
  'WASH-2':('simon pst amphetamine chakroun face disgust',6,None,{})}


def authenticated(k):
    d=w.completed(k)
    done=read(d/'COMPLETE.json')
    reservation=read(d/'RESERVATION.json')
    item=reservation['review']
    path=w.STATE/'reviews'/item['review']
    require(path.parent==w.STATE/'reviews' and item['hash']==filehash(path)==done['review']
            and item['attempt']==d.name and item['unit']==done['unit'],'Changed admission')
    review=read(path)
    require(review['unit']==item['unit'] and review['threads']==1 and review['ceiling'] is None,
            'Wrong commission')
    proof=read(d/'CHECKS.json')
    require(proof['replayed'] and proof['files'] and all(Path(f).name==f and filehash(d/f)==h
                 for f,h in proof['files'].items()),'Invalid checkpoints')
    cost=read(d/'COST.json')
    require(cost['usage_sha256']==filehash(d/'EXECUTE_JOB_USAGE.json') and
            cost['reservation_sha256']==filehash(d/'RESERVATION.json') and math.isfinite(cost['cpu_seconds'])
            and cost['cpu_seconds']>=0,'Invalid accounting')
    return d,done,proof


def audit(k):
    """Reconstruct each gate from the actual ordered 200 decisions, without any source table."""
    d,done,proof=authenticated(k+'-cal')
    report=read(d/'RESULT.json')
    names,n,pool,must=RULES[k]
    labels=names.split()
    require([v['world'] for v in report['rows']]==labels,'Calibration layout changed')
    endpoints=['call']+(['transfer_call','diary_call'] if k=='PERSON-1' else [])
    counts={p:[] for p in endpoints}
    verified=set()
    for j,record in enumerate(report['rows']):
        tests=[]
        require((j<n)==(record['dose']==0),'Incorrect controls')
        for start in [0,1]+list(range(10,200,10)):
            f='cell-%s-%03d.json'%(labels[j],start)
            require(f in proof['files'] and len(tests)==start,'Missing panel range')
            verified.add(f)
            cell=read(d/f)
            require(cell['token']==done['review'] and cell['label']==labels[j] and cell['unit']==done['unit']
                    and cell['start']==start and cell['dose']==record['dose']
                    and cell['simulation_sha256']==digest(cell['tests']),'Foreign panel')
            tests.extend(cell['tests'])
        require(len(tests)==record['panels']==200,'Wrong replication count')
        for p in endpoints:
            require(all(t[p] in (0,1) for t in tests),'Invalid test bit')
            value=sum(int(t[p]) for t in tests)
            require(value==(record['calls'] if p=='call' else round(record['diagnostics'][p]['mean']*200)),
                    'Decision recount mismatch')
            counts[p].append(value)
    require(verified==set(proof['files']),'Extraneous results')
    failure=[]
    for key,values in counts.items():
        for i,value in enumerate(values[:n]):
            if value>(12 if k=='PERSON-1' and i==0 else 10):
                failure.append(key+' '+labels[i]+' null')
        if pool is not None and sum(values[:n])>pool:
            failure.append(key+' pooled')
        if any(a>b for a,b in zip(values[n:],values[n+1:])):
            failure.append(key+' order')
        for i,minimum in must.items():
            if values[i]<minimum:
                failure.append(key+' '+labels[i]+' recovery')
    require((not failure) is report['decision']['passed'],'Independent gate mismatch')
    return dict(unit=k,passed=not failure,reasons=failure,worlds=labels,panels=200*len(labels),
                receipt=filehash(d/'COMPLETE.json'))


def barrier():
    # Require the whole wave despite early finishes, and independently verify
    # that null disqualification has been applied at each individual horizon.
    for k in w.BINDS:
        authenticated(k)
    for k in w.CALS:
        w.completed(k)
    d,done,proof=authenticated('DERIVE-2-cal')
    doc=read(d/'RESULT.json')
    table={v['world']:v for v in doc['rows']}
    require(len(table)==len(doc['rows'])==60 and all(r['panels']==200 for r in table.values()),
            'Incomplete temporal grid')
    methods=doc['decision']['methods']
    require(len(methods)==90,'Temporal roster')
    for code,v in methods.items():
        scale,method=code.split('-')
        calls=[round(200*table[scale+'-'+a]['diagnostics'][method+'_call']['mean']) for a in ('smooth','axes')]
        require(calls==v['null_calls'] and v['status']==('DISQUALIFIED_ON_NULL' if max(calls)>10 else 'CALIBRATED_NULL'),
                'Invalid null qualification')
    return {key:audit(key) for key in RULES}


def protocol():
    return [w.REPO/'tools/week17_stage3.py',w.DESIGN/'STAGE3.md']
