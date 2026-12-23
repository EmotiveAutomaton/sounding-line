"""Clinical scale calibration on the actual observation schedules.
DESIGN CHECK (2026-12-22)
Lessons read: LESSONS sections 3 to 5 and CONTROLS section 1.
Gates, null/alternative/direction: under the null and under the alternative
require complete records and intact clusters. Failure in either direction
can create a false positive by leakage or a false negative by mispairing.
Verdict bands per arm, exhaustive: withhold unsupported or ambiguous fields,
quarantine failed checks, otherwise apply the prespecified false-call and sensitivity bands.
"""
import numpy as np
import sys
from . import week16_bank as b
from .week15 import require


def assemble(u,d,token,replay=False):
    return b.run(u,d,token,replay,sys.modules[__name__])


def fixture(u):
    t=np.arange(24)
    a=np.tile(t[:,None]%7,(1,6))
    require(abs(slope(a,t,t%2))<1e-8,'Uniform response leakage')
    require(len(panel(-9,([t]*20,np.ones(6))))==6,'Dose count')
    return b.fixture()


import pandas as pd
from . import week16_bind_wash as wash
from . import week16_support as s

QUESTION='Can the action score distinguish a selective gain from a common mood shift?'
METHOD='Keep patient schedules and item scales, assign stable states synthetically and fit time-of-day cubic splines with a prior-beep lag. Test the paired standardized difference over whole patients.'
LIMIT='Balanced states are generated for calibration. The observed stable OFF support is insufficient for the registered comparison.'
NULLS={'shared wash':10,'correlated errors':10,'smooth covariance':10}
DOSES={'plant .15':.15,'plant .30':.30,'plant .50':.50}
SENSITIVITY=None


def inputs(u):
    return [s.Path(wash.__file__),s.Path(s.__file__),wash.files()[0]]


def prepare():
    cols=wash.MOTOR
    t=pd.read_csv(wash.files()[0],sep='\t',usecols=['id','beep_start']+cols).dropna()
    t['clock']=pd.to_datetime(t.beep_start)
    t=t.sort_values(['id','clock'])
    require(t.id.nunique()==20,'Schedule drift')
    # Marginal shape only. Do not read medication or state columns.
    rating=t[cols].to_numpy(dtype=float)
    require(np.all((rating>=1)&(rating<=7)),'Unexpected scale endpoints')
    rating[:,0]=8-rating[:,0]
    noise=np.std(rating,axis=0)
    shape=[(v.clock.dt.hour+v.clock.dt.minute/60).to_numpy() for _,v in t.groupby('id')]
    return shape,np.clip(noise,.4,2.5)


def slope(y,clock,on):
    z=(y-y.mean(0))/np.maximum(y.std(0),1e-8)
    outcome=z[:,:5].mean(1)-z[:,5]
    h=(clock-13)/6
    x=np.column_stack([np.ones(len(y)),on,h,h*h,h**3,np.maximum(h,0)**3,np.r_[0.,outcome[:-1]]])
    return np.linalg.lstsq(x,outcome,rcond=None)[0][1]


def panel(i,context):
    shape,scale=context
    r=b.stream('WASH1','schedule',i)
    delta={arm:[] for arm in list(NULLS)+list(DOSES)}
    for clock in shape:
        n=len(clock)
        require(n>=12,'Clinical support insufficient for synthetic states')
        on=r.permutation(np.arange(n)%2)
        factor=r.normal(size=(n,1))+.35*on[:,None]+.1*np.sin(clock[:,None]/4)
        e=r.normal(size=(n,6))
        for key,v in {**dict.fromkeys(NULLS,0.),**DOSES}.items():
            noise=e.copy()
            if key=='correlated errors':
                noise=noise@np.linalg.cholesky(1.1*np.eye(6)-.1).T
            raw=.70*factor+np.sqrt(1-.70**2)*noise
            raw[:,:5]+=v*on[:,None]
            y=4+scale*raw
            if key!='smooth covariance':
                y=np.clip(np.rint(y),1,7)
            delta[key].append(slope(y,clock,on))
    out={}
    for k,vals in delta.items():
        est=b.paired(vals,np.arange(len(vals)),b.stream('WASH1','paired',i))
        out[k]=b.observed(est['point'],est['lo']>0 and est['point']>=.02)
    return out
