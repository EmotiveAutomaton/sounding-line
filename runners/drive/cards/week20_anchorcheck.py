"""Second construction of the two-view reference study using a dense grouped design.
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
import hashlib

import numpy as np
from scipy.special import erfinv
from . import week20_paircheck as second
from .week20_source import need


def add(key, a=None, m=0):
    return np.bincount(key, weights=a, minlength=m)


def zscore(prob):
    return np.sqrt(2.)*erfinv(2.*prob-1.)


class Reference:
    def __init__(self, frame=None):
        self.who, self.item, self.block = second.graph() if frame is None else frame
        # Build memberships by counting presence in a dense code-by-group matrix.
        rank = sorted((hashlib.sha256(b'W20-EXT-DICES-ANCHOR/%d' % i).hexdigest(), i)
                      for i in range(986))
        labels = np.array([i for _,i in rank])
        observed = np.zeros((172,986), bool)
        observed[self.who,self.block] = True
        count = observed[:,labels].reshape(172,493,2).sum(axis=1)
        included = (count[:,0]>=100) & (count[:,1]>=100)
        need(included.sum()==141, 'Reference panel')
        self.ix = np.flatnonzero(included[self.who])
        self.r = np.cumsum(included)[self.who[self.ix]]-1
        self.c = self.block[self.ix]
        self.h = np.isin(self.c, labels[1::2]).astype(int)
        self.id = self.r*2+self.h
        self.m = add(self.id)
        self.pair = self.who+172*self.block
        self.rc = self.pair[self.ix]
        self.occupied = np.unique(self.rc)
        self.others = add(self.block)[self.c]-add(self.pair)[self.rc]
        self.nitem = add(self.item)[self.item[self.ix]]
        need(self.others.min()>0 and len(self.m)==282, 'Reference support')

    def inputs(self, answers):
        item_z = np.zeros(self.ix.size)
        four = []
        for value in (1,-1):
            one = np.equal(answers,value).astype(float)
            left = add(self.item,one)[self.item[self.ix]]-one[self.ix]
            item_z += value*zscore((.5+left)/self.nitem)/2.
            rest = add(self.block,one)[self.c]-add(self.pair,one)[self.rc]
            four += [one[self.ix],rest/self.others]
        return item_z, four

    def regression(self, raw, tails):
        x = np.empty_like(raw)
        for j in (0,1):
            use = self.h==j
            sel = raw[use]
            need(sel.std()>0, 'Constant axis')
            x[use] = (sel-sel.mean())/sel.std()
        index = 5*self.id+np.digitize(x, [-1.,-.35,.35,1.])
        n = add(index, m=1410)
        denom = n.clip(min=1)
        xs = add(index,x,1410)/denom
        # Invert the weighted two-column normal equations explicitly.
        sx = (n*xs).reshape(282,5).sum(1)
        xx = (n*xs**2).reshape(282,5).sum(1)
        det = self.m*xx - sx**2
        need((det>1.e-10*self.m**2).all() and ((n.reshape(282,5)>0).sum(1)>1).all(),
             'Rank of reference fit')
        location = np.zeros(1410)
        correction = np.zeros(len(x))
        for a,factor in zip(tails,[1,-1,-1,1],strict=True):
            cnt = add(index,a,1410)
            q = zscore((cnt+.5)/(n+1))
            location += factor*q*.5
            density = np.exp(-q*q/2)/np.sqrt(2*np.pi)
            correction += factor*(n[index]*a-cnt[index])/(2*(n[index]+1)*density[index])
        b0 = (n*location).reshape(282,5).sum(1)
        b1 = (n*location*xs).reshape(282,5).sum(1)
        coef = np.array([(b0*xx-b1*sx)/det, (self.m*b1-sx*b0)/det]).reshape(2,141,2)
        mu = coef.mean(axis=1)
        coef -= mu[:,None,:]
        expand = (location[index]+correction)/det[self.id]
        basis = xs[index]
        rows = np.array([xx[self.id]-basis*sx[self.id], self.m[self.id]*basis-sx[self.id]])*expand
        rows -= mu[:,self.h]/self.m[self.id]
        return coef, rows

    def evaluate(self, coeff, row, signs):
        pair = np.prod(coeff,axis=1)
        raw = np.sum(pair)
        val = raw/141
        score = row*coeff[self.r, 1-self.h]*.5
        def moment(u):
            return np.sum(np.square(u))/(1.-1./u.size)
        inter = add(self.rc,score)[self.occupied]
        rc = moment(pair)
        var = rc + (moment(add(self.c,score,986))-moment(inter))
        need(np.isfinite([val,rc,var]).all(), 'Invalid moments')
        if var<=0 or rc<=0:
            return [float(val),0.,1.,-1]
        tail = np.count_nonzero(np.abs(pair@signs.T)+1.e-10 >= abs(raw))
        chance = float(1+tail)/500.
        std = np.sqrt(max(var,rc))/141
        return [float(val),float(std),chance,int(val/std>1.96 and chance<=.05)]

    def assess(self, y, marker, signs):
        peer, terms = self.inputs(y)
        out = []
        for predictor in (peer,marker[self.item[self.ix]]):
            coef, rows = self.regression(predictor, terms)
            slope = self.evaluate(coef[1],rows[1],signs)
            cov = coef[:,:,0] @ coef[:,:,1].T
            pivot = (cov[0,1]+cov[1,0])/(2*cov[1,1]) if slope[-1]==1 else 0.
            resid = coef[0]-pivot*coef[1]
            pref = self.evaluate(resid,rows[0]-pivot*rows[1],signs)
            out.append([pref,slope])
        return np.asarray(out)

    def panel(self, index):
        gen = np.random.default_rng([20261230,811,index])
        eps = gen.standard_normal(self.who.size)
        item = gen.standard_normal(990)
        offset = gen.standard_normal(986)[self.block]
        bias = gen.standard_normal(172)[self.who]
        sensitivity = gen.standard_normal(172)[self.who]
        jitter = gen.standard_normal(990)
        draw = np.random.default_rng([20261230,811,index,499])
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


def count(x):
    need(x.shape==(200,15,2,4) and np.isfinite(x).all(), 'Complete audit')
    flags = x[...,3]
    votes = (x[...,0] > 1.96*x[...,1]) & (x[...,2] <= .05)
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
