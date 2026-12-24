"""Marginal left-censored random-intercept likelihood, including new-person integration.
DESIGN CHECK (2026-12-23)
Lessons read: LESSONS sections 2 to 5 and CONTROLS sections 1 and 6.
Gates, null/alternative/direction: under both the null and the alternative,
require valid clocks, keys, sources and independent groups. Leakage biases gain in the positive
direction, while broken links can cause a false negative. Refuse both before interpretation.
Verdict bands per arm, exhaustive: refuse an invalid execution, hold an
unqualified or unsafe contrast, otherwise release only the declared scope.

"""
import numpy as np
from numpy.polynomial.hermite import hermgauss
from scipy.special import logsumexp, log_ndtr, ndtr
from scipy.optimize import minimize
from .week15 import require

NODES,WEIGHT=hermgauss(15)
NODES=NODES*np.sqrt(2)
LOG_WEIGHT=np.log(WEIGHT/np.sqrt(np.pi))
LOG2PI=np.log(2*np.pi)


def likelihood(y,mu,index,sigma,tau,gradient=False):
    """Per-person log integrals and exact derivatives of the quadrature."""
    offset=NODES*tau
    z=(y[:,None]-mu[:,None]-offset)/sigma
    zero=y<=0.
    density=-.5*(LOG2PI+z*z)
    logp=density-np.log(sigma)
    logp[zero]=log_ndtr(z[zero])
    starts=np.r_[0,np.flatnonzero(np.diff(index))+1]
    joint=np.add.reduceat(logp,starts,axis=0)+LOG_WEIGHT
    ll=logsumexp(joint,axis=1)
    if not gradient:
        return ll
    weights=np.exp(joint-ll[:,None])[index]
    dmu=z.copy()
    dmu[zero]=-np.exp(density[zero]-logp[zero])
    ds=dmu*z
    ds[~zero]-=1.
    dmu*=weights/sigma
    return ll,dmu.sum(axis=1),float((ds*weights).sum()),float(dmu.sum(axis=0)@offset)


def fit(y,X,g,penalty,fixed=None,offset=None):
    y=np.asarray(y,float)
    require(np.all(y>=0) and np.all(np.diff(g)>=0) and len(y)==len(g),'Invalid censoring panel')
    index=np.unique(g,return_inverse=True)[1]
    p=X.shape[1]
    init=np.zeros(p+1+int(fixed is None))
    init[p]=np.log(.35)
    add=0. if offset is None else offset
    if p:
        init[0]=-.8
    def objective(theta):
        mu=add+X@theta[:p]
        tau=np.exp(theta[p])
        sigma=np.exp(theta[-1]) if fixed is None else fixed
        ll,a,b,c=likelihood(y,mu,index,sigma,tau,True)
        score=np.r_[X.T@a,c,b] if fixed is None else np.r_[X.T@a,c]
        score[:p]-=theta[:p]*penalty
        return float(-ll.sum()+.5*(theta[:p]**2@penalty)),-score
    out=minimize(objective,init,jac=True,method='L-BFGS-B',
        bounds=[(None,None)]*p+[(-6.,1.5)]*(len(init)-p),options={'maxiter':180,'ftol':1.e-8,'maxls':35})
    require(out.success and np.all(np.isfinite(out.x)),'Tobit convergence')
    return out.x[:p],float(np.exp(out.x[p])),float(np.exp(out.x[-1]) if fixed is None else fixed)


def fixture():
    n=120
    g=np.repeat(np.arange(30),4)
    r=np.random.default_rng(14)
    x=r.normal(size=n)
    y=np.maximum(0,.75*x-.2+.35*r.normal(size=30)[g]+r.normal(size=n))
    theta=np.array([.2,-.1,-.9])
    def f(t):
        return likelihood(y,x*t[0],g,np.exp(t[1]),np.exp(t[2]),True)
    ll,dm,ds,dt=f(theta)
    epsilon=np.eye(3)*1.e-5
    num=[(f(theta+v)[0]-f(theta-v)[0]).sum()/2.e-5 for v in epsilon]
    require(np.allclose(num,[dm@x,ds,dt],atol=1.e-6),'Incorrect mixed gradient')
    beta,tau,sigma=fit(y,np.c_[np.ones(n),x],g,np.array([0.,1.]))
    require(beta[1]>.2 and tau>0 and sigma>0,'Tobit known answer')
    return dict(log_sd=True,gradient=True)
