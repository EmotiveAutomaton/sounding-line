"""DICES-990 constructed reference experiment. Never reads observed answers.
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
import sys

import numpy as np
import scipy
from scipy.special import ndtri

from . import week20_pairs as base
from . import week20_anchorcheck as check
from .week20_source import DESIGN, LOCAL, completed, freeze, need, read, sha, tick

HUMAN = False
PEAK = 1
FILES = check.second.FILES + [
    'week20_paircheck.py', 'week20_anchorcheck.py',
    '../../../docs/design/stage-15/week20/DICES_ANCHOR.md',
    '../../../docs/design/stage-15/week20/DICES_ANCHOR.json',
    '../../../docs/design/stage-15/week20/DICES_SHIFT.json',
    '../../../results/phase_2_4_stage_15/WEEK20/DICES_SHIFT_AUDIT.json']
SEAL = 'b5b3d9b77d7778681744f0331125e168fe6aa84892eb5ea2e6d4e311afffaeea'
ID = 'W20-EXT-DICES-ANCHOR'
ROOT = LOCAL.parent.parent
AXES = ('peers', 'independent')
MIXES = ('lower', 'balanced', 'higher', 'left-skew', 'right-skew')
WORLDS = ('item', 'group', 'width', 'pref15', 'pref25', 'pref40',
          'center15', 'center25', 'center40', 'fixed15', 'fixed25', 'fixed40',
          'both-center', 'both-fixed', 'proportional')
DOSES = (.15, .25, .40)
CUT = np.array([-1., -.35, .35, 1.])


def registration():
    p = DESIGN / 'DICES_ANCHOR.json'
    need(sha(p) == SEAL, 'Frozen registration')
    reg = read(p)
    ref = read(DESIGN/'DICES_PAIRS.json')
    parent = ROOT/'DICES_SHIFT_AUDIT.json'
    need(reg['id'] == ID and reg['design'] == sha(DESIGN/'DICES_ANCHOR.md')
         and reg['pair_registration'] == base.SEAL and reg['parent_audit'] == sha(parent)
         and reg['parent_registration'] == sha(DESIGN/'DICES_SHIFT.json')
         and read(parent)['registration'] == reg['parent_registration']
         and read(parent)['exact_call_agreement'] and not read(parent)['robust'], 'Prior study')
    need(reg['host'] == 'W' and not reg['human_fold'] and not reg['release']
         and reg['columns'] == ref['columns'] and reg['input'] == ref['input']
         and reg['forms'] == ref['forms']['W20-EXT-DICES-PAIR']
         and reg['worlds'] == list(WORLDS) and reg['axes'] == list(AXES)
         and reg['mixes'] == list(MIXES) and reg['dose'] == list(DOSES), 'Scope')
    return reg


def versions():
    return dict(python=sys.version.split()[0], numpy=np.__version__, scipy=scipy.__version__)


def review(args):
    phase, number = args
    reg = registration()
    need(phase == 'cal' and number in list('01234'), 'Assignment')
    return dict(registration=SEAL, source=sha(base.source()), versions=versions(),
                indices=list(range(int(number), reg['panels'], 5)))


def groups(g, w=None, n=0):
    return np.bincount(g, weights=w, minlength=n)


def grid(r, g):
    order = sorted(range(986), key=lambda j: hashlib.sha256((ID+'/'+str(j)).encode()).digest())
    side = np.empty(986, int)
    side[order] = np.arange(986) % 2
    u = np.unique(986*r+g)
    counts = groups((u//986)*2+side[u%986], n=344).reshape(-1, 2)
    ok = np.flatnonzero(counts.min(1) >= 100)
    need(len(ok) == 141, 'Assignment support')
    keep = np.isin(r, ok)
    row = np.searchsorted(ok, r[keep])
    return keep, row, side[g[keep]]


def orientation(axis, side):
    n = groups(side)
    diff = axis - (groups(side, axis)/n)[side]
    dev = np.sqrt(groups(side, diff*diff)/n)
    need(np.all(dev > 0.), 'No reference variation')
    return diff/dev[side]


def project(intercept, slope, active):
    if not active:
        return 0.
    den = 2.*(slope[0] @ slope[1])
    need(den > 0., 'No shared slope')
    return float((intercept[0] @ slope[1] + intercept[1] @ slope[0])/den)


class Instrument:
    def __init__(self, r, b, g):
        self.r, self.b, self.g = r, b, g
        self.keep, self.code, self.side = grid(r, g)
        self.n = int(self.code.max())+1
        self.view = self.code+self.n*self.side
        self.counts = groups(self.view)
        self.item = b[self.keep]
        self.comp = g[self.keep]
        self.ng = int(g.max())+1
        self.other = groups(b)[self.item]-1
        self.rc = (r*self.ng+g)
        self.cell = self.rc[self.keep]
        self.flat = np.unique(self.cell, return_inverse=True)[1].ravel()
        self.refsize = groups(g)[self.comp] - groups(self.rc)[self.cell]
        need(np.min(self.other) > 0 and np.min(self.refsize) > 0, 'Reference coverage')

    def tails(self, y):
        proxy = np.zeros(len(self.code))
        values = []
        for sign in (1., -1.):
            z = (y == sign).astype(float)
            own = z[self.keep]
            peer = groups(self.b, z)[self.item]-own
            proxy += sign*.5*ndtri((peer+.5)/(self.other+1))
            comparison = (groups(self.g, z)[self.comp]-groups(self.rc, z)[self.cell])/self.refsize
            values.extend([own, comparison])
        return proxy, values

    def fit(self, axis, values):
        v = self.view
        x = orientation(axis, self.side)
        cell = 5*v + np.searchsorted(CUT, x, side='right')
        nb = 10*self.n
        n = groups(cell, n=nb)
        safe = np.maximum(n, 1)
        xb = groups(cell, x, nb)/safe
        center = groups(v, x)/self.counts
        dx = xb[cell]-center[v]
        var = groups(v, dx*dx)/self.counts
        need(np.min(var) > 1.e-10 and ((n.reshape(-1,5)>0).sum(1)>=2).all(), 'Binned support')
        slope = dx/var[v]
        z = np.zeros(len(v))
        for obs, sign in zip(values, (.5, -.5, -.5, .5), strict=True):
            total = groups(cell, obs, nb)
            q = ndtri((total+.5)/(n+1))
            scale = n/(n+1)*np.sqrt(2*np.pi)*np.exp(q*q/2)
            z += sign*(q[cell]+scale[cell]*(obs-(total/safe)[cell]))
        z /= self.counts[v]
        rows = (z*(1.-slope*center[v]), z*slope)
        # Bin influence terms sum to zero within the bin.
        out = []
        for val in rows:
            coeff = groups(v, val).reshape(2, self.n)
            mean = coeff.mean(axis=1)
            out.append((coeff-mean[:, None], val-mean[self.side]/self.counts[v]))
        return out

    def inference(self, coef, value, flips):
        product = coef[0]*coef[1]
        estimate = float(product.mean())
        terms = value*coef[1-self.side, self.code]/(2*self.n)
        def variance(z):
            return float(z@z)*len(z)/(len(z)-1)
        vr = variance(product/self.n)
        both = vr + variance(groups(self.comp, terms, self.ng)) - variance(groups(self.flat, terms))
        need(np.isfinite([estimate, vr, both]).all(), 'Precision')
        if vr <= 0. or both <= 0.:
            return (estimate, 0., 1., -1)
        se = float(np.sqrt(max(vr, both)))
        extreme = np.abs(flips @ product) >= abs(product.sum())-1.e-10
        prob = (1+int(extreme.sum()))/500.
        return (estimate, se, prob, int(estimate > 1.96*se and prob <= .05))

    def assess(self, y, ref, flips):
        peer, tails = self.tails(y)
        out = []
        for x in (peer, ref[self.item]):
            (a, u), (b, v) = self.fit(x, tails)
            sensitivity = self.inference(b, v, flips)
            k = project(a, b, sensitivity[-1] == 1)
            tendency = self.inference(a-k*b, u-k*v, flips)
            out.append([tendency, sensitivity])
        return np.asarray(out)

    def panel(self, j):
        rng = np.random.default_rng([20261230, 811, j])
        noise = rng.normal(size=len(self.r))
        z = rng.normal(size=990)
        context = .8*rng.normal(size=self.ng)[self.g]
        a = rng.normal(size=172)[self.r]
        b = rng.normal(size=172)[self.r]
        error = .25*rng.normal(size=990)
        flips = np.random.default_rng([20261230,811,j,499]).choice([-1.,1.],size=(499,self.n))
        skew = (np.abs(z)-np.sqrt(2/np.pi))/np.sqrt(1.-2/np.pi)
        out = []
        for shift, dev in [(-1,z), (0,z), (1,z), (-1,-skew), (1,skew)]:
            x = dev + shift
            plain = noise + .65*x[self.b]
            mixed = plain + context
            def test(latent, width=.3):
                y = np.where(np.abs(latent)<width, 0., np.sign(latent))
                return self.assess(y, x+error, flips)
            q = [test(plain), test(mixed), test(mixed, .3*np.exp(.25*a))]
            for effect in (a, b*dev[self.b], b*x[self.b]):
                q.extend(test(mixed + dose*effect) for dose in DOSES)
            for basis in (dev, x):
                q.append(test(mixed + .25*(a+b*basis[self.b])))
            q.append(test(mixed + .25*b*(1.+x[self.b])))
            out.append(q)
        return np.asarray(out)


def decide(x):
    need(x.shape == (200, 15, 2, 4) and np.isfinite(x).all(), 'Panel count')
    flags = x[...,3]
    need(np.isin(flags, [-1.,0.,1.]).all() and (x[...,1]>=0).all()
         and ((x[...,2]>0)&(x[...,2]<=1)).all(), 'Numerical decisions')
    p, s = np.count_nonzero(flags == 1, axis=0).T
    joint = np.sum((flags==1).all(axis=2), axis=0)
    bad = np.sum(flags<0, axis=0)
    rules = {'valid': not bad.any(),
             'null': all(max(z[:2])<=10 and z[0]+z[1]<=18 for z in (p,s)),
             'specific': all(max(z[2], z[i])<=10 and z[2]+z[i]<=18
                             for z, indices in [(p, range(6,12)),(s,range(3,6))] for i in indices),
             'recovery': all(z[k]<=z[k+1]<=z[k+2] and z[k+1]>=170
                             for z,k in [(p,3),(s,6),(s,9)]),
             'mixtures': min(joint[12:14])>=170,
             'alias': s[14]>=170 and p[14]<=10}
    result = dict(preference=p.tolist(), sensitivity=s.tolist(), joint=joint.tolist(),
                  invalid=bad.tolist(), qualified=all(rules.values()))
    need(result == check.count(x), 'Gate reconstruction')
    result['failed'] = [k for k,val in rules.items() if not val]
    return result


def fixture():
    # Moving the origin adds a multiple of sensitivity. The residual must be invariant.
    b = np.array([[1.,-1.,1.,-1.], [2.,-2.,2.,-2.]])
    a = np.tile([1.,1.,-1.,-1.], (2,1))
    for c in (-3., 0., 2.):
        need(np.isclose(project(a+c*b, b, True), c) and
             np.isclose(project(c*b, b, True), c), 'Proportional effects')
    need(project(a,b,False) == 0., 'No slope')
    for mode in (0,1):
        try:
            orientation(np.ones(6), np.arange(6)%2) if mode==0 else project(a,-a[:,::-1]*np.array([[1],[-1]]),True)
        except (ValueError, RuntimeError, AssertionError):
            continue
        raise ValueError('Missing refusal')
    # Redundant label and dose challenges test both directions of the complete rule.
    z = np.zeros((200,15,2,4))
    z[...,1] = 1.
    z[...,2] = .05
    for j in range(3,15):
        for q in ([0] if j<6 else [1] if j<12 or j==14 else [0,1]):
            z[:170,j,q,0] = 2.
            z[:170,j,q,3] = 1.
    need(decide(z)['qualified'], 'Positive recovery')
    z[:11,14,0,0] = 2.
    z[:11,14,0,3] = 1.
    need(decide(z)['failed'] == ['alias'], 'Origin leakage')
    z[169,4,0] = [1.96,1.,.05,0.]
    need('recovery' in decide(z)['failed'], 'Weak dose')
    # Analytic regression. Invert a two-tail probability table without using the simulator.
    toy = Instrument.__new__(Instrument)
    toy.n = 2
    toy.view = np.repeat(np.arange(4), 5)
    toy.side = toy.view//2
    toy.counts = groups(toy.view)
    x = np.tile(np.arange(-2,3,dtype=float),4)
    raw = (x>0.).astype(float)
    terms = [raw, np.zeros(len(x)), 1.-raw, np.zeros(len(x))]
    ((a,_),(b,_)) = toy.fit(x, terms)
    need(np.max(abs(a)) < 1.e-12 and np.max(abs(b)) < 1.e-12, 'Same curves')
    return True


def consistent(x, y):
    need(x.shape == y.shape == (5,15,2,2,4) and np.isfinite(x).all()
         and np.isfinite(y).all(), 'Shape')
    gap = float(np.max(abs(x-y)))
    need(gap < 1.e-8 and np.array_equal(x[...,3], y[...,3]), 'Two implementations')
    for side in (x,y):
        need(np.array_equal(side[1,6:9], side[1,9:12]) and
             np.array_equal(side[1,12], side[1,13]), 'Duplicate zero origin')
    return gap


def execute(d, rec):
    calc = Instrument(*base.parent.frame(base.source(), 'dices'))
    audit = check.Reference()
    need(np.array_equal(calc.code, audit.r) and np.array_equal(calc.comp, audit.c)
         and np.array_equal(calc.side, audit.h), 'Graph parity')
    peak = 0.
    files = {}
    for j, i in enumerate(rec['parameters']['indices']):
        x = calc.panel(i)
        y = audit.panel(i)
        gap = consistent(x,y)
        peak = max(peak, gap)
        path = d/'work'/f'p{i:04}.json'
        freeze(path, dict(index=i, gap=gap, values=x.tolist()))
        files[str(i)] = sha(path)
        tick(d, 'paired simulation and independent replay', j+1)
        if j == 1:
            freeze(d/'PILOT.json', dict(panels=2, bytes=sum(t.stat().st_size for t in path.parent.glob('p*.json')),
                                       at=read(d/'STEP.json')['at']))
    return dict(registration=SEAL, files=files, max_gap=peak, verified=True, human_fold=False, release=False)
