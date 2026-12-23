"""Adaptive seven-node diary likelihood, differentiated through the mode and curvature.
DESIGN CHECK (2026-12-22)
Lessons read: LESSONS sections 3 to 5 and CONTROLS section 1.
Gates, null/alternative/direction: under the null a trait may move the latent
level and the probability of seeing a cue. Ignoring the observation floor can
turn either into a false positive for slope. Under the alternative, censoring
can bias the comparison in the other direction, masking a real slope. Integrate both effects on training and held subjects.
Verdict bands per arm, exhaustive: refuse failed modes, invalid scales or
nonconvergence. Pass finite held likelihoods to the calibrated decision only.
"""
from math import exp,log,sqrt,pi
import numpy as np
from numba import njit
from .week16_tobit import tail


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
        # Posterior averages of the sensitivities to translation and to
        # each nonzero element of the lower triangular node transform.
        ds=0.
        ga,gb,g11,g21,g22=0.,0.,0.,0.,0.
        for r in range(len(nodes)):
            x=a+la*nodes[r]
            for t in range(len(nodes)):
                y=b+lb*nodes[r]+lc*nodes[t]
                value=weights[r]+weights[t]-.5*(px*x*x+py*y*y)
                fx,fy=-px*x,-py*y
                for j in range(start,stop):
                    m=eta[j]+x+cue[j]*y
                    temp[j]=total[j]-positive[j]*m
                    value-=.5*(squares[j]-2*m*total[j]+positive[j]*(m*m+log(2*pi)))
                    if zero[j]>0:
                        lp,v,_=tail(m)
                        value+=zero[j]*lp
                        temp[j]-=zero[j]*v
                    fx+=temp[j]
                    fy+=temp[j]*cue[j]
                if value>peak:
                    adj=exp(peak-value)
                    mass*=adj
                    ds*=adj
                    ga*=adj
                    gb*=adj
                    g11*=adj
                    g21*=adj
                    g22*=adj
                    for j in range(start,stop):
                        grad[j]*=adj
                    peak=value
                w=exp(value-peak)
                mass+=w
                ds+=w*(px*x*x-1)
                ga+=w*fx
                gb+=w*fy
                g11+=w*fx*nodes[r]
                g21+=w*fy*nodes[r]
                g22+=w*fy*nodes[t]
                for j in range(start,stop):
                    grad[j]+=temp[j]*w
        ll[h]=peak+log(mass)+.5*log(px*py/det)
        # Differentiate the triangular node transform and log Jacobian
        # with respect to the three distinct entries of the mode Hessian.
        logdet=-.5*(1+(la*g11+lb*g21)/mass)
        logbb=.5*(la*g11-lb*g21-lc*g22)/mass
        ha=logdet*bb/det
        hab=-2*ab*logdet/det-g21/(mass*bb*la)
        hb=logdet*aa/det+logbb/bb
        ga/=mass
        gb/=mass
        for j in range(start,stop):
            c=cue[j]
            temp[j]=positive[j]
            grad[j]/=mass
            if zero[j]>0:
                m=eta[j]+a+c*b
                _,v,w=tail(m)
                temp[j]+=zero[j]*w
                # d/dm of the curvature of -log Phi(-m).
                move=zero[j]*(w*(2*v-m)-v)*(ha+c*hab+c*c*hb)
                grad[j]+=move
                ga+=move
                gb+=c*move
        # Implicit derivative of the two conditional mode equations.
        va=(bb*ga-ab*gb)/det
        vb=(aa*gb-ab*ga)/det
        for j in range(start,stop):
            grad[j]-=temp[j]*(va+cue[j]*vb)
        sdgrad[h]=ds/mass+2*px*(a*va-ha)
    return ll,grad,sdgrad


def integrate(params,x,summary,order=7,tau=.125):
    nodes,weights=np.polynomial.hermite_e.hermegauss(order)
    weights=np.log(weights/np.sqrt(2*np.pi))+.5*nodes**2
    return marginal(*summary,x@params[:-1],np.exp(params[-1]),tau,nodes,weights)
