"""Independent exploratory continuous-strength DICES calibration, synthetic only.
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
from scipy.special import ndtr

from . import week20_anchor as old
from . import week20_curvecheck as check
from .week20_source import DESIGN, freeze, need, read, sha, tick

HUMAN = False
PEAK = 1
FILES = old.FILES + [
    'week20_pairs.py', 'week20_anchor.py', 'week20_curvecheck.py',
    '../../../docs/design/stage-15/week20/DICES_CONTINUOUS.md',
    '../../../docs/design/stage-15/week20/DICES_CONTINUOUS.json',
    '../../../results/phase_2_4_stage_15/WEEK20/DICES_ANCHOR_AUDIT.json']
SEAL = '43aefee570c6bb03cdec905380ea70d06028e339e1d467d72c15d392105ce525'
ID = 'W20-EXT-DICES-CONTINUOUS'
base = old.base
versions = old.versions
groups = old.groups
DOSES = old.DOSES


def registration():
    p = DESIGN/'DICES_CONTINUOUS.json'
    need(sha(p)==SEAL, 'Continuous registration')
    cfg = read(p)
    prior = old.registration()
    path = old.ROOT/'DICES_ANCHOR_AUDIT.json'
    audit = read(path)
    need(cfg['parent']==prior['id'] and cfg['parent_registration']==old.SEAL
         and audit['registration']==old.SEAL and audit['exact_call_agreement']
         and not any(audit['qualified'].values()) and sha(path)==cfg['parent_audit'],
         'Frozen predecessor')
    need(cfg['id']==ID and cfg['design']==sha(DESIGN/'DICES_CONTINUOUS.md')
         and cfg['seed']==[20261230,823] and cfg['joint']==.025 and cfg['marginal']==.05,
         'Design')
    for k in ['pair_registration','input','columns','forms','anchor_noise','panels',
              'indices','axes','mixes','worlds','dose','groups_per_view','eligible',
              'host','gear','workers','threads','gpu','human_fold','release']:
        need(prior[k]==cfg[k], 'Scope')
    return cfg


def review(args):
    phase, number = args
    reg = registration()
    need(phase == 'cal' and number in list('01234'), 'Assignment')
    return dict(registration=SEAL, source=sha(base.source()), versions=versions(),
                indices=list(range(int(number), reg['panels'], 5)))



class Instrument(old.Instrument):
    def fit(self, raw, y):
        x = old.orientation(raw,self.side)
        g = self.view
        m = self.counts
        xx = x*x
        need((m*groups(g,xx)-groups(g,x)**2 > 1.e-9).all(), 'Flat code')
        a = np.zeros(len(m))
        b = a.copy()
        for step in range(5):
            t = a[g]+b[g]*x
            score = y-ndtr(t)
            w = np.exp(-.5*t*t)/np.sqrt(2.*np.pi)
            h, c, f = 1.+groups(g,w), groups(g,w*x), 1.+groups(g,w*xx)
            det = h*f-c*c
            need((det>0).all(), 'Working rank')
            if step==4:
                break
            p, q = groups(g,score)-a, groups(g,x*score)-b
            da, db = (p*f-q*c)/det, (q*h-p*c)/det
            d = np.maximum(1.,np.hypot(da,db))
            a += da/d
            b += db/d
        out = []
        val = score/det[g]
        for coef,z in ((a,val*(f[g]-x*c[g])),(b,val*(x*h[g]-c[g]))):
            mat = coef.reshape(2,self.n)
            mat -= mat.mean(axis=1,keepdims=True)
            z += ((coef-groups(g,z))/m)[g]
            need(np.max(abs(groups(g,z)-coef))<1.e-9, 'Influence sum')
            out.append((mat,z))
        return out

    def assess(self, y, ref, flips):
        peer,_ = self.tails(y)
        ans = .5+.5*y[self.keep]
        out = []
        for x in (peer,ref[self.item]):
            (a,u),(b,v) = self.fit(x,ans)
            sensitivity = self.inference(b,v,flips)
            k = old.project(a,b,sensitivity[-1]==1)
            tendency = self.inference(a-k*b,u-k*v,flips)
            out.append([tendency,sensitivity])
        return np.asarray(out)

    def panel(self, j):
        rng = np.random.default_rng([20261230, 823, j])
        noise = rng.normal(size=len(self.r))
        z = rng.normal(size=990)
        context = .8*rng.normal(size=self.ng)[self.g]
        a = rng.normal(size=172)[self.r]
        b = rng.normal(size=172)[self.r]
        error = .25*rng.normal(size=990)
        flips = np.random.default_rng([20261230,823,j,499]).choice([-1.,1.],size=(499,self.n))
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


def decide(data, threshold=.025):
    need(threshold in (.05,.025), 'Frozen screens')
    x = data.copy()
    need(np.isin(x[...,3],[-1.,0.,1.]).all() and
         np.array_equal(x[...,3]==1.,(x[...,0]>1.96*x[...,1]) & (x[...,2]<=.05)),
         'Base sign flag')
    x[...,3][(x[...,3]==1.) & (x[...,2]>threshold)] = 0.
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
    need(result == check.count(x, threshold), 'Gate reconstruction')
    result['failed'] = [k for k,val in rules.items() if not val]
    return result


def fixture():
    need(old.fixture(), 'Parent checks')
    obj = Instrument.__new__(Instrument)
    obj.n = 2
    obj.view = np.repeat(np.arange(4), 4)
    obj.counts = groups(obj.view)
    obj.side = obj.view//2
    x = np.tile([-1.,-1.,1.,1.],4)
    y = np.array([1.,0.,1.,0.]*4)
    for mat,terms in obj.fit(x,y):
        need(np.max(abs(mat)) < 1.e-10, 'Balanced')
    try:
        obj.fit(np.repeat([-1.,1.,-1.,1.],4),y)
    except ValueError:
        pass
    else:
        raise ValueError('Flat predictor accepted')
    buf = np.zeros((200,15,2,4))
    buf[...,1]=1.
    buf[...,2]=.024
    for j in range(3,15):
        for i in ([0] if j<6 else [1] if j<12 or j==14 else [0,1]):
            buf[:170,j,i,0]=2.
            buf[:170,j,i,3]=1.
    need(decide(buf)['qualified'],'Positive')
    buf[:11,14,0,0]=2.
    buf[:11,14,0,3]=1.
    need(decide(buf)['failed']==['alias'],'False double')
    buf[:11,14,0,2]=.026
    need(decide(buf)['qualified'] and not decide(buf,.05)['qualified'],'Two screens')
    return True


def consistent(x,y):
    gap = old.consistent(x,y)
    need(np.array_equal((x[...,3]==1)&(x[...,2]<=.025),
                        (y[...,3]==1)&(y[...,2]<=.025)), 'Joint flags')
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
