"""Week 19, MB–MG. Design check dated 28 December 2026.
Lessons 2, 3 and 5 and Controls 6. Leakage inflates null calls and noise hides
plants. Test constructed rivals and recoveries independently. Fail closed on
source drift, a missing condition or disagreement. No partial release.
"""

from . import week19_wash_primary as first,week19_wash_direct as bank,week19_reconcile as rc
from .week19_run import LOCAL,sha,need,read
from .week19_kernel import rng
import numpy as np
FILES=bank.FILES+['week19_wash_direct.py','week19_wash_primary.py']
HUMAN=True
PEAK=2
def controls(src):
    tag='wash-direct-cal-'+src
    d=LOCAL/tag
    terminal=rc.local(tag)
    r=read(d/'RESULT.json')
    need(not r['human_fold'] and r['structure']==sha(d/'STRUCTURE.json') and len(r['ledger'])==200,'Bank')
    calls=np.zeros((len(bank.LABELS[src]),5),dtype=int)
    for i,h in enumerate(r['ledger']):
        p=d/'work'/f'{i:04d}.json'
        need(sha(p)==h and read(p)['panel']==i,'Panel order')
        a=np.array(read(p)['calls'])
        need(a.shape==calls.shape and np.isin(a,[0,1]).all(),'Indicator')
        calls+=a
    admit=[k for k,(n1,n2,a,b,c)in zip(bank.LABELS[src],calls)
           if n1<=10 and n2<=10 and n1+n2<=18 and a<=b<=c and b>=180]
    need(calls.tolist()==r['counts'] and admit==r['admitted'],'Gate replay')
    return dict(checked=terminal['terminal'],endpoints=admit,totals=calls.tolist())
def review(args):
    src,=args
    control=controls(src)
    need(control['endpoints'],'No calibrated measures')
    return dict(source=src,check=control,prior=first.review(args))
def fixture():
    return first.fixture() and bank.fixture()
def execute(d,rec):
    pp=rec['parameters'];src=pp['source']
    ok=pp['check']['endpoints']
    data=bank.base.bind(src,real=True)
    group=bank.base.prepare(data,src)
    x=first.readout(src,data)
    df=data['frame']
    if src=='c1':
        x=(*x,None,None)
    else:
        x=(*x,df.feedback_pupil.to_numpy(dtype=float),-np.abs(df.coherence.to_numpy(dtype=float)))
    support=int(data['valid'].sum())
    need(support==read(LOCAL/('wash-direct-cal-'+src)/'STRUCTURE.json')['support'],'Frame')
    result={}
    # Each statistic uses the same subject draw at a given index.
    for label in ok:
        v=measure(src,group,x,label)
        result[label]=list(bank.wash.interval(v,rng('direct-empirical',src)))
    return dict(source=src,target='universe',n=len(v),support=support,summary=result,
                human_fold=True,release=False)
def measure(src,group,signals,label):
    pupil,phase,rt,evidence,hist,correct,y,feedback,uncertainty=signals
    a=[]
    z=bank.z
    for ids,t,m in group:
        common=[np.ones(len(ids)),t,t*t,z(rt[ids])]
        if label=='tonic':v=pupil[ids].mean()
        elif label=='serial':
            v=bank.coefficient(common+[m,evidence[ids],correct[ids],z(pupil[ids])],hist[ids],y[ids],'qr')
        else:
            cols=common+[z(pupil[ids]),z(pupil[ids-1]),z(pupil[ids-2])]
            if label=='carry':
                last=z(feedback[ids-1])
                cols.extend([hist[ids],correct[ids],evidence[ids],last,z(uncertainty[ids-1]),z(rt[ids-1])])
                v=-bank.coefficient(cols,z(pupil[ids-1])*last,y[ids],'qr')
            else:
                v=bank.coefficient(cols,z(uncertainty[ids]),z((phase if label=='decision' else feedback)[ids]),'qr')
        a.append(v)
    a=np.array(a)
    if src=='urai':return a
    return (a[1::2]-a[::2])*(1 if label=='tonic' else -1)
