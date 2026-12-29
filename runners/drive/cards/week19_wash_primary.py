"""Week 19, MB–MG. Design check dated 28 December 2026.
Lessons 2, 3 and 5 and Controls 6. Leakage inflates null calls and noise hides
plants. Test constructed rivals and recoveries independently. Fail closed on
source drift, a missing condition or disagreement. No partial release.
"""
from .week19_run import read,need,freeze,now,sha,LOCAL,atomic,HERE
from . import week19_wash_exact as cal,week19_reconcile as rc
from .week19_kernel import rng
import numpy as np

FILES=cal.FILES+['week19_wash_exact.py','../../../docs/design/stage-15/week19/WASH_PLAN.md']
HUMAN=True
PEAK=2

def review(args):
    source,=args
    need(source in cal.KEYS,'WASH scope')
    tag='wash-local-'+source
    base=cal.review(args)
    ok=rc.local(tag)
    d=LOCAL/tag
    result=read(d/'RESULT.json')
    counts=np.zeros(5,int)
    for i in range(200):
        p=d/'work'/f'{i:04d}.json'
        need(sha(p)==result['ledger'][i] and read(p)['panel']==i,'Bank source')
        counts+=read(p)['calls']
    n1,n2,a,b,c=counts
    need(max(n1,n2)<=10 and n1+n2<=18 and a<=b<=c and b>=180 and result['passed'] and
         counts.tolist()==result['counts'] and sha(d/'STRUCTURE.json')==result['geometry'],'Calibration')
    return dict(arm=source,local=ok['terminal'],evidence=base)

def binary(raw):
    present=np.unique(raw[np.isfinite(raw)])
    need(len(present)==2 and set(present) in ({0.,1.},{-1.,1.}),'Binary field')
    return raw if present[0]==-1 else 2.*raw-1

def readout(src,design):
    f=design['frame']
    def col(k):return f[k].to_numpy(dtype=float)
    if src=='c1':
        choice=binary(col('choice'))
        evidence=col('strength')*binary(col('stimulus'))
        history=binary(col('prev_choice'))
        outcomes=col('pupil_raw'),np.zeros(len(f)),col('rt'),evidence,history,col('prev_correct'),choice
    else:
        choice=binary(col('resp'))
        history=np.roll(choice,1)
        evidence=col('coherence')*binary(col('stim'))*history
        outcomes=col('baseline_pupil'),col('decision_pupil'),col('rt'),evidence,history,np.roll(col('correct'),1),(history!=choice).astype(float)
    return outcomes

def fixture():return cal.fixture() and bool(np.array_equal(binary(np.array([0.,1.])),[-1.,1.]))

def execute(d,rec):
    src=rec['parameters']['arm']
    data=cal.bind(src,real=True)
    group=cal.prepare(data,src)
    structure=read(LOCAL/('wash-local-'+src)/'STRUCTURE.json')
    need(structure['support']==int(data['valid'].sum()),'Support changed')
    values=readout(src,data)
    slopes=cal.effects(src,group,values)
    need(len(slopes)==structure['people'] and np.isfinite(slopes).all(),'Unstable estimate')
    mu,lo,hi=cal.v.interval(slopes,rng('wash-empirical',src,'t'))
    need(lo<=mu<=hi,'Interval')
    return dict(source=src,summary=[mu,lo,hi],n=len(slopes),support=structure['support'],
                target='universe',release=False,human_fold=True)
