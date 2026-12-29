"""Week 19, MB–MG. Design check dated 28 December 2026.
Lessons 2, 3 and 5 and Controls 6. Leakage inflates null calls and noise hides
plants. Test constructed rivals and recoveries independently. Fail closed on
source drift, a missing condition or disagreement. No partial release.
"""
import json
from .week19_run import read,need,now,sha,LOCAL,STAGE,REPO,HERE,verify,R,atomic,freeze
import numpy as np

def bcheck():
    d=LOCAL.parent/'spark/wash01'
    key=sha(d/'TICKET.json')
    record=read(d/'BLOCK_DONE.json')
    gate=read(d/'REVIEW.json')
    ticket=read(d/'TICKET.json')
    need(gate['ticket']==key==record['ticket']==read(d/'START.json')['ticket'] and not record['release'],'Ticket')
    need(all(sha(HERE/k)==v for k,v in ticket['files'].items()) and
         gate['fixture'] and gate['synthetic_only'] and ticket['jobs']==['c1','c1b','urai'],'Bundle')
    output={}
    for k in ticket['jobs']:
        sub=d/k
        start=read(sub/'START.json')['native']
        log=read(sub/'PROGRESS.json')
        stop=read(sub/'EXIT.json')
        need(log['completed']==200 and log['worker']['threads']==1 and
             all(start[key]==log['worker'][key] for key in ('pid','start_ticks')),'Native')
        need(stop['exit']==0 and stop['cpu_seconds']>0 and stop==record['exits'][k] and
             stop['result']==sha(sub/'RESULT.json'),'Spark result')
        r=read(sub/'RESULT.json')
        need(len(r['stats'])==200 and r['draws']==2000 and r['doses']==[.25,.30,.40] and not r['release'],'WASH shapes')
        counts=[sum(x[j] for x in r['stats']) for j in range(5)]
        need(counts==r['counts'] and r['passed']==(max(counts[:2])<=10 and sum(counts[:2])<=18 and
             counts[2]<=counts[3]<=counts[4] and counts[3]>=180),'WASH gates')
        output[k]=dict(**stop,control=counts,eligible=r['passed'],pid=start['pid'])
    return dict(verified=True,sources=output,review=sha(d/'REVIEW.json'),terminal=sha(d/'BLOCK_DONE.json'),release=False)

def local(tag):
    d=LOCAL/tag
    rec=read(d/'REVIEW.json')
    start=read(d/'START.json')
    bill=read(d/'EXECUTE_JOB_USAGE.json')
    ident=read(d/'NATIVE.json')
    root=read(d/'OWNER.json')
    result=read(d/'RESULT.json')
    end=read(d/'BLOCK_DONE.json')
    key=sha(d/'REVIEW.json')
    need(not (d/'FAILED.json').exists() and bill['exit_code']==0 and bill['cpu_seconds']>0 and
         end['usage']==sha(d/'EXECUTE_JOB_USAGE.json') and end['result']==sha(d/'RESULT.json'),'Terminal')
    need(key==end['review']==root['review']==start['review']==ident['review'] and
         start['native']==root['native']==ident['owner'] and not end['release'],'Lease')
    worker=read(d/'STATUS.json')['worker']
    need(worker in (ident['native'],ident['parent']) and ident['threads']==1 and not ident['gpu'],'Job tree')
    verify(d)
    facts=dict(tag=tag,terminal=sha(d/'BLOCK_DONE.json'),review=key,usage=end['usage'],
               result=end['result'],cpu=bill['cpu_seconds'],pid=ident['native']['pid'],at=end['at'])
    if rec['module']=='bind':
        for src,row in result['sources'].items():
            need(row==read(d/('bind-'+src+'.json')) and row['verified'] and row['files']==len(row['hashes']),'Inventory')
        facts['sources']=sorted(result['sources'])
    if 'panels' in result:
        need(len(result['panels'])==200 and result['structure']==sha(d/'STRUCTURE.json'),'Series')
        spec=R['arms'][result['arm']]
        votes=[]
        for i in range(200):
            p=d/'work'/f'{i:04d}.json'
            v=read(p)
            need(sha(p)==result['panels'][str(i)] and v['panel']==i,'Panel content')
            votes.append(v['statistics'])
        vals=np.array(votes)
        need(np.isfinite(vals).all(),'Invalid fit')
        totals=[int(sum(t>1.959963984540054 for t in row))for row in zip(*votes)]
        j=spec['doses'].index(spec['gate_dose'])+2
        check=bool(max(totals[:2])<=10 and sum(totals[:2])<=18 and totals[2:]==sorted(totals[2:])
                   and totals[j]>=spec['recovery'])
        need(result['decision']['counts']==totals and result['decision']['pass_gate']==check,'Control verdict')
        facts.update(control=totals,eligible=check)
    return facts
