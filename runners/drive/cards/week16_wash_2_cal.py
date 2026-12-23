"""Endocrine contrast and longitudinal calibration.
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
    v=np.repeat([2,3],20)
    require(difference((v==2).astype(float),v,b.stream('WASH2','test',0))['call'],'Sign inverted')
    require(not difference(np.zeros(40),v,b.stream('WASH2','test',0))['call'],'Flat response')
    return b.fixture()


from scipy.signal import lfilter
import pandas as pd
from . import week16_bind_wash as wash
from . import week16_support as s

QUESTION='Can random assignment or unrelated session timing imitate a hormone interaction?'
METHOD='Permute film labels within the normalization strata, permute session-level hormone blocks within women and simulate stationary autocorrelation over five periods. Resample whole participants for the film interaction.'
LIMIT='Synthetic dose recovery tests the design. It cannot establish a hormonal effect or identify a phase change in a person.'
NULLS={'permuted film':10,'face sessions':10,'disgust sessions':10,'stationary AR':10}
DOSES={'plant .25':.25,'plant .50':.50,'plant .75':.75}
SENSITIVITY=None


def inputs(u):
    return [s.Path(wash.__file__),s.Path(s.__file__),s.Path(wash.pyreadstat.__file__),*wash.files()[2:6]]


def changes(a):
    # Delta progesterone minus delta testosterone, sample SD within normalization strata.
    z=[]
    for col in ['PROG','TEST']:
        d=a[[col+'2',col+'3']].mean(axis=1)-a[col+'1']
        g=d.groupby(a.PGEN)
        z.append(((d-g.transform('mean'))/g.transform('std')).to_numpy())
    return z[0]-z[1]


def sessions(p,col):
    data=pd.read_csv(p,usecols=['oc_id','date',col,'pill','rating'])
    a=data[data.pill==0].groupby(['oc_id','date'])[[col,'rating']].mean().dropna()
    by=a.groupby(level=0)
    t=((a-by.transform('mean'))/by.transform('std')).dropna()
    group=t.groupby(level=0).ngroup().to_numpy()
    require(len(group)>0 and group.max()>10,'Insufficient independent sessions')
    return t[col].to_numpy(),t.rating.to_numpy(),group


def prepare():
    sav,_,p,q=wash.files()[2:6]
    a,_=wash.pyreadstat.read_sav(str(sav),usecols=wash.GROUP+wash.ASSAYS)
    a=a.dropna()
    require(a.N.is_unique and set(a.CON)=={1,2,3},'Invalid randomization frame')
    return (changes(a),a.CON.to_numpy(),a.PGEN.to_numpy(),
            sessions(p,'progesterone'),sessions(q,'prog'))


def session_null(r,context):
    x,y,g=context
    perm=np.lexsort((r.random(len(g)),g))
    slopes=np.bincount(g,weights=x[perm]*y)/(np.bincount(g)-1)
    return b.observed(slopes.mean(),abs(slopes.mean())>1.96*slopes.std(ddof=1)/np.sqrt(len(slopes)))


def difference(x,z,r):
    a,c=x[z==2],x[z==3]
    draws=r.choice(a,size=(2000,len(a))).mean(1)-r.choice(c,size=(2000,len(c))).mean(1)
    point=a.mean()-c.mean()
    return b.observed(point,point>=.02 and np.quantile(draws,.025)>0)


def panel(i,ctx):
    x,z,strata,face,disgust=ctx
    r=b.stream('WASH2','permutations',i)
    arm=z.copy()
    for k in np.unique(strata):
        arm[strata==k]=r.permutation(z[strata==k])
    out={}
    for tag,d in {'permuted film':0,**DOSES}.items():
        y=x+d*((arm==2).astype(float)-(arm==3).astype(float))/2
        out[tag]=difference(y,arm,b.stream('WASH2','draws',i))
    out['face sessions']=session_null(r,face)
    out['disgust sessions']=session_null(r,disgust)
    # One stationary path, burn-in, five fixed contiguous phases, centered lag estimate.
    y=lfilter([1],[1,-.55],r.normal(size=1574))[100:]
    a,c=np.array_split(y,5)[::4]
    def phi(t):
        return np.corrcoef(t[1:],t[:-1])[0,1]
    value=phi(c)-phi(a)
    out['stationary AR']=b.observed(value,value>1.96*np.sqrt((1-.55**2)*(1/len(c)+1/len(a))))
    return out
