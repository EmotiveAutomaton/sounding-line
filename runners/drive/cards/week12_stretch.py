"""Re-use the U12 generator and all three detectors. No empirical outcome.

DESIGN CHECK. LESSONS sections 2 to 5 and CONTROLS section 1.
Null: a fixed, trait, jump or patch world must not be called learning.
Alternative: learn faster, find more. First reproduce all 21 counts exactly.
A donor resample moving any count by over six blocks the grid for review.
Timing only selects size. Neither branch licenses a human conclusion.
"""
from pathlib import Path
from time import process_time
import numpy as np
import pandas as pd
from . import week12 as w, week11_r44_u12 as old
from .week11_r44_common import check, summary, result, op

LENGTHS = (14,30,56,120,365)
FORMS = ('exposure','rise','repair')


def design(u):
    req = ['U12-cal']
    if w.name(u) == 'X23-anchor':
        req.append(w.PREFIX+'X23-time')
    return w.plan('OpenESM 0057 layout and the December 15 made diaries',
                  old.design('U12-cal')['expected'], req, 40000, 6, [Path(old.__file__)])


def prepare(f):
    a = old.layout(f)
    a['role'] = f.kind.to_numpy()
    a['at'], a['size'] = np.unique(a['p']*(a['duration'].max()+1)+a['days'],
                                    return_index=True, return_counts=True)[1:]
    a['offset'] = np.cumsum(a['duration'])-a['duration']
    assert len(a['at']) == sum(a['duration'])
    return a


def within(count):
    return np.arange(count.sum()) - np.repeat(np.cumsum(count)-count,count)


def stretch(layout, days, people, rate, rng):
    """Sample distinct recorded days as blocks. A thinned empty day still elapses."""
    donor = rng.integers(layout['n'],size=people)
    available = layout['duration'][donor]
    duration = available if days is None else np.full(people,days,dtype=int)
    who = np.repeat(np.arange(people),duration)
    sampled = layout['offset'][donor[who]] + rng.integers(available[who])
    size = layout['size'][sampled]
    ix = np.repeat(layout['at'][sampled],size)+within(size)
    day = np.repeat(within(duration),size)
    p = np.repeat(who,size)
    if rate != 1:
        mask = rng.random(len(ix)) < rate
        p, day, ix = p[mask], day[mask], ix[mask]
    role = layout['role'][ix]
    # Dense rank on observed days, median gaps on elapsed days.
    first = np.r_[True,(p[1:]!=p[:-1]) | (day[1:]!=day[:-1])]
    observed = np.bincount(p[first],minlength=people)
    rank = within(observed)
    h = rank >= (observed[p[first]]+1)//2
    half = h[np.cumsum(first)-1].astype(int)
    med = pd.Series(day[first]).groupby(2*p[first]+h).median().reindex(np.arange(2*people)).to_numpy()
    gap = med[1::2]-med[::2]
    nxt = pd.Series(np.arange(len(p))).groupby([p,role],sort=False).shift(-1)
    ordinal = within(np.bincount(p,minlength=people))
    order = np.split(ordinal.argsort(kind='stable'),np.cumsum(np.bincount(ordinal))[:-1])
    return dict(n=people,p=p,days=day,duration=duration,valid=nxt.notna().to_numpy(),
                same=nxt.fillna(-1).to_numpy(int),half=half,gap=gap,freq=layout['freq'],order=order)


def one(a,cell,rng,operator):
    fit = old.fits(a,*old.generate(a,cell,rng),rng,operator,200)
    return np.array([int(fit[k]['hi']<0 if k=='repair' else fit[k]['lo']>0) for k in FORMS])


def fixture():
    a = dict(n=1,role=np.array([5.,6.,5.]),duration=np.array([1]),offset=np.array([0]),
             size=np.array([3]),at=np.array([0]),freq=None)
    z = stretch(a,3,2,1,np.random.default_rng(1))
    assert z['same'][:3].tolist()==[2,4,3] and not z['valid'][8]
    assert z['half'].sum()==6 and np.allclose(z['gap'],1.5)
    assert [v.tolist() for v in z['order']]==[[i,i+9] for i in range(9)]
    y = stretch(a,None,250,.5,np.random.default_rng(2))
    assert 300<len(y['p'])<450 and np.all(y['p'][y['valid']]==y['p'][y['same'][y['valid']]])
    return dict(day_blocks=True,odd_halves=True,thinning=True,next_role=True,original=old.fixture())


def run(u,d,mode):
    operator = op('weights')
    a = prepare(old.frame())
    n = a['n']
    if w.name(u)=='X23-time':
        times = {}
        for length in LENGTHS:
            rng = np.random.default_rng([45,length])
            t = process_time()
            one(stretch(a,length,n,1,rng),.05,rng,operator)
            times[str(length)] = process_time()-t
        hours = sum(times.values())*7*200*1.5*(1450+n)/n/3600
        draws = 200 if hours<=24 else 100 if hours<=48 else 50
        summary(d,u,people=n,seconds=times,projected_hours_200=hours,draws=draws,
                projected_seconds={k:v*7*draws*1.5*(1450+n)/n for k,v in times.items()},
                decision='timed',limit='One learning diary per length. The linear forecast assumes proportional cost per report.')
        return
    rng = np.random.default_rng(0)
    old_counts = result('U12-cal')['cells']
    expected = np.array([[old_counts[str(cell)][k]['passes'] for k in FORMS] for cell in old.CELLS])
    exact = np.array([sum(one(a,cell,rng,operator) for _ in range(20)) for cell in old.CELLS])
    same = np.array_equal(exact,expected)
    rows = {}
    faults = []
    rng = np.random.default_rng(4518)
    for i,cell in enumerate(old.CELLS):
        counts = sum(one(stretch(a,None,n,1,rng),cell,rng,operator) for _ in range(20)) if same else None
        for j,form in enumerate(FORMS):
            key = str(cell)+'/'+form
            rows[key] = dict(filed=expected[i,j],exact=exact[i,j],stretched=counts[j] if same else None)
            if same and abs(counts[j]-expected[i,j])>6:
                faults.append(key)
    summary(d,u,people=n,days={str(v):int((a['duration']==v).sum()) for v in np.unique(a['duration'])},
            comparisons=rows,worlds_per_cell=20,faults=faults,
            decision='stop' if not same else 'inspect' if faults else 'matched',
            limit='The unchanged layout tests replay. Resampled days need not reproduce seasons or drift.')
