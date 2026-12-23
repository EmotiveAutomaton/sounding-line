"""Test latent trait effects in whole-person censored diaries.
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
    x,packs,fold=diary(-10,52,'level and exposure',0.)
    require(len(fold)==52 and x.shape[1]==6 and len(packs)==2,'G dimensions')
    require(all(np.isfinite(level(a)) for a in TARGETS),'Invalid floor')
    require(np.allclose(x[:,2]*x[:,4],x[:,5]),'Moderation column')
    for c in packs:
        require(np.array_equal(np.add.reduceat(c[2]+c[3],c[0][:-1])%3,np.zeros(52)),'Prompt compression')
    return b.fixture()


from pathlib import Path
from functools import lru_cache
from itertools import product
from scipy.optimize import brentq
from scipy.special import ndtr
from . import week16_tobit as t
from . import week16 as reg
from runners.stage14.common import atomic,now

QUESTION='Do latent level differences and unequal exposure manufacture apparent slope changes at a floor?'
METHOD='Use the V37 G observation schedule. Fit separate left-censored random-effects equations with training-only optimization, adaptive quadrature and five person folds. Pair the held gains by person.'
LIMIT='Recovery in generated diaries qualifies this instrument only. It does not show a human personality effect.'
NULLS={'level':20,'level and exposure':20,'correlated errors':20}
DOSES={'slope 10 percent':.1,'slope 25 percent':.25,'slope 50 percent':.5}
SENSITIVITY=1
TARGETS=(.775,.851)


def inputs(u):
    return [Path(t.__file__),reg.DESIGN/'PERSON_2_CAL.md']


@lru_cache(None)
def level(target):
    def share(a):
        return sum((.3 if c else .7)*(.2 if lag else .8)*ndtr(
            -(a+.5*c+.125*lag)/np.sqrt(1+.65**2+c*.125**2))
            for c,lag in product(range(2),repeat=2))
    return brentq(lambda x:share(x)-target,-6.,4.)


def prepare():
    return 1678


def diary(i,p,world,dose):
    r=b.stream('PERSON2','G',i)
    days=r.geometric(1/6.23,p)
    person=np.repeat(np.arange(p),days)
    latent=r.normal(size=p)
    measured=latent*np.sqrt(.7)+r.normal(size=p)*np.sqrt(.3)
    z=latent[person]
    prob=np.clip(.3+.1*z*(world=='level and exposure'),.05,.95)
    cue=(r.random((len(z),3))<prob[:,None]).astype(int)
    lag=np.column_stack((np.zeros(len(z),int),cue[:,:2]))
    first=np.zeros_like(cue)
    first[:,0]=1
    obs=[]
    for j,target in enumerate(TARGETS):
        node=.30*.65*z*(j==0 and world in ('level','level and exposure'))
        intercept=level(target)+.65*r.normal(size=p)[person]+node
        slope=.50+.125*r.normal(size=p)[person]+.50*dose*z*(j==0)
        noise=r.normal(size=cue.shape)
        if j==0:
            first_noise=noise
        elif world=='correlated errors':
            noise=-.1*first_noise+np.sqrt(.99)*noise
        obs.append(np.maximum(0,intercept[:,None]+cue*slope[:,None]+.125*lag+noise).ravel())
    key=(person[:,None]*8+4*first+2*cue+lag).ravel()
    kinds,codes=np.unique(key,return_inverse=True)
    owner=kinds//8
    start=np.r_[0,np.cumsum(np.bincount(owner))]
    c=(kinds//2%2).astype(float)
    x=np.column_stack([np.ones(len(kinds)),kinds//4%2,c,kinds%2,measured[owner],c*measured[owner]])
    packs=[]
    for y in obs:
        sums=[np.bincount(codes,weights=w) for w in (y==0,y>0,y,y*y)]
        packs.append((start,c,*sums))
    return x,packs,r.permutation(p)%5


def one(x,pack,f,base):
    results=np.empty(len(f))
    for hold in range(5):
        train=f!=hold
        initial=np.array([base,0.,.50,.125,0.,np.log(.65)])
        small,p=t.fit_predict(x[:,:-1].copy(),pack,train,initial)
        large,_=t.fit_predict(x,pack,train,np.insert(p,-1,0.))
        results[~train]=large-small
    return results


def panel(i,p):
    out={}
    for key,dose in {**dict.fromkeys(NULLS,0.),**DOSES}.items():
        x,packs,fold=diary(i,p,key,dose)
        gain=sum(one(x,v,fold,level(a)) for v,a in zip(packs,TARGETS))
        est=b.paired(gain,np.arange(p),b.stream('PERSON2','persons',i))
        out[key]=b.observed(est['point'],est['point']>=.005 and est['lo']>0)
        out[key]['floor']=[float(v[2].sum()/(v[2].sum()+v[3].sum())) for v in packs]
        out[key]['reports']=int(packs[0][2].sum()+packs[0][3].sum())
    return out
