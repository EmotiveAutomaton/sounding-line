"""Marginal Tobit likelihood with an integrated Gaussian intercept and cue slope.
DESIGN CHECK (2026-12-22)
Lessons read: LESSONS sections 3 to 5 and CONTROLS section 1.
Gates, null/alternative/direction: under the null a trait may move the latent
level and the probability of seeing a cue. Ignoring the observation floor can
turn either into a false positive for slope. Under the alternative, censoring
can bias the comparison in the other direction, masking a real slope. Integrate both effects on training and held subjects.
Verdict bands per arm, exhaustive: refuse failed modes, invalid scales or
nonconvergence. Pass finite held likelihoods to the calibrated decision only.
"""
from math import exp,log,sqrt,erfc,pi
import numpy as np
from scipy.optimize import minimize
from numba import njit
from .week15 import require


@njit
def tail(m):
    # log Phi(-m), positive inverse Mills ratio and observed curvature.
    if m>26:
        t=1/m
        v=m+t-2*t**3+10*t**5-74*t**7+706*t**9
        return -.5*m*m-.5*log(2*pi)-log(v),v,v*(v-m)
    a=log(.5*erfc(m/sqrt(2.)))
    v=exp(-.5*m*m-.5*log(2*pi)-a)
    return a,v,v*(v-m)


@njit
def marginal(bounds,cue,zero,positive,total,squares,eta,sd,tau,nodes,weights):
    # Compress only rows with identical participant, outcome design and cue.
    # Integrate the posterior around its own mode for each held participant.
    ll=np.empty(len(bounds)-1)
    grad=np.zeros(len(cue))
    temp=np.empty(len(cue))
    sdgrad=np.empty(len(ll))
    px=1/(sd*sd)
    py=1/(tau*tau)
    for h in range(len(ll)):
        start,stop=bounds[h],bounds[h+1]
        a=0.
        b=0.
        for it in range(40):
            aa,ab,bb=px,0.,py
            da,db=-px*a,-py*b
            for j in range(start,stop):
                m=eta[j]+a+cue[j]*b
                _,v,w=tail(m)
                score=total[j]-positive[j]*m-zero[j]*v
                curvature=positive[j]+zero[j]*w
                da+=score
                db+=score*cue[j]
                aa+=curvature
                ab+=curvature*cue[j]
                bb+=curvature*cue[j]**2
            det=aa*bb-ab*ab
            u=(bb*da-ab*db)/det
            v=(aa*db-ab*da)/det
            a+=u
            b+=v
            if abs(u)+abs(v)<1.e-9:
                break
        if it==39 or det<=0:
            raise ValueError('Invalid conditional mode')
        la=sqrt(bb/det)
        lb=-ab/(det*la)
        lc=1/sqrt(bb)
        peak=-np.inf
        mass=0.
        ds=0.
        for r in range(len(nodes)):
            x=a+la*nodes[r]
            for t in range(len(nodes)):
                y=b+lb*nodes[r]+lc*nodes[t]
                value=weights[r]+weights[t]-.5*(px*x*x+py*y*y)
                for j in range(start,stop):
                    m=eta[j]+x+cue[j]*y
                    temp[j]=total[j]-positive[j]*m
                    value-=.5*(squares[j]-2*m*total[j]+positive[j]*(m*m+log(2*pi)))
                    if zero[j]>0:
                        lp,v,_=tail(m)
                        value+=zero[j]*lp
                        temp[j]-=zero[j]*v
                if value>peak:
                    adj=exp(peak-value)
                    mass*=adj
                    ds*=adj
                    for j in range(start,stop):
                        grad[j]*=adj
                    peak=value
                w=exp(value-peak)
                mass+=w
                ds+=w*(px*x*x-1)
                for j in range(start,stop):
                    grad[j]+=temp[j]*w
        ll[h]=peak+log(mass)+.5*log(px*py/det)
        for j in range(start,stop):
            grad[j]/=mass
        sdgrad[h]=ds/mass
    return ll,grad,sdgrad


def integrate(params,x,summary,order=7,tau=.125):
    nodes,weights=np.polynomial.hermite_e.hermegauss(order)
    weights=np.log(weights/np.sqrt(2*np.pi))+.5*nodes**2
    return marginal(*summary,x@params[:-1],np.exp(params[-1]),tau,nodes,weights)


def fit_predict(x,summary,train,initial,order=7):
    row_train=np.repeat(train,np.diff(summary[0]))
    def fun(p):
        value,score,sd=integrate(p,x,summary,order)
        g=np.r_[x.T@(score*row_train),sd[train].sum()]
        return -value[train].mean(),-g/train.sum()
    opt=minimize(fun,initial,jac=True,method='L-BFGS-B',bounds=[(None,None)]*x.shape[1]+[(-4.,1.)],
                 options=dict(ftol=1e-10,gtol=2e-6,maxiter=150,maxls=35))
    require(opt.success and np.isfinite(opt.x).all() and max(abs(opt.jac))<.001,'Tobit optimization')
    return integrate(opt.x,x,summary,order)[0][~train],opt.x
