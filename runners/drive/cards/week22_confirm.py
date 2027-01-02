"""Stage 15 Week 22, OS–OX. Stage 1. Local candidates only.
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

import numpy as np
from . import week22_recheck as independent, week22_check as check, week22_tier as tier
from .week22_check import q,cp,ROOT,need,compare,read,sha,stream
HUMAN=True
PEAK=2
FILES=check.FILES+['week22_check.py','week22_recheck.py','week20_replay.py','week20_gate.py']
SUBSETS=('bri','sun',*independent.PANEL)

def review(args):
    arg,=args
    need(arg in (*independent.PANEL,'holm'),'Verification target')
    rec=dict(registry=sha(q.REG),grid=cp.dependency('r3-grid'),atlas=cp.dependency('r2-atlas'))
    if arg!='holm':
        k=arg.split('-')[0]
        return dict(**rec,source=arg,frame=q.authorize(k),input=cp.dependency(independent.PANEL[arg]))
    return dict(**rec,verified={k:cp.dependency('check-'+k) for k in SUBSETS},
                family=read(q.REG)['family'],threshold=1.e-12)

def adjusted(p):
    # Standard step-down implementation.
    a=np.asarray(p,float)
    need(a.shape==(5,) and np.all((a>=0)&(a<=1)),'Lead probabilities')
    order=np.argsort(a,kind='stable')
    step=np.maximum.accumulate(a[order]*np.arange(5,0,-1))
    return np.minimum(1.,step[np.argsort(order)])

def closed(p):
    # Independent closed tests over all nonempty intersections.
    from itertools import combinations
    adjusted=[]
    for i in range(5):
        adjusted.append(min(1.,max(n*min(p[j] for j in h)
            for n in range(1,6) for h in combinations(range(5),n) if i in h)))
    return adjusted

def family(b,s):
    first=max(min(1.,sorted([b,s,1.,1.,1.])[1]*4),min(1.,2*b))
    return [first,1.,1.,1.,1.]

def fixture():
    e=stream('holm-fixture')
    for p in ([.004,.01,.01,.1,1.],[1]*5,[0]*5,*e.uniform(0,.2,size=(12,5))):
        compare(adjusted(p),closed(p))
    compare(adjusted(family(.001,.002)),[.04,1,1,1,1])
    compare(family(1,.001),[1]*5)
    return True

def execute(d,rec):
    stage,=rec['args']
    if stage!='holm':
        err=independent.bias(stage) if stage in ('c1','urai') else independent.voice(stage)
        return dict(source=stage,maximum_error=err,draws=2000,human_fold=True,release=False)
    r=read(q.REG)
    need(r['m']==5 and r['alpha']==.05 and r['family']==rec['parameters']['family'],'Lead positions')
    dep=read(ROOT/'r2-atlas/RESULT.json')
    need(sha(ROOT/'r2-atlas/R1.json')==dep['audit'],'Audit hash')
    deep=tier.audit()
    need(deep==read(ROOT/'r2-atlas/R1.json'),'Second tranche recount')
    errors={}
    for key in SUBSETS:
        v=read(ROOT/('check-'+key)/'RESULT.json')
        need(v['draws']==2000 and v['source']==key and v['maximum_error']<1.e-12,'Replay')
        errors[key]=v['maximum_error']
    gates=[]
    raw=[]
    for k in ('bri','sun'):
        a=read(ROOT/('model-'+k)/'RESULT.json')['candidate']
        guard=deep[q.proof.BASE[k]]['passed']
        gates.append(a['gated'] if guard else 1.)
        raw.append(a['p'] if (guard and a['rank']<3 and a['peak']>2.8 and a['lower']>0.) else 1.)
    compare(gates,raw)
    p=family(*gates)
    direct=[min(1.,max(4*max(raw),2*raw[0])),1.,1.,1.,1.]
    compare(p,direct)
    holm=adjusted(p)
    err=compare(holm,closed(direct))
    return dict(source='holm',family=r['family'],probabilities=p,adjusted=holm.tolist(),unavailable=r['family'][1:],
                architecture='withheld',depth=dep['audit'],maximum_error=max(err,*errors.values()),
                scope='Step 1 only. Descriptions do not enter the lead family.',release=False,human_fold=True)
