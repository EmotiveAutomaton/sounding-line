"""Randomized film comparison with fixed within-stratum change scales.
DESIGN CHECK (2026-12-22)
Lessons read: LESSONS sections 3 to 5 and CONTROLS section 1.
Gates, null/alternative/direction: under the null and under the alternative
require complete records and intact clusters. Failure in either direction
can create a false positive by leakage or a false negative by mispairing.
Verdict bands per arm, exhaustive: withhold unsupported or ambiguous fields,
quarantine failed checks, otherwise retain audited structure only.
"""
from pathlib import Path
import numpy as np
import pandas as pd
import pyreadstat
from . import week16_audit as audit, week16_bank as bank, week16 as reg
from .week15 import require
from runners.stage14.common import read

KEY='schultheiss-wirth-stanton-2004'
COLS='N CON PGEN PROG1 PROG2 PROG3 TEST1 TEST2 TEST3'.split()
PRE='P1 P2 P3 W1 W2 W3 PSESTART'.split()


def inputs(u):
    return [Path(pyreadstat.__file__),Path(bank.__file__),*audit.registered('WASH-bind',
            [audit.source(KEY,'*.sav'),audit.source(KEY,'*.syc')])]


def estimate(frame):
    require(frame.N.is_unique and frame.N.notna().all(),'Randomization key')
    a=frame.dropna(subset=COLS).copy()
    require(set(a.CON)=={1,2,3} and set(a.PGEN)=={1,2},'Assignment or normalization codes')
    for item in ['PROG','TEST']:
        delta=.5*(a[item+'2']+a[item+'3'])-a[item+'1']
        grouped=delta.groupby(a.PGEN)
        a[item]=(delta-grouped.transform('mean'))/grouped.transform('std')
    x=a.PROG-a.TEST
    groups=[x[a.CON==g].to_numpy() for g in [2,3]]
    require(min(map(len,groups))>=11 and np.isfinite(x).all(),'Randomization support')
    rng=bank.stream('WASH2a','participant',0)
    left,right=[rng.choice(y,(2000,len(y))).mean(1) for y in groups]
    boot=left-right
    lo,hi=np.quantile(boot,[.025,.975])
    stats=dict(point=float(groups[0].mean()-groups[1].mean()),lo=float(lo),hi=float(hi))
    for item in ['PROG','TEST']:
        mean=a.groupby('CON')[item].mean()
        stats[item]=float(mean[2]-mean[3])
    base=a.dropna(subset=PRE)
    is_power=(base.CON==3).to_numpy(dtype=int)
    require(set(base.PSESTART)=={0,1},'Motive sequence')
    words=base[['W1','W2','W3']].sum(axis=1)
    raw=base[['P1','P2','P3']].sum(axis=1)
    motive=np.where(base.PSESTART==0,(raw-2.118893-.001397*words)/1.379816,
                                  (raw-.002852-.006553*words)/1.314131)
    # The source syntax's zpt1. Fit separate intercepts and compare the two slopes.
    design=np.column_stack([np.ones(len(base)),is_power,motive,is_power*motive])
    beta,_,rank,_=np.linalg.lstsq(design,base.TEST,rcond=None)
    counts={'all':len(frame),'complete':len(a),'affiliation':len(groups[0]),'power':len(groups[1]),
            'motive':len(base),'motive_power':int(is_power.sum())}
    require(rank==4 and min(counts['motive_power'],len(base)-counts['motive_power'])>=11,'Motive coverage')
    stats['motive_interaction']=float(beta[3])
    return audit.record(len(groups[0])+len(groups[1]),counts,
        'Normalization uses all complete arms. The lead is withheld from confirmation if any shared control fails.',
        stats,int(np.sum(boot<=0)))


def fixture(u):
    n=72
    x=pd.DataFrame(np.random.default_rng(7).normal(size=(n,len(COLS+PRE))),columns=COLS+PRE)
    x.N=np.arange(n)
    x.CON=np.arange(n)%3+1
    x.PGEN=np.arange(n)%2+1
    x.PSESTART=np.arange(n)%2
    x.PROG3+=5*(x.CON==2)
    x.TEST3+=5*(x.CON==3)
    z=estimate(x)
    require(z['statistics']['lo']>0 and z['tail_count']==0,'Reversed film signs')
    return dict(signs=True,people=z['sample'])


def study():
    syntax=audit.source(KEY,'*.syc').read_text(encoding='utf-16').lower()
    require(all(k in syntax for k in ('2 affiliation','3 power','let pt1 = sum (p1, p2, p3)',
            'let wt1 = sum (w1, w2, w3)','2.118893','0.001397','0.002852','0.006553',
            '1.379816','1.314131')),'Motive or film label drift')
    null=read(reg.completed('WASH-2-cal')/'RESULT.json')['rows']
    gate=next(x for x in null if x['arm']=='permuted film')
    require(gate['calls']<=gate['limit']==10 and gate['panels']==200,'Film randomization failed')
    data,_=pyreadstat.read_sav(str(audit.source(KEY,'*.sav')),usecols=COLS+PRE)
    return estimate(data)


def assemble(u,d,token,replay=False):
    return audit.persist(d,token,replay,study)
