"""Week 19, MB–MG. Design check dated 28 December 2026.
Lessons 2, 3 and 5 and Controls 6. Leakage inflates null calls and noise hides
plants. Test constructed rivals and recoveries independently. Fail closed on
source drift, a missing condition or disagreement. No partial release.
"""

from .week19_release import STAGE,PUB,install,read,sha,LOCAL,need,rc
from .week19_run import R
from .week19_kernel import summarize
import json
import numpy as np

def check(tag):
    d=LOCAL/tag
    record=rc.local(tag)
    result=read(d/'RESULT.json')
    need(not result['human_fold'] and not result['release'] and
         result['structure']==sha(d/'STRUCTURE.json'),'Unreviewed support')
    return read(d/'STRUCTURE.json'),record['terminal']

def win():
    data,pin=check('win-timing-bank')
    banks={}
    for key in ('lower','peer'):
        root=LOCAL/'win-timing-bank/work'
        source=data['inputs'][key]
        need(sha(root/(key+'.npy'))==source['pairs'] and sha(root/(key+'.json'))==source['control'],'Source')
        raw=read(root/(key+'.json'))
        need(source['qualified']==raw['qualified'],'Decision linkage')
        with (root/(key+'.npy')).open('rb')as f:ev=np.load(f,allow_pickle=False)
        need(ev.shape[1:]==(2,9) and (ev[:,:,8]==(1 if key=='lower' else -1)).all() and
             (ev[:,:,7]==[1,-1]).all() and (ev[:,0,0]==ev[:,1,0]).all() and
             (ev[:,0,6]==ev[:,1,6]).all(),'Matching')
        if 'decision' not in raw:
            need(not raw['qualified'] and any(len(set(ev[ev[:,0,6]==i,0,0]))<11 for i in range(3)),'Missing bank')
            banks[key]=dict(qualified=False,reason='support')
        else:
            x=np.asarray(raw['statistics'])
            need(x.shape==(200,5) and np.isfinite(x).all(),'Calibration')
            n1,n2,u,v,w=[sum(float(t)>1.959963984540054 for t in col) for col in x.T]
            ok=bool(max(n1,n2)<=10 and n1+n2<=18 and u<=v<=w and v>=185)
            need([n1,n2,u,v,w]==raw['decision']['counts'] and ok==raw['qualified']==raw['decision']['pass_gate'],'Independent recount')
            banks[key]=dict(qualified=ok,counts=[n1,n2,u,v,w])
    return dict(banks=banks,terminal=pin)
def timing():
    data,pin=check('newcomer-timing')
    need(len(data['time'])==5 and not data['eligible'],'Sites')
    return dict(whole_days=all(x['date_only']for x in data['time']),terminal=pin)
