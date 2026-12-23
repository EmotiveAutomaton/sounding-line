"""Independent film replay. Sample moments, separate arm slopes and indexed draws.
DESIGN CHECK (2026-12-22)
Lessons read: LESSONS sections 3 to 5 and CONTROLS section 1.
Gates, null/alternative/direction: under the null and under the alternative
require complete records and intact clusters. Failure in either direction
can create a false positive by leakage or a false negative by mispairing.
Verdict bands per arm, exhaustive: withhold unsupported or ambiguous fields,
quarantine failed checks, otherwise retain audited structure only.
"""
from pathlib import Path
import hashlib
import math
import statistics as st
import numpy as np
import pyreadstat
from runners.stage14.common import read
from . import week16_audit as audit, week16 as reg
from .week15 import require

KEY='schultheiss-wirth-stanton-2004'
ASSAYS='TEST1 TEST2 TEST3 PROG1 PROG2 PROG3'.split()
EXTRA='PSESTART W1 W2 W3 P1 P2 P3'.split()


def inputs(u):
    return [Path(pyreadstat.__file__),*audit.registered('WASH-bind',
        [audit.source(KEY,'*.sav'),audit.source(KEY,'*.syc')])]


def value(d,k):
    return d[k] is not None and math.isfinite(d[k])


def estimate(rows):
    require(len(set(r['N'] for r in rows))==len(rows),'Randomization duplicates')
    obs=[r for r in rows if all(value(r,k) for k in ['N','CON','PGEN']+ASSAYS)]
    arms=[r['CON'] for r in obs]
    strata=[r['PGEN'] for r in obs]
    require(sorted(set(arms))==[1,2,3] and sorted(set(strata))==[1,2],'Film labels')
    def normalize(h):
        values=[st.mean((r[h+'2'],r[h+'3']))-r[h+'1'] for r in obs]
        out=[]
        for y,sex in zip(values,strata):
            sample=[v for v,s in zip(values,strata) if s==sex]
            out.append((y-st.mean(sample))/st.stdev(sample))
        return np.array(out)
    t=normalize('TEST')
    p=normalize('PROG')
    a=np.flatnonzero(np.equal(arms,2))
    b=np.flatnonzero(np.equal(arms,3))
    require(min(len(a),len(b))>=11,'Assignment support')
    seed=int.from_bytes(hashlib.sha256(b'W16|0|WASH2a|participant|0').digest()[:16],'little')
    random=np.random.default_rng(seed)
    changes=p-t
    ix=random.integers(len(a),size=(2000,len(a)))
    iy=random.integers(len(b),size=(2000,len(b)))
    draws=np.sort(changes[a[ix]].mean(axis=1)-changes[b[iy]].mean(axis=1))
    def quantile(q):
        pos=q*1999
        j=int(pos)
        return float(draws[j]+(pos-j)*(draws[j+1]-draws[j]))
    def dif(v):
        return float(np.mean(v[a])-np.mean(v[b]))
    def slope(power):
        cells=[]
        for row,y in zip(obs,t):
            if not all(value(row,k) for k in EXTRA) or (row['CON']==3)!=power:
                continue
            intercept,rate,divide={0:(2.118893,.001397,1.379816),1:(.002852,.006553,1.314131)}[row['PSESTART']]
            x=sum(row['P'+j]-row['W'+j]*rate for j in '123')
            cells.append(((x-intercept)/divide,y))
        require(len(cells)>=11,'Insufficient motive group')
        v,w=np.array(cells).T
        v-=v.mean()
        return float(v@(w-w.mean())/(v@v)),len(cells)
    yes,m=slope(True)
    no,n=slope(False)
    counts=dict(all=len(rows),complete=len(obs),power=len(b),affiliation=len(a),motive_power=m,motive=m+n)
    stats=dict(point=dif(p)-dif(t),lo=quantile(.025),hi=quantile(.975),TEST=dif(t),PROG=dif(p),
               motive_interaction=yes-no)
    return audit.record(len(a)+len(b),counts,'This participant replay cannot repair an unrelated failed null.',
                        stats,int(np.searchsorted(draws,0,side='right')))


def fixture(u):
    rows=[dict(N=i,CON=i%3+1,PGEN=i%2+1,PSESTART=i%2,P1=i,P2=1,P3=1,W1=2,W2=3,W3=4,
            PROG1=0,PROG2=int(i%3==1),PROG3=i/1000,TEST1=0,TEST2=int(i%3==2),TEST3=i/500)
          for i in range(72)]
    require(estimate(rows)['statistics']['lo']>0,'Film direction')
    return dict(normalization=True,draws=2000)


def study():
    require(any(x['arm']=='permuted film' and x['panels']==200 and x['calls']<=10
                for x in read(reg.completed('WASH-2-cal')/'RESULT.json')['rows']),'Film control')
    doc=audit.source(KEY,'*.syc').read_text(encoding='utf-16').lower()
    require('2 affiliation' in doc and '3 power' in doc and 'zpt1' in doc,'Source mapping')
    data,_=pyreadstat.read_sav(str(audit.source(KEY,'*.sav')),output_format='dict',
        usecols=['N','CON','PGEN']+ASSAYS+EXTRA)
    return estimate([dict(zip(data,v)) for v in zip(*data.values())])


def assemble(u,d,token,replay=False):
    return audit.persist(d,token,replay,study)
