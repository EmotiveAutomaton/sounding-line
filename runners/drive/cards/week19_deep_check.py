"""Week 19, MB–MG. Design check dated 28 December 2026.
Lessons 2, 3 and 5 and Controls 6. Leakage inflates null calls and noise hides
plants. Test constructed rivals and recoveries independently. Fail closed on
source drift, a missing condition or disagreement. No partial release.
"""

"""Audit each reserve series, including fresh seeds and every retained call."""
from .week19_deep import LOCAL,STAGE,read,sha,need,PARENTS,dependencies
from .week19_reconcile import local,bcheck
import numpy as np
def grade(v,spec):
    a,b,*power=map(int,v)
    j=spec['doses'].index(spec['gate_dose'])
    return bool(a<=50 and b<=50 and a+b<=90 and power==sorted(power)
                and power[j]>=spec['recovery']*5)
def replay(tag):
    d=LOCAL/tag
    base=local(tag)
    output=read(d/'RESULT.json')
    source=output['source'];parent=dependencies(source)
    spec=parent['rule'];target=parent['names']
    need(len(output['ledger'])==output['fresh']==800,'New panel enumeration')
    add=np.zeros((len(target),5),dtype=int)
    for j,digest in enumerate(output['ledger'],200):
        item=d/'work'/f'{j:04d}.json'
        need(sha(item)==digest and read(item)['panel']==j,'Panel pin or index')
        z=np.asarray(read(item)['values'])
        need(np.isfinite(z).all() and z.shape==add.shape,'Malformed panel')
        if source in ('sd','a1','ami'):add+=z>1.959963984540054
        else:
            need(np.all((z==0)|(z==1)),'Invalid indicator')
            add+=z.astype(int)
    counts=(add+np.asarray(parent['parent'])).tolist()
    checks=[grade(c,spec) for c in counts]
    need(counts==output['totals'] and checks==output['passes'],'Outcome mismatch')
    return dict(parent=parent['terminal'],terminal=base['terminal'],source=source,
                endpoints=target,initial=parent['parent'],total=counts,cleared=checks,cpu=base['cpu'])
def remote():
    root=LOCAL.parent/'spark/deep01'
    prior=bcheck()
    ticket=read(root/'TICKET.json')
    key=sha(root/'TICKET.json')
    record=read(root/'BLOCK_DONE.json')
    need(sha(STAGE/'HOLM.json')==ticket['checked_family'] and key==record['ticket']==read(root/'REVIEW.json')['ticket']
         and key==read(root/'START.json')['ticket'] and not record['release'],'Remote ticket')
    need(set(record['exits'])=={'c1','urai'} and ticket['threads']==1 and not ticket['gpu'],'Allocation')
    out={}
    for src,usage in record['exits'].items():
        d=root/src
        term=read(d/'RESULT.json')
        log=read(d/'PROGRESS.json');proc=read(d/'START.json')['native']
        need(usage==read(d/'EXIT.json') and usage['exit']==0 and usage['result']==sha(d/'RESULT.json')
             and all(proc[k]==log['worker'][k]for k in ('pid','start_ticks')) and
             log['worker']['threads']==1 and log['completed']==1000 and log['fresh']==800,'Remote process')
        a=np.array(term['fresh'])
        need(term['synthetic_only'] and not term['release'] and a.shape==(800,5)
             and len(term['ledger'])==800 and np.isin(a,[0,1]).all(),'Remote shape')
        import hashlib,json
        for j,row in enumerate(term['fresh'],200):
            payload=(json.dumps(dict(panel=j,calls=row),sort_keys=True,allow_nan=False)+'\n').encode()
            need(hashlib.sha256(payload).hexdigest()==term['ledger'][j-200],'Remote panel')
        head=prior['sources'][src]['control']
        combined=(a.sum(0)+np.asarray(head)).tolist()
        need(combined==term['counts'] and grade(combined,dict(doses=[.25,.30,.40],gate_dose=.30,recovery=180))==term['passed'],'Bank recount')
        out[src]=dict(initial=head,total=combined,cleared=term['passed'],cpu=usage['cpu_seconds'],terminal=usage['result'])
    return out
