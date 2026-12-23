"""Latent negative mood and fear-only confounds for a five-component report.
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
    for _,x,pack,fold in simulate(-100,150):
        require(abs(pack[2].mean()-.8)<.002 and len(set(fold))==5 and x.shape[1]==6,'Censoring design')
        require((pack[2]+pack[3]==1).all() and pack[0][-1]==len(x),'Subject alignment')
    return b.fixture()


from pathlib import Path
from scipy.special import ndtri
from . import week16_tobit as t

QUESTION='Can floor censoring and correlated reporting error produce a false extra component in anxiety reports?'
METHOD='Generate smooth repeated diaries with a person intercept, a latent mood or fear driver and a four-fifths reporting floor. Compare the five-component model with each focal component removed in the same person folds. Count a false positive if either removal costs held log score and the paired lower bound clears zero.'
LIMIT='The null panels test two spurious component claims. No model of concurrent self-reports establishes a causal mixture.'
NULLS={'smooth general mood':10,'correlated general mood':10,'correlated fear only':10}
DOSES={}
SENSITIVITY=None


def inputs(u):
    return [Path(t.__file__)]


def prepare():
    return 1578


def simulate(i,n):
    r=b.stream('anxiety','measurement',i)
    size=r.geometric(1/19.4,n)
    subject=np.repeat(np.arange(n),size)
    m=len(subject)
    mood=.6*r.normal(size=n)[subject]+.8*r.normal(size=m)
    intercept=.65*r.normal(size=n)[subject]
    raw=r.normal(size=(m,6))
    fold=r.permutation(n)%5
    starts=np.r_[0,np.cumsum(size)]
    for name in NULLS:
        e=raw if name.startswith('smooth') else raw@np.linalg.cholesky(np.eye(6)*1.1-.1).T
        latent=.7*mood[:,None]+np.sqrt(.51)*r.normal(size=(m,5))
        x=latent+.3*e[:,:5]
        # RAGE and SEEKING have no unique input into y in either world.
        driver=latent[:,0] if name.endswith('only') else mood
        y=.75*driver+intercept+e[:,5]
        threshold=np.quantile(y,.80)
        y=np.maximum(0,y-threshold)
        summary=(starts,np.zeros(m),np.asarray(y==0,float),np.asarray(y>0,float),y,y*y)
        yield name,np.column_stack([np.ones(m),x]),summary,fold


def panel(i,n):
    out={}
    for name,x,pack,fold in simulate(i,n):
        scores=np.empty((3,n))
        for h in range(5):
            train=fold!=h
            # Fit on the training clusters only. For continuous components
            # the unused slope dimension integrates to a constant.
            for j,drop in enumerate((None,3,4)):
                z=x if drop is None else np.delete(x,drop,axis=1)
                first=np.r_[ndtri(.2),np.zeros(z.shape[1]-1),np.log(.65)]
                scores[j,~train],_=t.fit_predict(z,pack,train,first)
        gains=scores[0]-scores[1:]
        est=[b.paired(v,np.arange(n),b.stream('anxiety','pair',i)) for v in gains]
        out[name]=dict(**b.observed(max(e['point'] for e in est),
            any(e['point']>=.005 and e['lo']>0 for e in est)),floor=float(pack[2].mean()))
    return out
