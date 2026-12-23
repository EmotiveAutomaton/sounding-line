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
        move_x=np.empty(n*n)
        move_y=np.empty(n*n)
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
                slope=local[k].sum()*spread
                shift[k]=x*slope
                move_x[k]=slope-x
                move_y[k]=-y
                for j in range(first,last):
                    move_y[k]+=local[k,j-first]*scaled[j]
        peak=np.max(terms)
        weights=np.exp(terms-peak)
        denom=weights.sum()
        scores[i]=math.log(denom)+peak-.5*math.log(det)
        # Node offsets from the whitened mode. Store the five partials
        # needed for the forward derivative in each parameter direction.
        sx,sy,sxx,syx,syy=0.,0.,0.,0.,0.
        for k in range(n*n):
            prob=weights[k]/denom
            scale_grad[i]+=prob*shift[k]
            offset=math.sqrt(yy/det)*grid[k//n]
            sx+=prob*move_x[k]
            sy+=prob*move_y[k]
            sxx+=prob*move_x[k]*offset
            syx+=prob*move_y[k]*offset
            syy+=prob*move_y[k]*grid[k%n]/math.sqrt(yy)
            for j in range(first,last):
                grad[j]+=local[k,j-first]*prob
        # Third derivatives of the censored terms at the mode.
        curvature=np.ones(last-first)
        change=np.zeros(last-first)
        xxx,xxy,xyy,yyy=0.,0.,0.,0.
        for j in range(first,last):
            if answers[j]==0.:
                c=scaled[j]
                mu=fixed[j]+spread*u+c*v
                _,h=floor(mu)
                weight=h*(h-mu)
                rate=(2*h-mu)*weight-h
                curvature[j-first]=weight
                change[j-first]=rate
                xxx+=rate*spread**3
                xxy+=rate*c*spread**2
                xyy+=rate*c*c*spread
                yyy+=rate*c**3
        # One perturbation per fixed row, then one for log(spread).
        for j in range(first,last+1):
            if j<last:
                c=scaled[j]
                force_x=-spread*curvature[j-first]
                force_y=-c*curvature[j-first]
                direct=change[j-first]
                dxx,dxy,dyy=spread**2*direct,spread*c*direct,c*c*direct
            else:
                force_x,force_y=u*(2.-xx),-u*xy
                dxx,dxy,dyy=2.*(xx-1.)+u*xxx,xy+u*xxy,u*xyy
            dv=(xx*force_y-xy*force_x)/det
            du=(force_x-xy*dv)/xx
            dxx+=xxx*du+xxy*dv
            dxy+=xxy*du+xyy*dv
            dyy+=xyy*du+yyy*dv
            jac=(yy*dxx+xx*dyy-2*xy*dxy)/det
            width=.5*(dyy/yy-jac)
            tilt=(dxy+xy*(width-dyy/yy))/yy
            diff=sx*du+sy*dv+sxx*width-syx*tilt-.5*(syy*dyy/yy+jac)
            if j==last:
                scale_grad[i]+=diff
            else:
                grad[j]+=diff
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
    settings=dict(method='L-BFGS-B',bounds=[(None,None)]*x.shape[1]+[(-4,1)],
                  options={'ftol':1.e-10,'gtol':2.e-6,'maxiter':150,'maxls':35})
    fit=minimize(value,seed,jac=True,**settings)
    require(np.isfinite(fit.x).all() and np.isfinite(fit.jac).all() and math.isfinite(fit.fun),
            'Nonfinite independent fit')
    if not fit.success or max(abs(fit.jac))>=.001:
        require(fit.success or 'ABNORMAL' in str(fit.message).upper()
                or (fit.status==1 and fit.nit>=150),'Unknown independent optimization exit')
        repeat=minimize(value,seed,jac=True,**settings)
        require((repeat.status,repeat.message,repeat.fun)==(fit.status,fit.message,fit.fun)
                and np.array_equal(repeat.x,fit.x) and np.array_equal(repeat.jac,fit.jac),
                'Unstable independent fit')
        print('Independent training refinement:',fit.status,fit.message,flush=True)
        settings['options']=dict(gtol=1.e-7,ftol=1.e-14,maxls=60,maxiter=600)
        candidate=minimize(lambda z:value(z)[0],fit.x,jac='3-point',**settings)
        loss,grad=value(candidate.x)
        require(math.isfinite(loss) and loss<=fit.fun and np.max(abs(grad))<.001,
                'Unverified independent derivative')
        fit=candidate
    require(fit.success and np.max(abs(fit.jac))<.001 and np.isfinite(fit.fun)
            and np.isfinite(fit.x).all(),'Independent convergence')
    return calc(fit.x)[0][~mask],fit.x
