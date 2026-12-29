"""Week 19, MB–MG. Design check dated 28 December 2026.
Lessons 2, 3 and 5 and Controls 6. Leakage inflates null calls and noise hides
plants. Test constructed rivals and recoveries independently. Fail closed on
source drift, a missing condition or disagreement. No partial release.
"""
from .week19_run import R,need,read,freeze,atomic,now,sha,LOCAL
from . import week19_kernel as k
from . import week19_bind as b
import importlib
import time
PEAK=3
HUMAN=False
FILES=['week19_kernel.py','week19_bind.py','week19_run.py','week19_model.py']
def dependency(tag,src):
    d=LOCAL/tag
    done=read(d/'BLOCK_DONE.json')
    rec=read(d/'REVIEW.json')
    need(done['review']==sha(d/'REVIEW.json') and done['result']==sha(d/'RESULT.json')
         and done['usage']==sha(d/'EXECUTE_JOB_USAGE.json') and not (d/'FAILED.json').exists(),'Input review')
    need(not done['release'] and not done['human_fold'] and rec['module']=='bind'
         and read(d/'EXECUTE_JOB_USAGE.json')['exit_code']==0,'Bind only')
    need(b.review([src])[src]==rec['parameters'][src],'Manifest changed')
    row=read(d/'RESULT.json')['sources'][src]
    need(row['verified'] and row==read(d/('bind-'+src+'.json')),'Source binding')
    return sha(d/'BLOCK_DONE.json')

def impl(arm):
    module={'MODEL-1':'model'}[R['arms'][arm]['family']]
    return importlib.import_module('runners.drive.cards.week19_'+module)

def review(args):
    arm,tag,lo,hi=args
    spec=R['arms'][arm]
    need(0<=int(lo)<int(hi)<=200,'Initial calibration range')
    m=impl(arm)
    need(m.fixture() and spec['source'] in m.SUPPORTED,'Unreviewed instrument')
    return dict(arm=arm,bank=spec,bind=dependency(tag,spec['source']),panels=[int(lo),int(hi)])

def fixture():
    spec=R['arms']['MODEL-1-sd']
    v={i:[0,0,2,3,4] for i in range(200)}
    need(k.summarize(v,spec)['pass_gate'],'Synthetic positives')
    for i in range(11):v[i][1]=2.
    return not k.summarize(v,spec)['pass_gate']

def execute(d,rec):
    a=rec['parameters']; spec=a['bank']; arm=a['arm']
    m=impl(arm)
    geometry=m.geometry(spec['source'])
    freeze(d/'STRUCTURE.json',geometry['report'])
    start,end=a['panels']
    results={}
    for i in range(start,end):
        t=time.process_time()
        block=m.panel(spec['source'],geometry,i,spec['doses'])
        row=[float(v) for v in block]
        need(len(row)==len(spec['doses'])+2 and all(map(k.np.isfinite,row)),'Synthetic vector')
        freeze(d/'work'/f'{i:04d}.json',dict(panel=i,statistics=row,seconds=time.process_time()-t))
        results[i]=row
        atomic(d/'STEP.json',dict(source=arm,completed=len(results),at=now(),range=[start,end]))
    return dict(arm=arm,inputs=a,release=False,human_fold=False,
                structure=sha(d/'STRUCTURE.json'),panels={str(i):sha(d/'work'/f'{i:04d}.json') for i in results},
                decision=k.summarize(results,spec) if (start,end)==(0,200) else None)
