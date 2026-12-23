"""Two-cohort transfer calibration with matched bounded main effects.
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
    require(np.allclose(inv(100*expit(np.array([-5.,1.,3.]))),[-5.,1.,3.]),'Link inversion')
    require(set(panel(-10,(56,78)))==set(NULLS)|set(DOSES),'Transfer coverage')
    return b.fixture()


from scipy.special import expit,logit

QUESTION='Do bounded additive levels alone produce spurious trait moderation in sample transfer?'
METHOD='Transfer across both directions of the bound sample split. Fit a conditional chain for mastery, relationships, negative affect and two Meaning measures. Both models use the same inverse logistic scale, covariates and training-only centering. Test paired log gains.'
LIMIT='The generator can qualify detection of the planted moderations only. Its conditional regressions do not establish causal direction.'
NULLS={'bounded additive':10,'smooth covariance':10,'correlated errors':10}
DOSES={'plant .10':.10,'plant .20':.20,'plant .35':.35}
SENSITIVITY=2


def inputs(u):
    return []


def prepare():
    return (205,501)


def inv(y):
    return logit(np.clip(y/100,1e-5,1-1e-5))


def loss(train,test,x,y):
    z=x[train]
    beta=np.linalg.solve(z.T@z+np.diag([0]+[1]*(z.shape[1]-1)),z.T@y[train])
    var=np.maximum(1e-6,np.mean((y[train]-z@beta)**2,axis=0))
    return (.5*np.log(2*np.pi*var)+(y[test]-x[test]@beta)**2/(2*var)).sum(axis=1)


def transfer(z,groups):
    out=np.zeros(len(z))
    for hold in (0,1):
        test=groups==hold
        train=~test
        a=(z-z[train].mean(axis=0))/np.maximum(z[train].std(axis=0),1e-6)
        o,e,g,c,n,growth,agency,positive,mastery,social,stress=a[:,:11].T
        # Each joint factor sees predecessors only. The identical bounded link cancels.
        equations=[(8,8,9,[o*growth]),(9,9,10,[e*agency]),
                   (10,10,11,[-n*(mastery+social)/np.sqrt(2)]),
                   (11,11,13,[g*(social-agency)/np.sqrt(2),c*mastery*(1-.5*positive+.5*stress)])]
        for p,start,stop,features in equations:
            base=np.column_stack([np.ones(len(a)),a[:,:p]])
            full=np.column_stack([base,*features])
            y=z[:,start:stop]
            out[test]+=loss(train,test,base,y)-loss(train,test,full,y)
    return out


def panel(i,shape):
    m=sum(shape)
    group=np.repeat(np.arange(2),shape)
    rng=b.stream('PERSON1','levels',i)
    a=rng.normal(size=(m,13))
    o,e,g,c,n=a[:,:5].T
    growth=.4*o+a[:,5]
    agency=.35*e-.25*g+a[:,6]
    positive=.3*e-.3*n+a[:,7]
    ans={}
    for name,d in {**dict.fromkeys(NULLS,0.),**DOSES}.items():
        eps=a[:,8:].copy()
        if name=='correlated errors':
            eps=eps@np.linalg.cholesky(np.eye(5)*1.1-.1).T
        ma=.35*o+.30*growth+eps[:,0]+d*o*growth
        so=.3*g+.35*e+.1*agency+eps[:,1]+d*e*agency
        st=.45*n-.12*(ma+so)+eps[:,2]-d*n*(ma+so)/np.sqrt(2)
        meaning=.34*c+.24*ma+.2*so+.12*positive+d*(g*(so-agency)/np.sqrt(2)+c*ma*(1-.5*positive+.5*st))
        raw=np.column_stack([growth,agency,positive,ma,so,st,meaning+eps[:,3],.9*meaning+eps[:,4]])
        if name=='smooth covariance':
            raw=rng.multivariate_normal(np.zeros(8),np.cov(raw.T),m)
        z=np.column_stack([a[:,:5],inv(100*expit(1.8*raw))])
        scores=transfer(z,group)
        est=b.paired(scores,np.arange(m),b.stream('PERSON1','paired',i))
        ans[name]=b.observed(est['point'],est['point']>=.005 and (d==0 or est['lo']>0))
    return ans
