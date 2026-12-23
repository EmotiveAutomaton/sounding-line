"""Matched pair and stratum permutations preserve nuisance relationships.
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
    r=np.random.default_rng(7)
    strata,x,_,_=design(r,400)
    y=r.integers(0,2,400)
    z=shuffle(y,strata,r)
    require(np.array_equal(np.bincount(strata,weights=y),np.bincount(strata,weights=z)),'Lost stratum')
    require(len(panel(-25,[120]*3))==3,'Missing corpus')
    return b.fixture()


from pathlib import Path
from scipy.special import expit
from . import week16 as w
from .week16_room_1_cal import score

QUESTION='Does an added repair term spuriously improve a score when length and politeness already explain the outcome?'
METHOD='Use the bound counts for matched discussions, original posts and donation dialogues. Swap the two labels within each pair. For the other two layouts shuffle within joint position, length and politeness strata. Keep nuisance splines and room folds fixed.'
LIMIT='Synthetic reply indicators test the comparison. They do not establish that a text classifier recognizes a change to the disputed decision.'
NULLS={'paired discussions':10,'original posts':10,'donation dialogues':10}
DOSES={}
SENSITIVITY=None


def inputs(u):
    return [Path(__file__).with_name('week16_room_1_cal.py')]


def prepare():
    support={}
    for u in ['REPAIR-bind','REPAIR-bind-pairs']:
        for x in w.read(w.completed(u)/'RESULT.json')['rows']:
            support[x['field']]=x['groups']
    return [support[k] for k in ('awry.usable_pairs','change.root','persuasion.joined')]


def design(r,n,paired=False):
    # Fixed baseline severity, position and pleasantness strata.
    strata=r.integers(0,32,n)
    length=(strata%4-1.5)/1.5
    pleasant=((strata//4)%4-1.5)/1.5
    pos=strata//16
    nuisance=np.column_stack([length,length**2,length**3,pleasant,pleasant**2,pleasant**3,pos])
    p=expit(.3*length+.6*pleasant-.2*pos)
    marker=(r.random((n,3))<p[:,None]).astype(float)
    if paired:
        marker-=r.binomial(1,p[:,None],size=(n,3))
    return strata,nuisance,marker,p


def shuffle(y,strata,r):
    idx=np.argsort(strata,kind='stable')
    out=np.empty_like(y)
    out[idx]=y[np.lexsort((r.random(len(y)),strata))]
    return out


def panel(i,shape):
    out={}
    for j,(key,n) in enumerate(zip(NULLS,shape)):
        r=b.stream('repair',key,i)
        strata,nuisance,marker,p=design(r,n,j==0)
        if j==0:
            # One Bernoulli orientation per pair is the conditional logit.
            y=r.integers(0,2,n)
            y=np.where(r.random(n)<.5,y,1-y)
            x=np.column_stack([np.zeros(n),nuisance])
            # The room solver skips penalty on column zero. Drop this
            # constant and fit an explicit no-intercept difference below.
            x=x[:,1:]
        else:
            x=np.column_stack([np.ones(n),nuisance])
            y=shuffle((r.random(n)<p).astype(float),strata,r)
        f=r.permutation(n)%5
        gain=score(np.column_stack([x,marker]),y,f)-score(x,y,f)
        est=b.paired(gain,np.arange(n),b.stream('repair','bootstrap',i))
        out[key]=b.observed(est['point'],est['point']>=.005 and est['lo']>0)
    return out
