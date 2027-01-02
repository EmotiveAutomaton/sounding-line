"""Independent continuous DICES simulation using matrix normal equations.
DESIGN CHECK (2026-12-30)
Lessons read: LESSONS §§2–5 and CONTROLS §6.
Gates, null/alternative/direction:
Under the null, shared items can inflate the two recurrence counts above
ten per condition. Under the alternative, noisy axes and saturation can
push correct detections below 170 at the middle dose. Slope shifts can
also masquerade as a recurring preference. Test both kinds of error.
Verdict bands per arm, exhaustive:
Missing coverage, invalid uncertainty or replay mismatch withholds the arm.
A missed dose or excessive null, cross-call or alias rate denies separation.
Only a complete pass across all five item mixes qualifies that axis for the
specified simulation. No arm admits human scoring or engine use.
"""

import numpy as np
from scipy.special import erf

from . import week20_anchorcheck as old
from .week20_source import need


class Reference(old.Reference):
    def regression(self, raw, response):
        x = raw.copy()
        for j in range(2):
            use = self.h == j
            s = raw[use]
            need(s.std() > 0., 'No varying exposure')
            x[use] = (s-s.mean())/s.std()
        add = old.add
        g = self.id
        need((add(g, x*x)*self.m - add(g,x)**2 > 1.e-9).all(), 'Flat code')
        beta = np.zeros((282,2))
        root = np.sqrt(2.)
        for step in range(5):
            t = beta[g,0]+x*beta[g,1]
            residual = response - .5 - .5*erf(t/root)
            w = np.exp(-t*t*.5)/np.sqrt(2.*np.pi)
            mat = np.empty((282,2,2))
            mat[:,0,0] = 1. + add(g,w)
            mat[:,0,1] = mat[:,1,0] = add(g,x*w)
            mat[:,1,1] = 1. + add(g,x*x*w)
            if step == 4:
                break
            grad = np.stack([add(g,residual),add(g,residual*x)],axis=1)-beta
            delta = np.linalg.solve(mat, grad[:,:,None])[:,:,0]
            beta += delta/np.maximum(1.,np.linalg.norm(delta,axis=1,keepdims=True))
        inv = np.linalg.inv(mat)
        coefficients = beta.reshape(141,2,2)
        coefficients -= coefficients.mean(axis=0)
        answer = coefficients.transpose(2,0,1)
        terms = np.empty((2,len(g)))
        for j in (0,1):
            row = (inv[g,j,0] + x*inv[g,j,1])*residual
            terms[j] = row + ((beta[:,j]-add(g,row))/self.m)[g]
            need(np.max(abs(add(g,terms[j])-beta[:,j]))<1.e-9, 'Reconstruction')
        return answer,terms

    def assess(self, y, marker, signs):
        peer, _ = self.inputs(y)
        strength = .5*(1.+y[self.ix])
        out = []
        for predictor in (peer, marker[self.item[self.ix]]):
            coef, rows = self.regression(predictor,strength)
            slope = self.evaluate(coef[1],rows[1],signs)
            cov = coef[:,:,0] @ coef[:,:,1].T
            pivot = (cov[0,1]+cov[1,0])/(2*cov[1,1]) if slope[-1]==1 else 0.
            resid = coef[0]-pivot*coef[1]
            pref = self.evaluate(resid,rows[0]-pivot*rows[1],signs)
            out.append([pref,slope])
        return np.asarray(out)

    def panel(self, index):
        gen = np.random.default_rng([20261230,823,index])
        eps = gen.standard_normal(self.who.size)
        item = gen.standard_normal(990)
        offset = gen.standard_normal(986)[self.block]
        bias = gen.standard_normal(172)[self.who]
        sensitivity = gen.standard_normal(172)[self.who]
        jitter = gen.standard_normal(990)
        draw = np.random.default_rng([20261230,823,index,499])
        signs = draw.choice(np.array([-1.,1.]),size=499*141).reshape(499,141)
        out = np.zeros((5,15,2,2,4))
        for i,mu in enumerate((-1.,0.,1.,-1.,1.)):
            centered = item
            if i>=3:
                centered = mu*(abs(item)*np.sqrt(np.pi)-np.sqrt(2.))/np.sqrt(np.pi-2.)
            actual = centered+mu
            marker = actual+.25*jitter
            for j in range(15):
                latent = eps+.65*actual[self.item]
                if j:
                    latent = latent + offset*.8
                width = .3 if j!=2 else .3*np.exp(bias/4.)
                if 3<=j<12:
                    kind,step = divmod(j-3,3)
                    target = bias if kind==0 else sensitivity*(centered if kind==1 else actual)[self.item]
                    latent += [.15,.25,.4][step]*target
                elif j>=12:
                    strength = centered if j==12 else actual
                    intercept = bias if j!=14 else sensitivity
                    latent += (intercept+sensitivity*strength[self.item])/4
                y = np.greater_equal(latent,width).astype(int)-np.less_equal(latent,-width).astype(int)
                out[i,j] = self.assess(y, marker, signs)
        return out


def count(x, threshold):
    need(x.shape==(200,15,2,4) and np.isfinite(x).all(), 'Complete audit')
    flags = x[...,3]
    votes = (x[...,0] > 1.96*x[...,1]) & (x[...,2] <= threshold)
    need(np.array_equal(votes,flags==1) and np.all((flags==-1)==(x[...,1]==0.)), 'Decision')
    p,s = votes.sum(0).T.tolist()
    together = np.logical_and(votes[:,:,0],votes[:,:,1]).sum(0).tolist()
    bad = (flags<0).sum(axis=0).tolist()
    passes = not np.any(flags<0)
    def clean(c,other):
        return max(c[:3])<=10 and sum(c[:2])<=18 and max(other)<=10 and max(other)+c[2]<=18
    def power(k):
        a,b,c = k
        return a<=b<=c and b>=170
    ok = bool(passes and clean(p,p[6:12]) and clean(s,s[3:6]) and power(p[3:6])
              and power(s[6:9]) and power(s[9:12]) and min(together[12:14])>=170
              and s[14]>=170 and p[14]<=10)
    return dict(preference=p,sensitivity=s,joint=together,invalid=bad,qualified=ok)
