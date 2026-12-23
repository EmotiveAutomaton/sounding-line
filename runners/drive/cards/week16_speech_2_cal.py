"""Channel rank challenge with unequal discrete basins and matched continuous clouds.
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
    v=np.ones((32,1))
    require(rk.step(v,1)[16]==0 and rk.backward(v)[15]==0,'Sequence leakage')
    require(len(rk.GRID)==10 and len(NULLS)==72 and len(DOSES)==20,'Rank grid drift')
    require(len(list(views(18,-1,768)))==4,'World support')
    return b.fixture()


from pathlib import Path
from . import week16_rank as rk

QUESTION='Which channel estimators distinguish planted states from continuous correlated variation?'
METHOD='Test ten candidate ranks on whole sequences. For each planted count compare smooth Gaussian, autoregressive and correlated-error clouds with matched latent covariance. Select the smallest rank within one sequence standard error of the best held loss. Score discrete claims separately from rank overshoots.'
LIMIT='This synthetic tournament screens each method separately. A retained coordinate need not be a distinct human state.'
K=(3,6,10,18)
WORLDS=['Gaussian','AR','correlated']
NULLS={f'{name} K{k} {world} overshoot':0 for name in rk.METHODS for k in K for world in WORLDS}
NULLS.update({f'energy K{k} {world} discrete':10 for k in K for world in WORLDS})
DOSES={f'{name} K{k} planted':k for name in rk.METHODS for k in K}
SENSITIVITY=None


def inputs(u):
    return [Path(rk.__file__)]


def prepare():
    return 768


def views(k,i,m):
    r=b.stream('rank',f'latent-{k}',i)
    # The center is an additional resting state. There are k nonzero minima.
    prob=np.linspace(1.,3.,k+1)
    prob/=prob.sum()
    labels=r.choice(k+1,size=m,p=prob)
    signals=np.vstack([np.zeros(k),np.eye(k)*np.linspace(.9,1.45,k)])
    z=signals[labels]+r.normal(size=(m,k))*(.02+.04*labels[:,None]/k)
    z=(z-z.mean(axis=0))/z.std(axis=0)
    a,beta=[np.linalg.qr(r.normal(size=(24,k)))[0].T for _ in range(2)]
    outer=r.normal(size=(k,5))
    noise=r.normal(size=(m,2,24))
    for name in ['planted']+WORLDS:
        latent=z
        eps=noise.copy()
        if name!='planted':
            latent=r.normal(size=(m,k))
            if name=='AR':
                for t in range(1,16):
                    latent[t::16]=.7*latent[t-1::16]+np.sqrt(.51)*latent[t::16]
            latent-=latent.mean(0)
            latent=latent@rk.whitening(latent)@np.linalg.cholesky(z.T@z/m).T
            if name=='correlated':
                eps[:,1]=np.sqrt(.99)*eps[:,1]-.1*eps[:,0]
        yield name,latent@a+.32*eps[:,0],latent@beta+.32*eps[:,1],latent@outer+.45*r.normal(size=(m,5))


def panel(i,m):
    out={}
    for k in K:
        for world,x,y,g in views(k,i,m):
            ranks=rk.rank(x,y,g,b.stream('rank',f'{k}-{world}',i))
            for method,(chosen,discrete) in ranks.items():
                if world=='planted':
                    out[f'{method} K{k} planted']=b.observed(chosen,abs(chosen-k)<=2)
                else:
                    out[f'{method} K{k} {world} overshoot']=b.observed(chosen,chosen>k+2)
                    if method=='energy minima':
                        out[f'energy K{k} {world} discrete']=b.observed(int(discrete),discrete)
    return out
