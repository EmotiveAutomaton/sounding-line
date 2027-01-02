"""W21-EXT-FORCED-HORIZON. Measure timing support without reading choice values.
DESIGN CHECK (2026-12-30)
Lessons read: LESSONS §§2–5 and CONTROLS §6.
Gates, null/alternative/direction:
Under the null an improving but noncrossing trajectory inflates support.
Under the alternative losing time precision can erase real signal.
The failure direction is false support from extrapolation or missed recovery.
Verdict bands per arm, exhaustive:
Both nulls at most ten calls and sum at most 18. Require nondecreasing
recovery and at least 185 middle detections with absolute timing bias <=50 ms.
Otherwise hold. No access to outcome choices for this control.
"""
import csv
from collections import defaultdict
from decimal import Decimal as D
import numpy as np
from scipy.stats import t
from . import week21_bank as bank,week21_horizon_bind as prior
from .week21_run import need,sha,LOCAL,DESIGN,freeze
HUMAN=False
PEAK=2
FILES=prior.FILES+['week21_horizon_bind.py','../../../docs/design/stage-15/week21/HORIZON_WINDOW.md']
DOSE=(.20,.30,.45)
def review(args):
    need(args==['hardwick'],'Source')
    o=bank.receipt('bind-horizon-zero')
    need(o['all_represented'] and o['historical']==14731 and o['preparation']==5548 and o['people']==14,'Verified counts')
    return dict(start=0,stop=200,parent=sha(LOCAL/'bind-horizon-zero/BLOCK_DONE.json'),
                decision=sha(DESIGN/'HORIZON_WINDOW.md'))
def layout(score=False):
    routes,tables,_=prior.prev.source()
    visits=routes['Experiment2']
    old=defaultdict(set);test=[];whole=set()
    with prior.bind.prior.pin(tables['Experiment2']).open(encoding='utf-8-sig',newline='')as stream:
        for row in csv.DictReader(stream,delimiter='\t'):
            if prior.prev.integer(row['ResponseNum'])!=0:continue
            who,_,day=visits[prior.prev.integer(row['source_file'])]
            whole.add(who)
            key=(who,prior.prev.integer(row['Stimulus']))
            target=prior.prev.integer(row['TargetButton'])
            if day<=24:old[key].add(target);continue
            stamp=D(row['RT'])-D(row['DesOnset'])
            if stamp.is_finite() and D('.05')<=stamp<=D('1'):
                choice=prior.prev.integer(row['ResponseButton']) if score else None
                test.append((key,target,stamp,choice))
    need(len(whole)==14 and len(test)==5548 and all(len(s)==1 for s in old.values()),'Timing')
    changed=defaultdict(list);other=defaultdict(list)
    for key,target,stamp,choice in test:
        src,=old[key]
        if src!=target:
            changed[key[0]].append(((float(stamp)-.525)/.475,
                                   int(choice==target)-int(choice==src) if score else 0))
        else:other[key[0]].append(int(choice==target) if score else 0)
    need(whole==set(changed)==set(other) and prior.bind.prior.history(whole,[whole],[whole]),'Whole history')
    arrays=[np.asarray(changed[w],float) for w in sorted(whole)]
    return arrays,[np.asarray(other[w],float) for w in sorted(whole)]
def matrices(times):
    designs=[np.column_stack((np.ones(len(v)),v))for v in times]
    need(len(times)==14 and all(np.linalg.matrix_rank(x)==2 for x in designs),'Rank')
    limits=np.array([max(min(v) for v in times),min(max(v) for v in times)])
    need(limits[0]<0<limits[1],'No shared support')
    return [np.linalg.solve(x.T@x,x.T)for x in designs],limits
def estimate(mats,limits,y):
    beta=np.stack([m@v for m,v in zip(mats,y)])
    ends=beta@np.vstack((np.ones(2),limits))
    error=t.ppf(.975,len(ends)-1)*ends.std(0,ddof=1)/np.sqrt(len(ends))
    early,late=ends.mean(0);a,b=beta.mean(0)
    ok=bool(early+error[0]<0 and late-error[1]>0 and b>0)
    crossing=525.-475.*a/b if ok else None
    return ok,crossing,beta
def fixture():
    x=[np.linspace(-1,1,100)]*14
    m,lim=matrices(x)
    ok,center,_=estimate(m,lim,x)
    return bool(ok and abs(center-525.)<1e-8 and not estimate(m,lim,[-v for v in x])[0]
                and not estimate(m,lim,[.5+.2*v for v in x])[0])
def execute(d,rec):
    arrays,other=layout()
    times=[a[:,0]for a in arrays];m,lim=matrices(times);hits=[]
    def panel(i):
        r=bank.rng('NV','horizon',i)
        shift=r.uniform(-.08,.08,14)
        u=[[r.random(len(x))for x in times]for _ in range(3)]
        def run(a,b,j):
            obs=[]
            for bias,x,uniform in zip(shift,times,u[j]):
                diff=a+b*x+bias
                obs.append(np.where(uniform<.45+.5*diff,1.,np.where(uniform<.90,-1.,0.)))
            ok,tau,_=estimate(m,lim,obs)
            if j==2 and b==.30 and ok:hits.append(tau)
            return ok
        return [run(0.,0.,0),run(.30,.16,1),*[run(0.,b,2)for b in DOSE]]
    out=bank.run(d,rec,panel,185,DOSE)
    need(len(hits)==out['counts'][3],'Timing calls')
    bias=abs(float(np.mean(hits))-525.) if hits else None
    out.update(timing_error=bias,active_people=len(times),changed_rows=sum(map(len,times)),
               unchanged_rows=sum(map(len,other)),minimum_atom=14,common_support_ms=(525+475*lim).tolist())
    out['eligible']=bool(out['eligible'] and bias is not None and bias<=50)
    freeze(d/'work/timing.json',hits)
    out['timing_pin']=sha(d/'work/timing.json')
    return out
