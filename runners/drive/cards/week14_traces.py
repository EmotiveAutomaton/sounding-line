"""Timing of repeated criticism and disregard on the original answer clocks.

DESIGN CHECK (2026-12-19)
Lessons read: LESSONS sections 2–5 and CONTROLS section 1.
Gates, null/alternative/direction: under the null earlier trace terms have
no conditional gain over exposure and prior response. Under the alternative
they improve average held log probability by more than .005 nats.
Failure direction: stable scale use can inflate apparent predictive gain.
Attenuated clocks and missing repeats can mask a useful association.
Verdict bands per arm, exhaustive: invalid clocks or leaked prefixes void a
fit. Under 20 contributors report support only. A positive lower bound and
gain above .005 is exploratory. Everything else is descriptive.
"""
from pathlib import Path
import numpy as np
from . import week14 as w, week14_transport as t, week14_geometry as g
from .week14_common import means, interval
from .week11_ih_diary import sequence, KINDS, clock, pins

CUES = ('status_criticised', 'status_ignored')
TARGETS = ('int_angry','int_sad')
RATES = (30,90,240,720)
PENALTIES = np.logspace(-4,3,8)
BANDS = ('0 to under 90','90 to under 240','240 to under 720','720 to 1440')


def inputs(u):
    return {**g.inputs(u), **pins(True), Path(g.__file__): None, w.DESIGN/'TRACES.md': None}


def band(elapsed):
    return np.searchsorted([90,240,720], elapsed, side='right')


def design(history, current, elapsed, roles, cue, outcome, reverse=False):
    # Nothing from the current outcomes enters this function.
    hist = history[::-1] if reverse else history
    values = hist[:,cue]
    other = hist[:,1-cue]
    prior = hist[-1,2+outcome]
    x = current[cue]
    lag = elapsed[-1]
    same, missing = roles
    base = [*current, prior, prior*prior, x*x, x**3, x*prior, np.log1p(lag), same,
            missing, x*same, len(hist), values.mean(), other.mean(), values[-1],
            values[-1]-values[0], x*values.mean(), hist[:,2+outcome].mean(),
            float((values>2.5).sum()), float(values[-1]>2.5)]
    precision = 1/np.sqrt((np.square(values-values.mean()).sum()+3)/(len(hist)+2))
    surprise = x-values.mean()
    trace = []
    control = []
    for tau in RATES:
        decay = np.exp(-elapsed/tau)
        trace.append(float(decay@values/decay.sum()))
        control.append(float(decay@other/decay.sum()))
    return np.array(base+[precision, surprise*surprise, *trace, *control],float)


def population(k):
    roles = KINDS if k=='0057' else []
    f = sequence(k, [*CUES,*TARGETS,*roles])
    f = f.loc[f.interaction.eq(1)].copy()
    f['made'] = f.created_esm.map(clock.clock.seconds)
    f['role'] = f[roles].bfill(axis=1).iloc[:,0].fillna(-1) if roles else -1
    output = []
    for person, (_, user) in enumerate(f.groupby('id', sort=False)):
        for _, day in user.groupby('day', sort=False):
            if len(day)<4:
                continue
            a = day[[*CUES,*TARGETS,'made','answered','role']].to_numpy(float)
            for j in range(3,len(day)):
                prefix = a[:j+1]
                if not np.isfinite(prefix).all() or (prefix[:,5]<prefix[:,4]).any():
                    continue
                if (prefix[1:,4]<=prefix[:-1,5]).any():
                    continue
                elapsed = (a[j,4]-a[:j,5])/60
                if elapsed[0]>1440:
                    continue
                w.require(np.isin(prefix[:,:4],np.arange(1,7)).all(), 'Unexpected scale')
                missing = bool(min(a[j-1,6],a[j,6])<0)
                same = not missing and a[j-1,6]==a[j,6]
                output.append((person,prefix[:,:4]-1,elapsed,(int(same),int(missing))))
    return output,len(f)


def ridge_grid(a, y, p, train, test):
    center = a[train].mean(0)
    sd = a[train].std(0)
    x = np.column_stack([np.ones(len(a)),(a-center)/np.where(sd>1e-7,sd,1.)])
    z = (y[:,None]<=np.arange(5)).astype(float)
    idx, count = np.unique(p[train], return_inverse=True,return_counts=True)[1:]
    weighted = x[train].T/count[idx]
    xx = weighted@x[train]
    xy = weighted@z[train]
    pen = np.eye(xx.shape[0])
    pen[0,0] = 0
    for lam in PENALTIES:
        pred = x[test]@np.linalg.solve(xx+lam*pen,xy)
        yield t.loss(g.cdf_to_mass(pred),y[test,None])


def features(x, kind):
    base = x[:,:-10]
    if kind=='base':
        yield base
    elif kind in ('precision','surprise'):
        val = x[:,-10]
        surpr = x[:,-9]
        add = [surpr] if kind=='surprise' else [surpr,val,val*(x[:,0]-x[:,12])]
        yield np.column_stack([base,*add])
    else:
        for j in range(4):
            value = x[:,(-4 if kind=='unrelated' else -8)+j]
            add = [value] if kind=='shift' else [value,value*x[:,0]]
            yield np.column_stack([base,*add])


def evaluation(x, y, p, kind, folds):
    losses = np.full(len(y),np.nan)
    chosen = []
    for j in range(5):
        train, test = folds!=j,folds==j
        development = folds==((j+1)%5)
        fit = train & ~development
        scores = []
        for a in features(x,kind):
            scores.append([means(v,p[development]).mean() for v in
                           ridge_grid(a,y,p,fit,development)])
        rate,lam = np.unravel_index(np.argmin(scores),np.shape(scores))
        a = list(features(x,kind))[rate]
        losses[test] = list(ridge_grid(a,y,p,train,test))[lam]
        chosen.append([int(rate),int(lam)])
    w.require(np.isfinite(losses).all(),'Bad held predictions')
    return losses,chosen


def fixture(u):
    clock.fixture()
    h = np.array([[0,1,2,3],[1,1,2,2],[5,1,0,0]],float)
    f = design(h,[5,1],np.array([150.,90.,10.]),(1,0),0,0)
    w.require(f[-8]>f[-5] and np.allclose(f[-4:],1), 'Trace direction')
    w.require(np.array_equal(band(np.array([0,90,240,720,1440])),[0,1,2,3,3]),'Lag edge')
    p = np.repeat(np.arange(25),4)
    y = np.tile([0,5,5,0],25)
    x = np.tile(f,(len(y),1))
    x[:,0] = y
    losses,_ = evaluation(x,y,p,'base',p%5)
    w.require(losses.mean()<.01, 'Known ordinal separation')
    return dict(edges='later',order='past only',prediction='separated')


def run(u,d):
    _, family, k = u.split('-')
    records,total = population(k)
    ids = np.array([r[0] for r in records])
    p = np.unique(ids,return_inverse=True)[1]
    n = int(len(np.unique(p)))
    rows = [['Interaction reports',int(total),'reports'],['Eligible histories',len(records),'reports'],
            ['Distinct contributors',n,'people']]
    sizes, intervals = {}, {}
    lag = band(np.array([v[2][-1] for v in records]))
    for j,label in enumerate(BANDS):
        rows.extend([[label+' minutes',int((lag==j).sum()),'reports'],
                     [label+' contributors',int(len(np.unique(p[lag==j]))),'people']])
    if n>=20:
        folds = w.rng('history',k).permutation(n)[p]%5
        for cue in (0,1):
            outcome = cue if family=='reactivation' else 1
            y = np.array([int(r[1][-1,2+outcome]) for r in records])
            label = ('Criticism','Disregard')[cue]
            def matrix(rev):
                x = np.vstack([design(a[:-1],a[-1,:2],e,role,cue,outcome,rev)
                               for _,a,e,role in records])
                if cue==1:
                    x[:,[0,1]] = x[:,[1,0]]
                return x
            x = matrix(False)
            rev = matrix(True)
            kinds = ('shift','gain','unrelated') if family=='reactivation' else ('surprise','precision')
            loss = {name:evaluation(x,y,p,name,folds)[0] for name in ('base',*kinds)}
            final = kinds[1]
            loss['reverse base'] = evaluation(rev,y,p,'base',folds)[0]
            loss['reverse'] = evaluation(rev,y,p,final,folds)[0]
            contrasts = [('base',v) for v in kinds] + [(kinds[0],final),('reverse base','reverse')]
            for base,method in contrasts:
                diff = loss[base]-loss[method]
                v = means(diff,p)
                tag = f'{label} {method} over {base}'
                rows.append([tag,float(v.mean()),'nats per report'])
                intervals[tag] = interval(v,(u,tag))
                sizes[tag] = len(v)
                if method==final and base=='base':
                    for j,band_name in enumerate(BANDS):
                        mask = lag==j
                        if len(np.unique(p[mask]))<20:
                            continue
                        b = means(diff[mask],p[mask])
                        desc = tag+' '+band_name
                        rows.append([desc,float(b.mean()),'nats per report'])
                        intervals[desc] = interval(b,(u,desc))
                        sizes[desc] = len(b)
    return w.report(f'Does earlier cue history improve the {family} comparison in {k}?',
        t.di.SOURCE+f'. Diary {k}, complete nonoverlapping same-day interactions with at least three earlier reports.',
        'Predict a current six-level rating conditional on the current cue. Separate five person folds and tune penalties inside training. Compare equal-person held log loss with 2,000 fitted-person resamples. Reverse only earlier reports for a diagnostic. Use graded criticism and disregard separately.',
        rows,'The prompt gap measures observation time. No independent onset or resolved goal is known. Roles are categories in 0057 and unavailable in this comparison in 0056. Sparse bands retain counts only. The analysis cannot identify a mechanism.',
        sizes=sizes,intervals=intervals)
