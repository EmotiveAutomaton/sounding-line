"""Room scoreboard calibration with room-held-out paired log probabilities.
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
    x=np.c_[np.ones(10),np.arange(10)]
    require(fit(x,np.arange(10)>4)[1]>0,'Reversed score orientation')
    require(set(panel(-10,50))==set(NULLS)|set(DOSES),'Missing world')
    return b.fixture()


from scipy.special import expit

QUESTION='Can the room model separate a third-party influence from dyadic persuasion?'
METHOD='Five whole-room folds per panel. Keep the direct dyad fixed and permute third-party stances inside rooms of equal size across the null panel. Compare held binary final decisions by paired log score.'
LIMIT='Synthetic rooms with known solo states cannot replace the missing private baseline in the released conversations.'
NULLS={'dyads only':10}
DOSES={'plant .15':.15,'plant .30':.30,'plant .50':.50}
SENSITIVITY=1


def inputs(u):
    return []


def prepare():
    return 500


def fit(x,y):
    beta=np.zeros(x.shape[1])
    penalty=np.eye(len(beta))
    penalty[0,0]=0
    for _ in range(60):
        p=expit(x@beta)
        step=np.linalg.solve((x.T*(p*(1-p)))@x+penalty,x.T@(y-p)-penalty@beta)
        beta+=step
        if abs(step).max()<1e-8:
            return beta
    raise ValueError('Logistic convergence')


def score(x,y,f):
    out=np.empty(len(y))
    for k in range(5):
        hold=f==k
        beta=fit(x[~hold],y[~hold])
        logits=x[hold]@beta
        out[hold]=logits*y[hold]-np.logaddexp(0,logits)
    return out


def panel(i,n):
    r=b.stream('ROOM','roster',i)
    sizes=r.integers(3,6,n)
    group=np.repeat(np.arange(n),sizes)
    folds=r.permutation(n)[group]%5
    m=len(group)
    solo,dialogue,reply=r.normal(size=(3,m))
    silence=r.binomial(1,.55,m)
    probe=r.binomial(1,.4,m)
    slate=r.normal(size=n)
    x=np.column_stack([np.ones(m),solo,dialogue,reply,sizes[group]-4,silence,probe])
    base=.5*solo+.6*dialogue+.25*reply-.15*silence
    uniforms=r.random(m)
    ans={}
    for k,v in {'dyads only':0,**DOSES}.items():
        board=slate.copy()
        if v==0:
            for size in (3,4,5):
                board[sizes==size]=r.permutation(board[sizes==size])
        signal=board[group]
        divergence=(signal-solo)*silence*(1-2*probe)
        delta=.75*signal+.7*divergence
        y=(uniforms<expit(base+v*delta)).astype(float)
        gain=score(np.column_stack([x,signal,divergence]),y,folds)-score(x,y,folds)
        est=b.paired(gain,group,b.stream('ROOM','room bootstrap',i))
        ans[k]=b.observed(est['point'],est['point']>=.005 and (v==0 or est['lo']>0))
    return ans
