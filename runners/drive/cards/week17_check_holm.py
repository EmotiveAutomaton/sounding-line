"""Independent six-place comparison of paired records and Holm step-down decisions.DESIGN CHECK (2026-12-23)
Lessons read: LESSONS sections 2 to 5 and CONTROLS sections 1 and 6.
Gates, null/alternative/direction: under both the null and the alternative,
require valid clocks, keys, sources and independent groups. Leakage biases gain in the positive
direction, while broken links can cause a false negative. Refuse both before interpretation.
Verdict bands per arm, exhaustive: refuse an invalid execution, hold an
unqualified or unsafe contrast, otherwise release only the declared scope.

"""
from pathlib import Path
from math import isfinite
from itertools import combinations
from runners.stage14.common import read,freeze
from .week15 import require,digest
from . import week17 as w,week17_gate as gate

BARS=dict(zip(w.LEADS,[.005,0.,.02,.005,.02,0.]))


def stepdown(counts):
    require(len(counts)==6 and all(type(i) is int and 0<=i<=2000 for i in counts),'Need all six tails')
    p=[(i+1)/2001 for i in counts]
    order=sorted(range(6),key=p.__getitem__)
    high=0
    corrected=[None]*6
    for pos,index in enumerate(order):
        high=max(high,min(1,p[index]*(6-pos)))
        corrected[index]=high
    # Separately enumerate the closed family of all nonempty intersections.
    exhaustive=[0.]*6
    for size in range(1,7):
        for subset in combinations(range(6),size):
            bonferroni=min(1.,size*min(p[i] for i in subset))
            for i in subset:
                exhaustive[i]=max(exhaustive[i],bonferroni)
    require(exhaustive==corrected,'Holm differs from closed testing')
    return corrected


def pair(k,a,b):
    require(a['lead']==k==b['lead'] and a['solver']=='primary' and b['solver']=='independent',
            'Solver or lead mismatch')
    for v in ('status','people','groups','fold_hash','membership','requirements','kind'):
        require(a[v]==b[v],'Paired record mismatch '+v)
    if a['status'] in ('held','unsupported'):
        require(all('estimate' not in v and 'draws' not in v for v in (a,b)),'Estimate on held comparison')
        return 2000
    require(a['status']=='estimated' and min(a['groups'],a['people'])>=11 and
            type(a['requirements']) is bool and a['kind'] in ('closed','iterative'),'Unsafe pair')
    eps=1.e-3 if a['kind']=='iterative' else 1.e-6
    require(a['kind']=='closed' or k in ('PERSON-1','WASH-1'),'Unexpected iterative solver')
    for rec in (a,b):
        draws=rec['draws']
        require(len(draws)==2000 and all(isfinite(v) for v in draws) and rec['lower']<rec['upper'],
                'Collapsed or incomplete bootstrap')
        x=sorted(draws)
        for field,j in [('lower',.025),('upper',.975)]:
            left=int(j*1999)
            check=x[left]+(j*1999-left)*(x[left+1]-x[left])
            require(abs(check-rec[field])<=1.e-9,'Invalid percentile')
        require(sum(t<=0 for t in draws)==rec['tail'],'Invalid tail count')
    require(all(abs(a[k]-b[k])<=eps for k in ('estimate','lower','upper')) and
            max(abs(x-y) for x,y in zip(a['draws'],b['draws']))<=eps and a['tail']==b['tail'],
            'Independent estimate mismatch')
    return a['tail']


def adjudicate(pairs):
    require(set(pairs)==set(w.LEADS),'Missing protected lead')
    counts=[pair(k,*pairs[k]) for k in w.LEADS]
    adjusted=stepdown(counts)
    rows=[]
    for k,t,p in zip(w.LEADS,counts,adjusted):
        left,right=pairs[k]
        if left['status']=='held':
            verdict='void'
        elif left['status']=='unsupported':
            verdict='could not say'
        else:
            def classify(x):
                if x['upper']<0:
                    return 'against'
                if x['requirements'] and x['lower']>0 and x['estimate']>=BARS[k] and p<.05:
                    return 'met'
                return 'missed'
            verdict=classify(left)
            require(verdict==classify(right),'Threshold straddled by solvers')
        rows.append(dict(lead=k,status=left['status'],tail=(t+1)/2001,adjusted=p,verdict=verdict))
    return rows


def fixture(u):
    import numpy as np
    require(stepdown([0,0,2000,2000,2000,2000])==[6/2001]*2+[1.]*4,'Tie or held slot')
    require(np.allclose(stepdown([1,3,5,8,10,30]),np.array([12,20,24,27,27,31])/2001),'Running maximum')
    tests={}
    for k in w.LEADS:
        both=dict(lead=k,people=40,groups=40,fold_hash='fixture',membership='test',
                  requirements=True,kind='closed',status='held')
        if k!=w.LEADS[-1]:
            x=np.linspace(.01,.03,2000)
            both.update(status='estimated',estimate=.02,lower=np.quantile(x,.025),upper=np.quantile(x,.975),
                        tail=0,draws=x.tolist())
        tests[k]=dict(both,solver='primary'),dict(both,solver='independent')
    rows=adjudicate(tests)
    require([v['verdict'] for v in rows]==['met']*5+['void'],'Mixed decision')
    tests[w.LEADS[2]][1]['estimate']=.01
    try:
        adjudicate(tests)
    except ValueError as e:
        require('Independent estimate' in str(e),'Unexpected failure')
    else:
        raise ValueError('Accepted divergent result')
    return dict(intersections=63,tests=6,blocked=1,ties=True,divergence_rejected=True)


def inputs(u):
    return gate.protocol()+[Path(gate.__file__)]


def assemble(u,d,token,replay=False):
    controls=gate.barrier()
    pairs={}
    for k in w.LEADS:
        a,b=[read(gate.authenticated(c)[0]/'RESULT.json')['primary'] for c in (k,'CHECK17-'+k)]
        require(controls[k]['passed'] or a['status']=='held','Uncalibrated study')
        pairs[k]=a,b
    rows=adjudicate(pairs)
    result=dict(unit=u,sample=6,rows=rows,limit='Only independently matched protected leads can supply a reading. A held slot uses a tail of one.')
    check=dict(token=token,pairs=digest(pairs),result=digest(result))
    path=d/'cell-stepdown.json'
    if not replay:
        freeze(path,check)
    require(read(path)==check,'Holm receipt')
    return result
