"""Stage 15 Week 22, OS–OX. Blinded controls only.
DESIGN CHECK (2027-01-01)
Lessons read: LESSONS §§2–5, CONTROLS §6.
Gates, null/alternative/direction:
Under the null leakage inflates apparent detection in either direction.
Under the alternative missing support attenuates true effects towards zero.
Demand low false calls and high recovery separately before using a test.
Verdict bands per arm, exhaustive:
Withhold incomplete coverage, more than 10 calls per null or 18 combined,
or fewer than 185 mid-dose detections. Controls never grant release.
"""
from pathlib import Path
import hashlib,json
from .week22_bank import STAGE,REPO,DESIGN,read,sha,need,freeze,now
BASE=STAGE/'WEEK22'
STORE=BASE/'private'
LOCAL=STORE/'workstation'

def controls(values,index):
    return max(values[:2])<=10 and sum(values[:2])<=18 and values[index]>=185

def recount(tag):
    d=LOCAL/tag
    r=read(d/'REVIEW.json')
    digest=sha(d/'REVIEW.json')
    for n in ('NATIVE','START','OWNER'):
        need(read(d/(n+'.json'))['review']==digest,'Owner')
    me=read(d/'NATIVE.json')
    need(me['owner']==read(d/'OWNER.json')['native']==read(d/'START.json')['native'] and me['threads']==1 and not me['gpu'],'Child')
    need(r['fixture'] and r['host']=='W' and r['threads']==1 and not any(r[k]for k in ('gpu','human_fold','release','deadline','ceiling','stop_ladder')),'Review')
    for key,value in r['pins'].items():
        choices=[REPO/key,STORE/'stage0-initial'/Path(key).name,d/'ORIGINAL.py',d/'STAGE0_ORIGINAL.py']
        need(any(f.exists() and sha(f)==value for f in choices),'Source changed '+tag+' '+key)
    cost=read(d/'EXECUTE_JOB_USAGE.json')
    need(cost['includes_all_descendants_and_exited_processes'] and cost['cpu_seconds']>=0,'Accounting')
    done=d/'BLOCK_DONE.json'
    evidence=dict(impl=r['module'],review=digest,usage=sha(d/'EXECUTE_JOB_USAGE.json'),cpu=cost['cpu_seconds'])
    if (d/'FAILED.json').exists():
        need(not done.exists() and cost['exit_code']!=0 and read(d/'FAILED.json')['review']==digest,'Ambiguous exit')
        return dict(**evidence,status='failed',terminal=sha(d/'FAILED.json'))
    t=read(done)
    need(t['tag']==tag and not (t['release'] or t['human_fold']) and t['review']==digest and t['usage']==evidence['usage']
         and t['result']==sha(d/'RESULT.json') and cost['exit_code']==0,'Seal')
    v=read(d/'RESULT.json')
    need(not(v['release'] or v['human_fold']),'Opened human data')
    evidence.update(terminal=sha(done),product=t['result'])
    if 'chunks' not in v:
        for name,digest in v.get('products',{}).items():
            need(sha(d/'work'/name)==digest,'Layout')
        return dict(**evidence,status='unsupported' if 'hold' in v else 'structural')
    rows=[]
    for name,h in sorted(v['chunks'].items()):
        f=d/'work'/name
        need(f.parent==d/'work' and sha(f)==h,'Bank identity')
        rows.extend(read(f))
    need(len(rows)==v['panels']==200 and [p['index'] for p in rows]==list(range(200)) and
         all(len(x['calls'])==len(v['names']) and all(type(a)is bool for a in x['calls'])for x in rows),'Coverage')
    counts=[sum(x['calls'][i] for x in rows) for i in range(len(v['names']))]
    ok=controls(counts,v['mid'])
    if r['module']=='contest':ok=ok and min(counts[2:])>=185
    need(counts==v['counts'] and ok==v['qualified'],'Gate')
    if 'qualifications'in v:
        for i,k in enumerate(('ravdess','vivae','daunay')):
            need(controls(counts[3*i:3*i+3],2)==v['qualifications'][k],'Decoupling')
    return dict(**evidence,status='pass' if ok else 'hold',panels=200,counts=counts,names=v['names'],mid=v['mid'])

def collect():
    records={d.name:recount(d.name)for d in sorted(LOCAL.iterdir()) if d.is_dir()}
    need(len(records)==38 and [k for k,v in records.items()if v['status']=='failed']==['ou-floor'],'Missing attempt')
    return dict(version=1,at=now(),attempts=records,cpu_seconds=sum(v['cpu']for v in records.values()),
                banks=sum('panels'in r for r in records.values()),human_fold=False,spend=0)
