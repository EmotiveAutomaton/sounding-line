"""Common-field holdouts and person-half reproducibility.

DESIGN CHECK (2026-12-19)
Lessons read: LESSONS sections 2–5 and CONTROLS section 1.
Gates, null/alternative/direction: under the null the contextual map and
the training marginal have the same expected held log probability. Under the
alternative the map improves by more than .005 nats with lower bound above zero.
Failure direction: shared participants or a common report style inflate
apparent transport. Different item base rates can mask a useful association.
Verdict bands per arm, exhaustive: failed exclusion or nonfinite scores void
the comparison. At or below either threshold retain a description only.
Above both thresholds retain an exploratory screen pending the null search.
"""
import time
from pathlib import Path
import numpy as np
from scipy.optimize import linear_sum_assignment
from scipy.special import softmax
from scipy.linalg import subspace_angles
from . import week14 as w, week14_transport as t
from .week14_common import means, interval
from runners.stage14.common import read, freeze, atomic

GRID = (1, 2, 3, 4, 5, 6, 8, 10, 12)
BITS = ((np.arange(32)[:, None] >> np.arange(5)) & 1).astype(float)
FEATURES = np.column_stack([np.ones(32), BITS, *[BITS[:, i]*BITS[:, j]
                           for i in range(5) for j in range(i)]])
SITUATION = w.rng('situation-grid').permutation(32) % 5


def inputs(u):
    return {**t.inputs(u), Path(t.__file__): None, w.DESIGN/'RESERVE.md': None,
            w.REPO/'tools/week14_reserve.py': None}


def cdf_to_mass(a):
    b = np.maximum.accumulate(np.clip(a.reshape(len(a), -1, 5), 0, 1), axis=2)
    q = np.diff(b, axis=2, prepend=0., append=1.)
    return .999*q + .001/6


def table(c, z, p):
    # Each contributor has unit total mass within the selected fold.
    _, ix, counts = np.unique(p, return_inverse=True, return_counts=True)
    wt = 1./counts[ix]
    mass = np.bincount(c, weights=wt, minlength=32)
    sums = np.zeros((32, z.shape[1]))
    np.add.at(sums, c, wt[:, None]*z)
    avg = sums.sum(0)/mass.sum()
    used = mass > 0
    return np.flatnonzero(used), ((sums+5*avg)/(mass+5)[:, None])[used], mass[used], avg


def mapper(x, mass):
    return np.linalg.solve((x.T*mass)@x + np.diag([0.]+[1.]*(x.shape[1]-1)), x.T*mass)


def simplex(a):
    s = np.sort(a, axis=1)[:, ::-1]
    shifts = (np.cumsum(s, axis=1)-1)/np.arange(1, s.shape[1]+1)
    return np.maximum(0, a-shifts.max(1, keepdims=True))


def learn(a, weight, size, method, gen):
    count = len(a)
    choose = gen.choice(count, size, replace=False)
    basis = a[choose].copy()
    coef = gen.random((count, size))
    coef /= coef.sum(1, keepdims=True)
    vertices = np.eye(count)[choose]
    for _ in range(35):
        if method in ('centers', 'mixture'):
            distance = ((a[:, None]-basis)**2).sum(-1)
            if method == 'centers':
                coef = np.eye(size)[distance.argmin(1)]
            else:
                coef = softmax(-distance/max(.001, np.var(a, axis=0).sum()*.25), axis=1)
            ctr = coef.T*weight
            occupied = ctr.sum(1)>1e-10
            basis[occupied] = (ctr[occupied]@a)/ctr[occupied].sum(1)[:, None]
        elif method == 'simplex':
            # Alternating projected steps. Both sets of weights sum to one.
            coef = simplex(coef - ((coef@basis-a)@basis.T)/(np.square(basis).sum()+1e-8))
            grad = (coef.T*weight)@(coef@basis-a)@a.T
            vertices = simplex(vertices-grad/((weight@np.square(coef)).sum()*np.square(a).sum()+1e-8))
            basis = vertices@a
        else:
            w.require(method == 'factors', 'Unknown family')
            coef *= (a@basis.T)/(coef@(basis@basis.T)+.001)
            h = coef.T*weight
            basis *= (h@a)/((h@coef)@basis+1e-8)
            norm = np.maximum(np.linalg.norm(basis, axis=1), 1e-8)
            basis /= norm[:, None]
            coef *= norm
    return coef, basis


def component(model, size, data, key):
    (cells, a, weight, avg), dc, dy, dp = data
    x = FEATURES[cells]
    proj = FEATURES@mapper(x, weight)
    if model == 'ordinal':
        u, singular, axes = np.linalg.svd((proj[cells]@a-avg)*np.sqrt(weight[:, None]),
                                          full_matrices=False)
        if size > int((singular>1e-9).sum()):
            return None
        coord = (proj@a-avg)@axes[:size].T
        return avg+coord@axes[:size], coord, axes[:size], 1
    if size > len(cells):
        return None
    best = None
    starts = 1 if size == 1 and model != 'factors' else 3
    for i in range(starts):
        coef, basis = learn(a, weight, size, model, w.rng(key, model, size, i))
        if model == 'factors':
            out = np.maximum(proj@coef, 0.)
        else:
            out = softmax(proj@np.log(coef+.001), axis=1)
            if model == 'centers':
                out = np.eye(size)[out.argmax(1)]
        pred = out@basis
        loss = means(t.loss(cdf_to_mass(pred)[dc], dy), dp).mean()
        w.require(np.isfinite(loss), 'Development failure')
        if best is None or loss < best[0]:
            best = (loss, pred, out, basis, starts)
    return best[1:]


def split_data(c, z, y, p, ids, key):
    people = w.rng(key, 'develop').permutation(np.unique(p[ids]))
    dev = ids & np.isin(p, people[::5])
    fit = ids & ~dev
    w.require(fit.any() and dev.any() and not np.intersect1d(p[fit], p[dev]).size,
              'No distinct development fold')
    return table(c[fit], z[fit], p[fit]), c[dev], y[dev], p[dev]


def references(data):
    (cells, a, weight, avg), _, _, _ = data
    direct = FEATURES@mapper(FEATURES[cells], weight)@a
    out = {'Direct': direct}
    axes = np.linalg.svd((direct[cells]-avg)*np.sqrt(weight[:, None]), full_matrices=False)[2]
    for r in (1, 2):
        v = (direct-avg)@axes[:r].T
        # Standardize using training cells only.
        v /= np.maximum(v[cells].std(0), .0001)
        design = np.column_stack([np.ones(32), v, v*v, *([v.prod(1)] if r==2 else [])])
        out['Quadratic '+str(r)] = design@mapper(design[cells], weight)@a
    return out


def crossed(c, y, z, p, key, model):
    people = w.rng('outer', key).permutation(p.max()+1)[p]%5
    seen = np.zeros(len(c), int)
    scores = {}
    empty = 0
    for i in range(5):
        for j in range(5):
            test = (people==i) & (SITUATION[c]==j)
            train = (people!=i) & (SITUATION[c]!=j)
            if not test.any():
                empty += 1
                continue
            seen[test] += 1
            data = split_data(c, z, y, p, train, (key, i, j))
            avg = data[0][-1]
            marginal = t.loss(cdf_to_mass(avg[None]), y[test])
            candidates = references(data) if model=='ordinal' else {}
            for size in GRID:
                fit = component(model, size, data, (key, i, j))
                if fit is not None:
                    candidates['Size '+str(size)] = fit[0]
            for name, pred in candidates.items():
                v = scores.setdefault(name, np.full(len(c), np.nan))
                v[test] = marginal-t.loss(cdf_to_mass(pred)[c[test]], y[test])
    w.require(np.all(seen==1), 'Incomplete joint exclusion')
    return scores, empty


def stability(left, right):
    # Each column describes a component's departure from the all-low prediction
    # across the same fixed grid. Match full panel-by-item contributions.
    def signatures(fit):
        pred, coeff, basis, _ = fit
        # Center the coefficient trajectories at the all-low case. For
        # mixtures center the vertices on their barycenter. Centering both
        # on the same hard assignment erases one vertex by construction.
        centered = basis-basis.mean(0) if np.allclose(coeff.sum(1), 1) else basis
        a = np.einsum('nk,kd->knd', coeff-coeff[0], centered).reshape(len(basis), -1)
        lengths = np.linalg.norm(a, axis=1)
        a /= np.maximum(lengths[:, None], 1e-9)
        a[lengths<1e-9] = 0
        return a, np.mean(np.abs(coeff)>1e-4)
    a, left_mass = signatures(left)
    b, right_mass = signatures(right)
    cosine = np.clip(a@b.T, -1, 1)
    ij = linear_sum_assignment(-cosine)
    angles = subspace_angles(a.T,b.T)
    collapsed = (np.linalg.norm(a,axis=1)<1e-9) | (np.linalg.norm(b[ij[1]],axis=1)<1e-9)
    return [float(np.median(cosine[ij])), float(collapsed.mean()),
            float(np.degrees(angles.max())) if len(angles) else 90.,
            float(.5*(left_mass+right_mass))]


def halves(c, y, z, p, key, model, j):
    side = w.rng('halves',key,j).permutation(p.max()+1)[p]%2
    halves = [split_data(c,z,y,p,side==i,(key,'half',j,i)) for i in range(2)]
    output = {}
    for size in GRID:
        pair = [component(model,size,data,(key,'half',j,i)) for i,data in enumerate(halves)]
        if all(x is not None for x in pair):
            output[str(size)] = stability(*pair)
    return output

def fixture(u):
    model = u.split('-')[1]
    # More than five effective contributors per cell after shrinkage.
    p = np.repeat(np.arange(400), 32)
    c = np.tile(np.arange(32), 400)
    y = np.column_stack([BITS[c,j]*5 for j in range(5)]).astype(int)
    z = (y[:,:,None]<=np.arange(5)).reshape(len(c),-1).astype(float)
    data = split_data(c,z,y,p,p>=0,'known')
    fit = component(model,2,data,'known')
    q = cdf_to_mass(fit[0])
    w.require(np.allclose(q.sum(2),1) and (q>0).all(), 'Invalid probabilities')
    pred = references(data)['Direct']
    w.require(t.loss(cdf_to_mass(pred)[c],y).mean()<.5, 'Failed planted mapping')
    comparison = stability(fit,fit)
    w.require(comparison[0]>.99 and comparison[1]==0, 'Failed self match')
    w.require(np.allclose(simplex(np.array([[2.,1.,0.]])),[[1.,0.,0.]]), 'Projection')
    w.require(np.allclose(cdf_to_mass(np.ones((2,5)))[:,0,0], .999+.001/6), 'Floor mass')
    w.require(np.allclose(cdf_to_mass(np.zeros((2,5)))[:,0,-1], .999+.001/6), 'Ceiling mass')
    return dict(family=model, check='known map, probability, self alignment and simplex')


def run(u,d):
    t.mapping()
    _, model, key = u.split('-')
    x,y,p,total = t.panel(key)
    c = (x>=3).astype(int)@(1<<np.arange(5))
    z = (y[:,:,None]<=np.arange(5)).reshape(len(c),-1).astype(float)
    scores,empty = crossed(c,y,z,p,key,model)
    rows = [['Contributors',int(p.max()+1),'people'], ['Complete forms',len(c),'reports'],
            ['Excluded forms',int(total-len(c)),'reports'], ['Empty intersections',empty,'folds']]
    iv, sizes = {}, {}
    for name, v in scores.items():
        rows.append([name+' scored',int(np.isfinite(v).sum()),'reports'])
        if not np.isfinite(v).all():
            continue
        a = means(v,p)
        label = name+' gain'
        rows.extend([[label,float(a.mean()),'nats per item'],
                     [name+' episode gain',float(v.mean()),'nats per item']])
        iv[label] = interval(a,(u,name))
        sizes[label] = len(a)
    prev = d.with_name(u)
    review = read(d/'RESERVATION.json')['review']['review']
    pin = w.digest(read(w.STATE/'reviews'/review)['pins'])
    pairs = []
    start = time.process_time()
    for j in range(0,100,5):
        name = f'halves-{j:03}.json'
        saved = prev/name
        if prev!=d and saved.is_file():
            r = read(saved)
            w.require(r['pin']==pin and r['j']==j and w.digest(r['rows'])==r['digest']
                      and len(r['rows'])==5, 'Invalid resume group')
        else:
            group = [halves(c,y,z,p,key,model,i) for i in range(j,j+5)]
            r = dict(pin=pin,j=j,rows=group,digest=w.digest(group))
        freeze(d/name,r)
        pairs.extend(r['rows'])
        atomic(d/'split-progress.json',dict(finished=len(pairs),cpu=time.process_time()-start))
    for k in GRID:
        a = np.array([r[str(k)] for r in pairs if str(k) in r])
        prefix = f'Size {k} '
        rows.append([prefix+'paired fits',len(a),'splits'])
        if len(a)<20:
            continue
        label = prefix+'median match'
        rows.extend([[label,float(np.median(a[:,0])),'cosine'],
                     [prefix+'collapsed share',float(a[:,1].mean()),'fraction'],
                     [prefix+'largest angle median',float(np.median(a[:,2])),'degrees'],
                     [prefix+'active coefficient share',float(a[:,3].mean()),'fraction']])
        sizes[label] = len(a)
        iv[label] = list(map(float,np.quantile(a[:,0],[.025,.975])))
    return w.report(f'How well does the {model} model predict a new person in a held situation in {key}?',
        t.di.SOURCE+f'. Diary {key}, five shared predictors and twelve simultaneous ordinal items on complete forms from people with six or more interactions.',
        'Hold out each of five groups of people crossed with each of five groups of binary midpoint contexts. Compare frozen probabilities with the training marginal. Average over items, forms and then contributors. Gain intervals resample people 2,000 times. Match all-low-centered grid contributions across 100 independent person splits. Cosine ranges cover the middle 95% of splits.',
        rows,'Exposed simultaneous reports only. Activity and role are outside this common-field comparison. Similarity alone cannot establish a reproducible corner. Size is model capacity. Collapsed or indistinguishable components supply no count of human feelings.',
        intervals=iv,sizes=sizes)
