"""Correlated item errors as an alternative to the simulated marker.
DESIGN CHECK (2026-12-22)
Lessons read: LESSONS sections 3 to 5 and CONTROLS section 1.
Gates, null/alternative/direction: under the null, a negative error
correlation can inflate detection. Under the alternative an anger plant
should trigger the readout. The failure direction is false specificity.
Verdict bands per arm, exhaustive: hold invalid banks or failed independent
controls, flag any rival above 20 calls, otherwise retain simulation scope.
"""
from pathlib import Path
from .week15 import REPO, rng, require, read, filehash, report, DESIGN, RAW, PUB
from . import week15_preempt as pre, week15_f22_banks as bank
from runners.stage14.common import atomic, now
import numpy as np

UNIT = 'F22-PREEMPT-noise'
PARENT = 'F22-PREEMPT-marker'
NOTE = DESIGN/'FOLLOWUP_NOISE_2026-12-22.md'
LAUNCHER = REPO/'tools/week15_f22_control.py'
ARMS = [('Independent',0.,0.), ('Plant',0.,0.), ('Anger -0.10',-.10,0.),
        ('Anger -0.25',-.25,0.), ('Anger -0.40',-.4,0.), ('Anger +0.25',.25,0.),
        ('Anxiety -0.25',0.,-.25), ('Both -0.25',-.25,-.25)]


def bind():
    d = RAW/'F22'/PARENT
    receipt = d/'COMPLETE.json'
    aggregate = PUB/(PARENT+'.json')
    t = read(receipt)
    r = read(aggregate)
    require(t['unit'] == PARENT and t['verified'] and r['terminal_sha256'] == filehash(receipt)
            and r['review_sha256'] == t['review'] and r['result_sha256'] == t['result_sha256'] == filehash(d/'RESULT.json')
            and r['aggregate'] == read(d/'RESULT.json') and
            r['operator_pins'][Path(bank.__file__).name] == filehash(bank.__file__), 'Changed parent')
    values = {k:v for k,v,_ in r['aggregate']['rows']}
    require(values['Direct qualified'] == 1, 'Marker prerequisite')
    pins = {p.name:filehash(p) for p in [Path(bank.__file__), LAUNCHER, NOTE, aggregate, receipt]}
    return np.array([values[k+' threshold'] for k in ('Cue','Direct')]), pins


def mix(z,a,b):
    require(a*a+b*b <= 1, 'Impossible noise weights')
    return np.sqrt(1-a*a-b*b)*z[:,0]+a*z[:,1]+b*z[:,2]


def panel(lay, model, gen):
    _,base,sd,rho,load,sigma,groups,cuts = model
    residual = gen.normal(size=len(base))*sd
    for ix in groups:
        residual[ix] = rho*residual[ix-1]+np.sqrt(1-rho*rho)*residual[ix]
    common = (base+residual)[:,None]*load
    z = gen.normal(size=lay[4].shape)
    x = common+z*sigma
    cut = [np.quantile(v,c) for v,c in zip(x.T,cuts)]
    y = np.column_stack([1+np.searchsorted(c,v) for c,v in zip(cut,x.T)]).astype(float)
    angry = pre.center(y[:,1:2],lay[0])[0][:,0] >= 1
    out = []
    for name,a,b in ARMS:
        value = common[:,0]+mix(z,a,b)*sigma[0]
        if name == 'Plant':
            value -= .4*x[:,0].std()*angry
        y[:,0] = 1+np.searchsorted(cut[0],value)
        out.append([float(pre.totals(y,lay)), bank.direct(y,lay)])
    return out


def disposition(counts):
    if counts[0] > 20 or counts[1] < 160:
        return 'control failure'
    if max(counts[2:]) > 20:
        return 'sensitive'
    return 'survived'


def fixture(u):
    require(u == UNIT, 'Wrong control')
    basis = np.eye(3)
    for _,a,b in ARMS:
        v = mix(basis,a,b)
        require(np.isclose(v@v,1) and v[1] == a and v[2] == b, 'Variance or sign')
    lay = bank.made_layout(PARENT)
    model = pre.fit(lay)
    trial = panel(lay,model,rng('noise-fixture'))
    for j,name in enumerate(('NONE','ANGER40')):
        old = bank.marker(lay,model,name,rng('noise-fixture'))
        require(np.array_equal(np.asarray(old)[:,0],trial[j]), 'Parent equivalence')
    require(disposition([20,160,20]) == 'survived' and disposition([20,160,21]) == 'sensitive'
            and disposition([21,160,20]) == disposition([20,159,20]) == 'control failure','Bands')
    return dict(bound_inputs=bind()[1],variance=True,direction=True,paired=True,bands=True)


def assemble(u,d,token,replay=False):
    require(u == UNIT, 'Only the registered sensitivity study')
    cutoff,_ = bind()
    require(np.isfinite(cutoff).all() and min(cutoff) >= 0, 'Original threshold')
    if not replay:
        lay = pre.layout()
        require(np.all(lay[2] == lay[1]+1), 'Chain continuity')
        model = pre.fit(lay)
    panels = []
    for j in range(0,200,10):
        def generate():
            require(not replay,'Missing control checkpoint')
            return [panel(lay,model,rng(UNIT,i)) for i in range(j,j+10)]
        panels.extend(bank.checkpoint(d,f'cell-0-{j}',generate,token))
        if not replay:
            atomic(d/'PANELS.json',dict(at=now(),done=len(panels)*len(ARMS),total=200*len(ARMS)))
    data = np.asarray(panels)
    require(data.shape == (200,8,2) and np.isfinite(data).all(), 'Panel inventory')
    counts = (data > cutoff).sum(0)
    rows, intervals, sizes = [], {}, {}
    for col,label in enumerate(('Cue','Direct')):
        rows.append([label+' frozen threshold',float(cutoff[col]),'SD'])
        for (name,_,_),count in zip(ARMS, counts[:,col]):
            k = int(count)
            key = label+' '+name
            rows.extend([[key+' calls',k,'of 200'],[key+' rate',k/200,'panels']])
            intervals[key+' rate'] = bank.wilson(k,200)
            sizes[key+' rate'] = 200
        rows.append([label+' survived',int(disposition(counts[:,col]) == 'survived'),'indicator'])
    state = disposition(counts[:,1])
    basis = {'control failure':'The independent control pair failed. Hold this transfer.',
             'sensitive':'The independent controls passed. Correlated item errors alone exceeded the false-call allowance.',
             'survived':'The direct comparison passed all the simulated error controls.'}[state]
    return report('Can correlated rating errors alone trigger the direct anger marker?',
        'New simulated reports on the same 0057 schedule. No human marker was evaluated.',
        'Keep the original detection cutoffs. Compare 200 fresh paired panels per arm. Change only enthusiasm error correlation '
        'with anger or anxiety. Both uses the stated correlation with each. Plant alone subtracts 0.4 latent SD at raised anger. '
        'Require at least 160 planted calls and at most 20 in every unplanted arm. Direct is primary. Cue is diagnostic. '
        'Rate intervals are conditional 95% Wilson bounds.',
        rows,'The correlations are imposed. These simulations do not measure reporting error in people or show a causal effect.',
        intervals=intervals,sizes=sizes,basis=basis,qualified=['Direct'] if state == 'survived' else [])
