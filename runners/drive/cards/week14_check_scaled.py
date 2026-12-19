"""Independent scaled and sham timing checks. DESIGN CHECK in CHECK_SCALED.md."""
from pathlib import Path
import numpy as np
from runners.stage14.common import atomic
from .week14 import STATE, RAW, DESIGN, REPO, read, freeze, digest, report, require, rng, result
from . import week14_rebuild as ref


def inputs(u):
    return {**ref.inputs(u), Path(ref.__file__): None, DESIGN/'SCALED_CLOCKS.md': None,
            DESIGN/'CHECK_SCALED.md': None, REPO/'tools/week14_checks.py': None,
            REPO/'tools/week14_verification.py': None, REPO/'tools/week14_transport.py': None,
            REPO/'tools/week14_scaled.py': None}


def feedback(a, clock, sham):
    high, low = a[:, :, 3], a[:, :, 4]
    paid, bet = a[:, :, 7], a[:, :, 6] == 1
    require(np.isfinite(high).all() and np.isfinite(low).all() and (high >= low).all(), 'Bad offer')
    require((np.minimum(abs(paid-low), abs(paid-high))[bet] <= 1e-6).all(), 'Payment support')
    if sham:
        values = 2 * rng('w14-sham-v1').integers(2, size=bet.shape) - 1
    else:
        values = np.sign((high - paid) - (paid - low))
    values = np.where(bet & (low < high), values, 0.)
    shifts = ref.CLOCKS[clock]
    def average(x):
        return np.mean([x[:, 12-s:29-s] for s in shifts], axis=0).ravel()
    return average(values), average(bet)


def rebuild(a, n, clock, sham):
    b, y, person, fold, _, _, exposures = ref.design(a, n, clock)
    later = a[np.concatenate([np.arange(count) >= 3 for count in n])]
    signal, active = feedback(later, clock, sham)
    require(b.shape == (len(y), 34) and np.array_equal(b[:, 28], active), 'Timing support')
    recent, own, donor, last = b[:, 18:22].T
    b[:, 26:32] = np.column_stack((signal, abs(signal), active, signal*recent, signal*last, signal*b[:, 0]))
    return b, y, person, fold, own*signal, donor*signal, exposures


def fixture(u):
    a = np.zeros((4, 30, 10))
    a[:, :, 3] = 8
    a[:3, 11, 6] = 1
    a[1, 11, 7] = 8
    a[2, 11, 3] = 0
    a[3, 11, 7] = 4
    real, active = feedback(a, 'immediate', False)
    require(real[::17].tolist() == [1, -1, 0, 0] and active[::17].tolist() == [1, 1, 1, 0], 'Mask')
    fake, _ = feedback(a, 'immediate', True)
    draw = rng('w14-sham-v1').choice([-1., 1.], size=(4, 30))
    require(np.array_equal(fake[::17], [draw[0,11], draw[1,11], 0, 0]), 'Seed stream')
    a[:2, 11, 7] = [8, 0]
    require(np.array_equal(fake, feedback(a, 'immediate', True)[0]), 'Sham leakage')
    a[0, 29, 6] = a[0, 0, 6] = 1
    require(feedback(a, 'lead', False)[0][16] == 1 and
            feedback(a, 'recovery', False)[0][0] == .25 and
            feedback(a, 'short', False)[0][0] == 0, 'Clock endpoints')
    a[0, 0, 7] = 4
    try:
        feedback(a, 'lead', True)
    except ValueError as e:
        require(str(e) == 'Payment support', 'Unexpected rejection')
    else:
        raise ValueError('Unsupported payoff accepted')
    gen = rng('check-scaled')
    x = gen.normal(size=(120, 30, 10))
    x[:, :, 0] = np.arange(1, 31)
    x[:, :, 3:5] = [2, -1]
    x[:, :, 6] = gen.integers(2, size=(120, 30))
    x[:, :, 7] = gen.choice([2, -1], size=(120, 30))
    _, kind, clock = u.split('-')
    b, y, key, folds, own, donor, _ = rebuild(x, np.full(30, 4), clock, kind == 'sham')
    require(np.allclose(b[:, 19]*b[:, 26], own) and np.allclose(b[:, 20]*b[:, 26], donor), 'Interaction')
    loss = ref.fit_one(np.column_stack((b, own)), y, key, folds, 0)
    require(len(loss) == 6 and np.isfinite(loss).all(), 'Held loss')
    return dict(people=30, held=6, support=True, endpoints=True, stream=True, kind=kind, clock=clock)


def run(u,d):
    from . import week11_ih_7 as aq
    _,kind,clock=u.split('-')
    with np.load(aq.game.SRC/'task.npz',allow_pickle=False) as raw:
        a,n=ref.roster(raw)
    b,y,person,f,own,donor,exposures=rebuild(a,n,clock,kind=='sham')
    del a
    pins=digest(read(STATE/'reviews'/read(d/'RESERVATION.json')['review']['review'])['pins'])
    losses=np.full((3,len(n)),np.nan)
    for i,extra in enumerate([None,own,donor]):
        A=b if extra is None else np.column_stack((b,extra))
        for k in range(5):
            name=f'check-{i}-{k}.json'
            old=RAW/u/name
            if old.exists():
                rec=read(old)
                require(rec['pin']==pins and rec['id']==name and digest(rec['v'])==rec['hash'],'Changed checkpoint')
            else:
                v=ref.fit_one(A,y,person,f,k).tolist()
                rec=dict(pin=pins,id=name,v=v,hash=digest(v))
            freeze(d/name,rec)
            losses[i,f==k]=rec['v']
            atomic(d/'progress-checks.json',dict(finished=i*5+k+1,total=15))
    require(np.isfinite(losses).all(),'Incomplete panel')
    summary={'Players':len(n),'Decisions':len(y),'With observed gamble':exposures,
             'Direct loss':float(losses[0].mean()),'Own gain':float((losses[0]-losses[1]).mean()),
             'Own advantage over donor':float((losses[2]-losses[1]).mean())}
    freeze(d/'REBUILT.json',summary)
    prior={k:v for k,v,_ in result('OVERLAY-'+kind+'-'+clock)['rows']}
    counts=all(summary[k]==prior[k] for k in list(summary)[:3])
    numerics=all(round(summary[k],3)==round(prior[k],3) and np.sign(summary[k])==np.sign(prior[k]) for k in list(summary)[3:])
    rows=[['Exact support agreement',int(counts),'indicator'],['Rounded losses and signs agree',int(numerics),'indicator'],
          ['Players',len(n),'players'],['Decisions',len(y),'choices'],['Decisions with gamble',exposures,'choices']]
    for k in list(summary)[3:]:
        rows.extend([['Rebuilt '+k,summary[k],'nats per decision'],['Difference in '+k,summary[k]-prior[k],'nats per decision']])
    return report('Does the independent '+kind+' '+clock+' clock refit agree?',
        'Rutledge repeat players with four or more plays. Common trials 13 to 29 after play three.',
        'Rebuild from counters and raw fields, enumerate donor distances and fit penalized logistic models by IRLS. Compare the full panel only after saving the reconstruction.',
        rows,('Technical agreement only. The same people contribute to both fits.' if counts and numerics else 'Quarantine this clock. Check membership, donor assignment and numerical tolerances before interpretation.'))
