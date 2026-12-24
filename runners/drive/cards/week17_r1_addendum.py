"""Frozen Week 17 addendum controls and paired sensitivity grid for the R1 dispatcher.
DESIGN CHECK (2026-12-23)
Lessons read: LESSONS sections 2 to 5 and CONTROLS sections 1 and 6.
Gates, null/alternative/direction: under the null a common state or exchangeable
gain does not favour either arm. Expect at most 5% false calls per world and
4.5% across the two nulls. Under the alternative a larger source-specific
plant raises recovery, targeting at least 85% at the middle dose. Require
eleven groups and comparable arms in both. Broad matches can inflate positive
calls. Sparse support can suppress recovery in the negative direction. The
earlier game cannot be caused by the current loss under either world and
should give no more than 5% calls. Reject a changed or incomplete replay
under either hypothesis because omission can bias selection in either direction.
Verdict bands per arm, exhaustive: retain unsupported and imbalanced counts,
refuse invalid execution and summarize qualified panels as descriptive only.
"""
from pathlib import Path
import time
import numpy as np
from . import week17 as main, week17_addendum as a, week17_addendum_cal as cal
from . import week17_addendum_match as m, week17_coef as c, week17_bank as bank
from .week15 import require, digest
from runners.stage14.common import read, freeze, filehash

UNIT = 'W17-' + main.RESERVE[0]
WIDTHS = (5, 10, 15, 25)
REL = {'3': (60, 65, 70, 80, 90), '4': (60, 70, 80, 90)}
SOURCES = {'3': ('0057', 'isear', 'crowd', '0073', 'couples'),
           '4': ('0075', 'neubauer', '0063', '0057')}
CHUNK = 10
COUNT = 1000


def plan():
    """Each tuple requires COUNT fresh replicates. Zeros denote an unchanged deep repeat."""
    grid = {}
    for key, worlds in cal.WORLDS.items():
        for world, dose in worlds:
            grid[f'{key}-{world}-original'] = (key, world, dose, 0, 0)
            for rel in REL.get(key, ()):
                for width in WIDTHS:
                    grid[f'{key}-{world}-r{rel}-w{width}'] = (key, world, dose, rel, width)
    require(len(grid) == 192, 'Incomplete grid')
    return grid


def inputs(unit):
    require(unit == UNIT, 'Only the R1 dispatcher can use this grid')
    paths = [Path(__file__), Path(cal.__file__), Path(a.__file__), Path(main.__file__),
             main.DESIGN/'R1_ADDENDUM.md', a.SHEET, a.PREFLIGHT, a.STATE/'AUDIT.json',
             *cal.inputs('W17-NONFUNG-2b-cal')]
    for key in a.BASE:
        terminal = a.completed(key)/'COMPLETE.json'
        stamp = a.STATE/'published'/(key+'.json')
        require(read(stamp)['terminal'] == filehash(terminal), 'Missing addendum publication')
        paths.extend([stamp, terminal])
    receipt = main.poll()
    parents = set(main.parents(main.RESERVE[0])) | set(receipt['candidates'])
    if (main.STATE/'A4-projection.json').is_file():
        parents.add('DERIVE-emogator')
    for key in sorted(parents):
        paths.append(main.completed(key)/'COMPLETE.json')
    return paths


def _narrow(i, j, x, y, width):
    """Preserve the exact-pair tie order. Never substitute another partner."""
    state = c.z(np.column_stack([x, y]))
    keep = np.abs(state[i]-state[j]).max(axis=1) <= width
    return i[keep], j[keep]


def _draw(key, world, src, idx, purpose):
    clock = 'fungible' if key == '4' and world == 'preceding' else world
    return bank.rng(UNIT+'-NONFUNG-'+key, '-'.join([clock, src, purpose]), idx)


def _measure(stream, *args):
    try:
        return m.estimate(stream, *args)
    except ValueError as exc:
        if str(exc) != 'Missing arm in bootstrap':
            raise
        return None


def _ld(r,dose,mode,source,draws,reliability,width):
    g=cal.groups(source)
    n=len(g)
    (v,s,h),(x,y,z),(x2,y2,z2)=cal.latent(r,n,reliability)
    cost=r.integers(0,2,n)
    # One synthetic episode per slot. Two partners per couple have separate strata.
    person=g
    if source=='couples':
        person=2*g+(np.arange(n)%2)
    is_call=source in ('0073','couples')
    shared=0 if mode=='circumplex' else 1
    side=(r.normal(size=n)+.15*v+.10*s+shared*.25*h>0).astype(int)
    if source=='isear':
        key=(((person*3+np.digitize(x,[-.6,.6]))*4+np.digitize(y,[-.8,0,.8]))*2+(y2>0))*2+(x2>0)
    elif source=='crowd':
        key=((person*3+np.digitize(x,[-.5,.5]))*3+np.digitize(y,[-.5,.5]))*2+cost
    else:
        key=((person*10+cal.decile(x))*10+cal.decile(y))*2+cost
    if is_call:
        key=key*2+(z>0)
    i,j=_narrow(*m.differ(key,side),x,y,width)
    if len(np.unique(g[i]))<11:
        return None,len(i),False
    smd=max(abs(q[i].mean()-q[j].mean())/max(1e-10,np.std(q[np.r_[i,j]])) for q in (x,y))
    count=1 if is_call or source=='crowd' else 2
    # The control and push channels share dominance under the 3D rival.
    # Asking versus retreat has no specific shift in either null.
    nuisance=.25*v+.20*s+.12*v*s+.12*v*v+.08*cost+.17*r.normal(size=int(g.max()+1))[g]
    base=nuisance+shared*(.1 if is_call else .52)*h
    raw=base[:,None]+dose*side[:,None]+r.normal(size=(n,count))
    censored=c.z(np.maximum(raw-np.quantile(raw,.78,axis=0),0))
    def basis(vv,ss,hh):
        return np.column_stack([m.basis(vv),m.basis(ss),vv*ss,hh] if is_call else
                               [m.basis(vv),m.basis(ss),vv*ss])
    return _measure(draws,censored,g,i,j,basis(x,y,z),basis(x2,y2,z2)),len(i),smd<.05


def _le(r,dose,source,placebo,draws,reliability,width):
    g=cal.groups(source)
    n=len(g)
    (v,s,h),(x,y,z),(x2,y2,z2)=cal.latent(r,n,reliability)
    cost=r.integers(0,2,n)
    # Two longitudinal need ratings, measured independently of residual frustration.
    person=r.normal(size=g.max()+1)[g]
    sat=c.z(r.normal(size=(n,2))+.20*person[:,None]+.25*v[:,None])
    deficit=-sat+.3*r.normal(size=(n,2))
    miss=r.random(n)<.08
    t=np.flatnonzero((g[:-2]==g[2:])&~(miss[:-2]|miss[1:-1]|miss[2:]))+1
    # Each origin enters once, for its larger deficit.
    role=deficit[t].argmax(axis=1)
    active=deficit[t,role]>=np.quantile(deficit,.75,axis=0)[role]
    da,db=(sat[t+1]-sat[t])[np.arange(len(t))[:,None],np.c_[role,1-role]].T
    arm=m.arms(da,db)
    gain=np.hypot(da,db)
    # Baseline proxies are ordinal in the constructed diaries. Calipers apply jointly.
    ordinal=lambda a: c.z(np.digitize(a[t],[-.55,.55]))
    X=np.column_stack([role,cost[t],gain,ordinal(x),ordinal(y),ordinal(z)])
    i,j=m.caliper(active,g[t],X,arm,width)
    if min(len(np.unique(g[t[q]])) for q in [i,j,np.flatnonzero(active&(arm==3))])<11:
        return None,len(i),False
    balanced=abs(gain[i].mean()-gain[j].mean())<.05
    direction=np.where(arm==2,1.,0.)
    time=t-1 if placebo else t+1
    inc=np.zeros(n)
    inc[t+1]=gain
    mood=.3*v+.22*s+.18*h+.25*person+r.normal(size=n)+.35*inc
    response=-.37*mood+.24*person+.08*v**2+.12*h+r.normal(size=n)
    response[t+1]+=dose*direction
    # Two noisy readings, including the actual preceding occasion on the same history.
    first=(mood+np.sqrt((1-reliability)/reliability)*r.normal(size=n))[time]
    second=(mood+np.sqrt((1-reliability)/reliability)*r.normal(size=n))[time]
    cov=np.c_[first,x[t],y[t],z[t]]
    iv=np.c_[second,x2[t],y2[t],z2[t]]
    return _measure(draws,c.z(response)[time,None],g[time],i,j,cov,iv),len(i),balanced


def _simulate(case, i):
    key, mode, dose, rel, width = case
    require(0<=i<COUNT, 'Replicate out of range')
    if not width:
        # Original 2b and the paired LE nulls derive their own seeds from i.
        # The offset also separates those seeds from the first 200 histories.
        index = i+1000000
        fn = {'3': cal.lead3, '4': cal.lead4, '2b': cal.prior}[key]
        return fn(mode, dose, index, bank.rng('W17-NONFUNG-'+key+'-cal', mode, index))
    parts = [[], [], []] if key == '3' else [[]]
    missing = failures = matched = 0
    for src in SOURCES[key]:
        data = _draw(key, mode, src, i, 'data')
        draws = _draw(key, mode, src, i, 'draws')
        if key == '3':
            est, n, good = _ld(data, dose, mode, src, draws, rel/100, width/100)
        else:
            est, n, good = _le(data, dose, src, mode=='preceding', draws, rel/100, width/100)
        matched += n
        if est is None:
            missing += 1
            continue
        failures += int(not good)
        point, boot = est
        require(boot.shape==(2000, len(point)) and np.isfinite(boot).all(), 'Invalid interval')
        for j in range(len(point)):
            where = 2 if src in ('0073', 'couples') else j
            parts[where].append((point[j:j+1], boot[:,j:j+1]))
    estimable = not failures and not missing and all(parts)
    call = False
    if estimable:
        values = [m.combine(p) for p in parts]
        if key == '3':
            call = all(np.quantile(v, .025) > 0 for _, v in values+[m.combine(values)])
        else:
            lo, hi = np.quantile(values[0][1], [.025, .975])
            call = lo > 0 or (mode=='preceding' and hi < 0)
    return dict(call=bool(call), supported=int(not missing), pairs=matched,
                imbalance=failures, estimable=int(estimable))


def _check(row, label, token, start):
    trials = row['trials']
    require(row['token']==token and row['label']==label and row['start']==start and
            len(trials)==CHUNK and digest(trials)==row['checksum'] and
            all(type(t['call']) is bool and np.isfinite(list(t.values())).all() for t in trials),
            'Changed R1 addendum chunk')
    return trials


def run_row(unit, d, token, label, replay=False):
    """Run only inside an admitted worker. Supply the parent's attempt path and review digest."""
    grid = plan()
    require(unit==UNIT and label in grid and d.parent==main.RAW and
            (d.name==UNIT or (d.name.startswith(UNIT+'-repair') and
             d.name.removeprefix(UNIT+'-repair').isdigit())), 'Wrong worker')
    review = read(d/'RESERVATION.json')['review']
    start_record = read(d/'START.json')
    require(start_record['review']==review and review['unit']==unit and review['hash']==token and
            review['attempt']==d.name and start_record['reservation_sha256']==filehash(d/'RESERVATION.json') and
            start_record['threads']==1 and start_record['gear']==2, 'R1 admission')
    files = inputs(unit)
    manifest = main.STATE/'reviews'/review['review']
    require(manifest.parent==main.STATE/'reviews' and filehash(manifest)==token, 'Missing R1 review')
    pins = read(manifest)['pins']
    require(all(pins.get(str(p.resolve()))==filehash(p) for p in files), 'R1 sources changed')
    data = []
    for start in range(0, COUNT, CHUNK):
        p = d/f'cell-ldle-{label}-{start:04d}.json'
        if not replay and not p.exists():
            stamp = time.process_time()
            trials = [_simulate(grid[label], j) for j in range(start, start+CHUNK)]
            freeze(p, dict(label=label, start=start, token=token, trials=trials,
                           checksum=digest(trials), cpu=time.process_time()-stamp))
        saved = _check(read(p), label, token, start)
        if replay:
            require(digest(_simulate(grid[label], start))==digest(saved[0]), 'R1 replay mismatch')
        data.extend(saved)
    require(len(data)==COUNT and all(v.keys()==data[0].keys() for v in data), 'Missing trials')
    return dict(label=label, panels=len(data), calls=sum(t['call'] for t in data),
                supported=sum(t['supported'] for t in data),
                estimable=sum(t.get('estimable',t['supported']) for t in data),
                diagnostics={k: bank.stats([t[k] for t in data]) for k in sorted(data[0]) if k!='call'})


def addendum_rows(unit, d, token, replay=False):
    """R1 calls this after the base bank rows and before its single terminal."""
    rows = [run_row(unit, d, token, label, replay) for label in plan()]
    require([r['label'] for r in rows]==list(plan()) and
            all(0 <= r['calls'] <= r['estimable'] <= r['supported'] <= r['panels']==COUNT
                for r in rows), 'Incomplete addendum coverage')
    earlier = [r for r in rows if r['label'].startswith('2b-')]
    require(len(earlier)==2 and earlier[0]['calls']==earlier[1]['calls'] and
            all(r['diagnostics']['full']['min']==r['diagnostics']['full']['max']==9600 and
                r['diagnostics']['prior']['min']==r['diagnostics']['prior']['max']==8800
                for r in earlier), 'Common histories or stopping denominator lost')
    return rows


def fixture():
    grid = plan()
    require(len([k for k in grid if k.endswith('-original')])==12, 'Missing direct repeat')
    x = np.array([0, .01, -1, 1, .14, 0])
    i, j = np.array([0,4]), np.array([1,5])
    require(.15 < .14/x.std() < .25 and .01/x.std() < .05, 'Constructed SD distances')
    counts = [len(_narrow(i,j,x,x,w/100)[0]) for w in WIDTHS]
    require(counts==[1,1,1,2], 'LD caliper boundary')
    a1 = np.array([1,2,2])
    feat = np.array([[0.0],[.04],[.09]])
    p, q = m.caliper(np.ones(3, bool),np.array([1,1,2]),feat,a1,.10)
    require(list(p)==[2] and list(q)==[0], 'LE cannot match an origin to itself')
    require(np.array_equal(*[_draw('4', mode, '0075', 1, 'data').normal(size=20)
                             for mode in ('fungible','preceding')]), 'Different prior histories')
    t = [dict(call=False, supported=1)]*CHUNK
    row = dict(trials=t, token='x', label='demo', start=0, checksum=digest(t))
    _check(row, 'demo','x',0)
    try:
        _check(dict(row, checksum='bad'), 'demo','x',0)
    except ValueError:
        pass
    else:
        raise ValueError('Corrupt replay accepted')
    return dict(scenarios=len(grid), panels=COUNT, chunks=COUNT//CHUNK, widths=WIDTHS, support_only=False)
