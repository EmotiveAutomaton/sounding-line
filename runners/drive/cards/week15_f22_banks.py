"""Exploratory F22 calibration banks, with no human outcome branch.
DESIGN CHECK (2026-12-22)
Lessons read: LESSONS sections 3, 4 and 5 and CONTROLS section 1.
Gates, null/alternative/direction: a null or non-target rival should clear
a one-sided threshold infrequently. Under the alternative a larger plant should increase
detection. The failure direction is upward from a shared response or
unstable denominator, downward from low coverage or a weak proxy.
Verdict bands per arm, exhaustive: invalid data stop. More than 20 false
calls, non-rising recovery or fewer than 160 at the top holds the method.
Otherwise report only the first qualifying size in this simulation.
"""
from .week15 import require, rng, digest, report, read, freeze
from runners.stage14.common import atomic, now
import numpy as np

ARMS = ('NOTHING', 'LEVEL', 'XLEVEL', 'GENERAL', 'CARRY', 'LAG25', 'LAG50', 'LAG100')
MARKERS = ('NONE', 'ANXIETY', 'EITHER', 'ANGER10', 'ANGER20', 'ANGER40')
TRAITS = ('Extraversion', 'Agreeableness', 'Neuroticism')


def checkpoint(d, name, compute, token):
    path = d / (name + '.json')
    if not path.is_file():
        body = compute()
        freeze(path, dict(token=token, name=name, body=body, digest=digest(body)))
    z = read(path)
    require(z['token'] == token and z['name'] == name and z['digest'] == digest(z['body']),
            'Invalid checkpoint')
    return z['body']


def qualify(counts):
    return max(counts[:-3]) <= 20 and counts[-3] < counts[-2] < counts[-1] and counts[-1] >= 160


def wilson(k, n):
    z = 1.959963984540054
    p = k/n
    t = z*z/n
    m = (p+t/2)/(1+t)
    h = z*np.sqrt((p*(1-p)+t/4)/n)/(1+t)
    return [max(0., float(m-h)), min(1., float(m+h))]


def assess(scores, labels, arms, marker):
    # [reference + arms, worlds, readout, statistic / base support]
    n = len(scores[0])
    require(scores.shape == (len(arms)+1, n, len(labels), 2) and np.isfinite(scores).all(), 'Bank size')
    lim = np.quantile(scores[0,:,:,0], .95, axis=0)
    if marker:
        lim = np.maximum(lim, 0.)
    hits = scores[1:,:,:,0] > lim
    joint = hits & (scores[1:,:,:,1] > .5)
    rows, intervals, qualified = [], {}, []
    for j, label in enumerate(labels):
        rows.append([label+' threshold', float(lim[j]), 'SD' if marker else 'change'])
        counts = joint[:,:,j].sum(1).tolist()
        for k, arm in enumerate(arms):
            name = label+' '+arm
            if not marker:
                rows.append([name+' detections', int(hits[k,:,j].sum()), 'of 200'])
                rows.append([name+' base passes', int(scores[k+1,:,j,1].sum()), 'of 200'])
            rows.append([name+' passes', counts[k], 'of 200'])
            rows.append([name+' rate', counts[k]/n, 'proportion'])
            intervals[name+' rate'] = wilson(counts[k], n)
        rising = counts[-3] < counts[-2] < counts[-1]
        rows.append([label+' rising', int(rising), 'indicator'])
        ok = qualify(counts)
        rows.append([label+' qualified', int(ok), 'indicator'])
        if ok:
            qualified.append(label)
            sizes = (.1,.2,.4) if marker else (.25,.5,1.)
            rows.append([label+' minimum dose', next(x for x,k in zip(sizes,counts[-3:]) if k>=160),
                         'SD' if marker else 'fraction of base'])
    return rows, intervals, qualified


def expand(layout, copies, wide):
    raw, coef, sd, people, a, b, levels = layout
    stride = int(max(a.max(), b.max())) + 1
    def stack(v, shift):
        return (v[None,:] + np.arange(copies)[:,None]*shift).ravel()
    g = stack(people, int(people.max()+1) if wide else 0)
    order = np.argsort(g, kind='stable')
    first = np.r_[0, np.flatnonzero(np.diff(g[order]))+1]
    groups = [stack(v,len(a)) for v in levels]
    return np.tile(raw,(copies,1,1)),coef,sd,g,stack(a,stride),stack(b,stride),groups,order,first


def changes(coef, fit, interactions):
    # Each row is one outcome. Interaction columns are candidate traits.
    require(np.all(np.abs(coef)>1e-10), 'Zero planted reference')
    relative, fixed = [], []
    for j in range(3):
        other = np.arange(4) != j
        b = coef[other]
        v = interactions[:,j]
        denom = fit[:,j]
        ratios = np.divide(v,denom,out=np.zeros(4),where=np.abs(denom)>=1e-10)
        relative.append(ratios[j]-ratios[other].mean())
        fixed.append(v[j]/coef[j] - b@v[other]/(b@b))
    return np.r_[relative, fixed]


def arrow(layout, arm, gen):
    raw,coef,sd,g,a,b,groups,order,first = layout
    n = len(first)
    trait = gen.normal(size=(n,3))
    trait = (trait-trait.mean(0))/trait.std(0)
    outside = np.c_[trait,np.zeros(n)]
    level = gen.normal(size=(n,4))
    if arm in ('LEVEL','XLEVEL'):
        level += outside
    t = trait[g]
    direction = outside[g]
    scale = float(arm[3:])/100 if arm.startswith('LAG') else 0.
    lagged = coef[:,0]*(1+scale*direction)
    if arm == 'GENERAL':
        lagged *= 1+.3*t.sum(1,keepdims=True)
    carry = coef[:,1]+(.15*direction if arm=='CARRY' else 0)
    offset = .3*direction if arm=='XLEVEL' else 0.
    early = raw[:,0]+offset
    late = raw[:,2]+offset
    base = early*lagged + late*coef[:,2] + raw[:,3]*coef[:,3] + gen.normal(size=early.shape)*sd
    y = gen.normal(size=(max(a.max(),b.max())+1,4))*sd
    for ix in groups:
        y[b[ix]] = base[ix]+y[a[ix]]*(carry if carry.ndim==1 else carry[ix])
    arr = np.stack((early,y[a]+level[g],late,raw[:,3],y[b]+level[g]),1)[order]
    sizes = np.diff(np.r_[first,len(g)])
    arr -= np.repeat(np.add.reduceat(arr,first,axis=0)/sizes[:,None,None],sizes,axis=0)
    t = t[order]
    betas, passed = [], []
    for k in range(4):
        x = np.ascontiguousarray(arr[:,:4,k])
        target = np.ascontiguousarray(arr[:,4,k])
        inv = np.linalg.inv(x.T@x)
        coef0 = inv@(x.T@target)
        score = (target-x@coef0)*(x@inv[:,0])
        group_score = np.add.reduceat(score,first)
        se = np.sqrt(group_score@group_score*n/(n-1))
        passed.append(float(se>0 and abs(coef0[0])>=5*se))
        fits = []
        for j in range(3):
            design = np.column_stack([x,x*t[:,j,None]])
            fits.append(np.linalg.solve(design.T@design,design.T@target)[[0,4]])
        betas.append(fits)
    fits = np.array(betas)
    # The main effect is estimated separately in each interaction model.
    vals = changes(coef[:,0],fits[:,:,0],fits[:,:,1])
    return np.column_stack([vals,passed[:3]*2]).tolist()


def direct(y, layout):
    from . import week15_preempt as pre
    g,a,b = layout[:3]
    dy = pre.center(y,g)[0]
    eligible = dy[a,0]>=1
    angry, anxious = (dy[b,k]>=1 for k in (1,2))
    only_a = eligible & angry & ~anxious
    only_x = eligible & anxious & ~angry
    require(only_a.any() and only_x.any(), 'Empty marker side')
    falls = (y[a,0]-y[b,0])/dy[:,0].std(ddof=1)
    return float(falls[only_a].mean()-falls[only_x].mean())


def marker(lay, model, arm, gen):
    from . import week15_preempt as pre
    _,base,sd,rho,load,sigma,groups,cuts = model
    e = gen.normal(size=len(base))*sd
    for ix in groups:
        e[ix] = rho*e[ix-1]+np.sqrt(1-rho*rho)*e[ix]
    x = (base+e)[:,None]*load+gen.normal(size=lay[4].shape)*sigma
    cut = [np.quantile(v,c) for v,c in zip(x.T,cuts)]
    y = np.column_stack([1+np.searchsorted(c,v) for c,v in zip(cut,x.T)]).astype(float)
    angry, anxious = (pre.center(y[:,1:3],lay[0])[0]>=1).T
    hit = anxious if arm=='ANXIETY' else (angry|anxious if arm=='EITHER' else angry)
    dose = 0. if arm=='NONE' else float(arm[5:])/100 if arm.startswith('ANGER') else .4
    y[:,0] = 1+np.searchsorted(cut[0], x[:,0]-dose*x[:,0].std()*hit)
    return [[float(pre.totals(y,lay)),1.],[direct(y,lay),1.]]

def bank(u, d, token, layout, worlds=200, replay=False):
    is_marker = u.endswith('marker')
    if is_marker:
        from . import week15_preempt as pre
        model = pre.fit(layout)
        labels = ['Cue','Direct']
        arms = MARKERS
        generate = lambda arm, gen: marker(layout,model,arm,gen)
    else:
        labels = [m+' '+t for m in ('Ratio','Fixed') for t in TRAITS]
        arms = ARMS
        generate = lambda arm, gen: arrow(layout,arm,gen)
    data = []
    for i,arm in enumerate((arms[0],)+arms):
        samples = []
        for j in range(0,worlds,10):
            def compute():
                require(not replay,'Checkpoint missing')
                return [generate(arm,rng('F22',u,'test' if i else 'reference',v))
                        for v in range(j,min(j+10,worlds))]
            samples.extend(checkpoint(d,f'cell-{i}-{j}',compute,token))
            if not replay:
                atomic(d/'PANELS.json',dict(at=now(),done=i*worlds+len(samples),total=(len(arms)+1)*worlds))
        require(len(samples)==worlds,'Simulation count')
        data.append(samples)
    return assess(np.asarray(data),labels,arms,is_marker)


def fixture(u):
    require(qualify([20,10,30,90,160]) and not qualify([21,10,30,90,160])
            and not qualify([0,0,130,130,180]) and not qualify([1,4,11,13,159]), 'Bands')
    beta = np.array([.3,-.2,.1,.2])
    main = np.tile(beta[:,None],(1,3))
    gamma = main*.25
    require(np.allclose(changes(beta,main,gamma),0.),'General change counted')
    gamma[1,1] += beta[1]*.5
    require(np.allclose(changes(beta,main,gamma)[[1,4]],.5),'Target sign')
    # Each artificial person supplies at least one start of both marker kinds.
    y = np.array([[6,1,1,1],[1,6,1,1],[6,1,1,1],[5,1,6,1],[1,1,1,1],[1,1,1,1]],float)
    toy = (np.zeros(6,int),np.array([0,2]),np.array([1,3]))
    require(direct(y,toy)>0 and direct(y[:,[0,2,1,3]],toy)<0,'Marker reversal')
    y[3,0] = y[1,0]
    require(direct(y,toy)==0.,'Marker null')
    return dict(bands=True,zero=True,sign=True,negative_control=True)


def made_layout(u):
    gen = rng('F22-invented')
    g = np.repeat(np.arange(110),28)
    a = np.flatnonzero(g[:-1]==g[1:])
    if u.endswith('marker'):
        y = gen.integers(1,7,(len(g),4)).astype(float)
        x = gen.normal(size=y.shape)
        return g,a,a+1,x[a+1]>1,y,x
    lay = (gen.normal(size=(len(a),5,4)),gen.normal(size=(4,4))*.1,
           np.ones(4),g[a],a,a+1,[np.flatnonzero(a%28==j) for j in range(27)])
    return expand(lay,2,'wide' in u)


def assemble(u,d,token,replay=False):
    is_marker = u.endswith('marker')
    if is_marker:
        from . import week15_preempt as pre
        lay = pre.layout()
        require(np.all(lay[2]==lay[1]+1), 'Nonconsecutive carry')
        question = 'Does a raised anger marker recover simulated suppression of enthusiasm better than the criticism contrast?'
        sample = 'Regenerated ratings on the 0057 layout. No observed asymmetry was computed.'
        method = ('Compare the original cue contrast with falls after high enthusiasm at anger alone versus anxiety alone. '
                  'Test no effect, anxiety alone, either negative rating, and three anger doses. Require positive values.')
        limit = 'Identical response shifts can mimic suppression. The simulated change targets the direct marker by construction.'
        support = [['Source people',int(lay[0].max()+1),'people'],['Source pairs',len(lay[1]),'pairs']]
    else:
        from . import week15_lagbank as lb
        factor = 16 if u.endswith('16') else 4 if u.endswith('4') else 1
        lay = expand(lb.build(),factor,'wide' in u)
        require(len(lay[3])==15232*factor and len(lay[-1])==815*(factor if 'wide' in u else 1),'Layout changed')
        question = 'Can the '+u.split('-')[-1]+' simulated schedule detect trait-specific changes to lagged responses?'
        sample = 'Repeated schedules from diary 0057 with newly generated ratings and traits. No new observed moderation test.'
        method = ('Compare target change minus other proportional changes using fitted ratios and fixed planted slopes. '
                  'Refit all interactions. Joint passes require the target slope to clear five person-cluster standard errors.')
        limit = ('The repeated cues are fixed. The reference uses planted slopes. These conditional scenarios cannot specify '
                 'how many days real participants need or establish a human mechanism.')
        support = [['Simulated people per panel',len(lay[-1]),'people'],['Pairs per panel',len(lay[3]),'pairs']]
    rows,intervals,ok = bank(u,d,token,lay,replay=replay)
    method += (' Set each threshold at the 95th percentile in 200 independent null panels. Test 200 per arm. '
               'Require at most 20 false calls in each rival, strictly rising recovery and at least 160 detections. '
               'Rate intervals are 95% Wilson bounds conditional on the threshold.')
    return report(question,sample,method,support+rows,limit,intervals=intervals,qualified=ok,
                  basis=('Qualified in this simulation only for '+', '.join(ok)+'.' if ok else 'No readout met all simulation requirements.'))
