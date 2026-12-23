"""Independent conditional Gaussian integration in whitened random-effect coordinates.
DESIGN CHECK (2026-12-22)
Lessons read: LESSONS sections 3 to 5 and CONTROLS section 1.
Gates, null/alternative/direction: under the null and under the alternative
require complete records and intact clusters. Failure in either direction
can create a false positive by leakage or a false negative by mispairing.
Verdict bands per arm, exhaustive: withhold unsupported or ambiguous fields,
quarantine failed checks, otherwise retain audited structure only.
"""
import math
import numpy as np
from numba import njit
from scipy.special import roots_hermite
from scipy.optimize import minimize
from .week15 import require


@njit
def floor(mu):
    if mu<25:
        logp=math.log(math.erfc(mu/math.sqrt(2.)))-math.log(2.)
        h=math.exp(-.5*mu*mu-.5*math.log(2*math.pi)-logp)
    else:
        h=mu
        for n in range(15,0,-1):
            h=mu+n/h
        logp=-.5*mu*mu-.5*math.log(2*math.pi)-math.log(h)
    return logp,h


@njit
def evaluate(starts,scaled,answers,fixed,spread,grid,lw):
    scores=np.zeros(starts.size-1)
    grad=np.zeros(fixed.size)
    scale_grad=np.zeros(scores.size)
    norm=.5*math.log(math.pi*2)
    for i in range(scores.size):
        first,last=starts[i],starts[i+1]
        if last<=first:
            continue
        u,v=0.,0.
        for iteration in range(48):
            g1,g2=-u,-v
            xx,xy,yy=1.,0.,1.
            for j in range(first,last):
                c=scaled[j]
                eta=fixed[j]+u*spread+c*v
                delta=answers[j]-eta
                weight=1.
                if answers[j]==0.:
                    _,h=floor(eta)
                    delta=-h
                    weight=h*(h-eta)
                g1+=spread*delta
                g2+=c*delta
                xx+=spread*spread*weight
                xy+=spread*c*weight
                yy+=c*c*weight
            det=xx*yy-xy**2
            dv=(xx*g2-xy*g1)/det
            du=(g1-xy*dv)/xx
            u+=du
            v+=dv
            if max(abs(du),abs(dv))<5.e-11:
                break
        if iteration==47:
            raise ValueError('Whitened posterior mode did not converge')
        # First evaluate all nodes, then integrate derivatives with normalized posterior weights.
        n=grid.size
        terms=np.empty(n*n)
        local=np.empty((n*n,last-first))
        shift=np.empty(n*n)
        for l in range(n):
            x=u+math.sqrt(yy/det)*grid[l]
            center=v-(x-u)*xy/yy
            for r in range(n):
                k=l*n+r
                y=center+grid[r]/math.sqrt(yy)
                amount=lw[l]+lw[r]-.5*(x*x+y*y)
                for j in range(first,last):
                    eta=fixed[j]+spread*x+scaled[j]*y
                    if answers[j]>0:
                        diff=answers[j]-eta
                        amount-=.5*diff*diff+norm
                        local[k,j-first]=diff
                    else:
                        logp,h=floor(eta)
                        amount+=logp
                        local[k,j-first]=-h
                terms[k]=amount
                shift[k]=x*x-1
        peak=np.max(terms)
        weights=np.exp(terms-peak)
        denom=weights.sum()
        scores[i]=math.log(denom)+peak-.5*math.log(det)
        for k in range(n*n):
            prob=weights[k]/denom
            scale_grad[i]+=prob*shift[k]
            for j in range(first,last):
                grad[j]+=local[k,j-first]*prob
    return scores,grad,scale_grad


def model(x,people,response,term,mask,seed=None):
    roots,weights=roots_hermite(7)
    grid=roots*math.sqrt(2)
    logw=np.log(weights/math.sqrt(math.pi))+roots**2
    stops=np.r_[0,np.cumsum(np.bincount(people,minlength=len(mask)))]
    require(np.all(people[1:]>=people[:-1]) and np.unique(people[mask[people]]).size>=11,
            'Independent equation support')
    n=((np.diff(stops)>0)&mask).sum()
    def calc(param):
        return evaluate(stops,.125*term,response,x@param[:-1],math.exp(param[-1]),grid,logw)
    def value(p):
        s,g,t=calc(p)
        deriv=x[mask[people]].T@g[mask[people]]
        return -s[mask].sum()/n,-np.r_[deriv,t[mask].sum()]/n
    if seed is None:
        seed=np.zeros(x.shape[1]+1)
        seed[0]=1.
        seed[-1]=math.log(.65)
    fit=minimize(value,seed,method='L-BFGS-B',jac=True,bounds=[(None,None)]*x.shape[1]+[(-4,1)],
                 options={'ftol':1.e-10,'gtol':2.e-6,'maxiter':150,'maxls':35})
    require(fit.success and np.max(abs(fit.jac))<.001 and np.isfinite(fit.fun),'Independent convergence')
    return calc(fit.x)[0][~mask],fit.x
