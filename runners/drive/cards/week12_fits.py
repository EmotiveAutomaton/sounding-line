"""Week 12 preregistered exposure comparisons and descriptive role contrasts.

DESIGN CHECK. LESSONS sections 2 to 5 and CONTROLS section 1. Under the null,
an absolute slope rarely clears its 95% shuffle band. Under the alternative
positive recovery must rise and reach 16/20. Overlap with the detectable
effect stays undecided. A directional miss requires zero in the interval.
Joint nulls move all five traits together. A small role panel never supplies
a partner contrast. Reverse time is descriptive, never treated as a new test.
"""
from pathlib import Path
import numpy as np
from . import week12 as w, week12_diary as di
from .week11_r44_common import check,summary,result

TRAITS = ('Extraversion','Neuroticism','Conscientiousness','Agreeableness','Openness')
MEASURES = ('e1','e2','e3','e5','e1all','e4','e6')
SEED = 451218


def design(u):
    key = w.name(u)
    family = key.split('-')[0]
    base = w.PREFIX+family+'-bind'
    pins = di.design(base)['expected']
    deps = [base]
    if key in ('EXPO-one','EXPO-any'):
        deps.append(w.PREFIX+'EXPO-cal')
    return w.plan('OpenESM interaction reports. Wave 1. First partner slot and answered clock.',
                  pins,deps,3600,3,[Path(di.__file__)])


def z(x):
    return (x-x.mean(axis=-1,keepdims=True))/x.std(axis=-1,keepdims=True)


def slopes(x,y,C):
    # x may be a batch. Partial both variables after standardizing within fit.
    q = np.linalg.qr(C,mode='reduced')[0]
    f = z(x)
    xr = f-(f@q)@q.T
    return ((xr*z(y)).sum(axis=-1)/(xr*xr).sum(axis=-1))


def layout(f,m):
    col = m[:2]
    good = f[col].notna()
    if m=='e1':
        good &= f.e1.lt(1)
    g = f.loc[good]
    controls = [np.ones(len(g)),np.log(g.answered)]
    if m=='e3':
        controls.append(np.log(g.contacts))
    return good.to_numpy(),g[col].to_numpy(float),np.column_stack(controls)


def boot(x,y,c,rng):
    values = []
    for _ in range(40):
        ix = rng.integers(len(x),size=(50,len(x)))
        X = np.concatenate([z(x[ix])[:,:,None],c[ix]],axis=2)
        cross = X.transpose(0,2,1)
        b = np.linalg.pinv(cross@X)@(cross@z(y[ix])[:,:,None])
        values.extend(b[:,0,0])
    if not np.isfinite(values).all():
        raise ValueError('Degenerate person bootstrap')
    return np.quantile(values,[.025,.975]).tolist()


def calibrate(f):
    # All three doses use the same 20 underlying noise draws for each shape.
    sizes = [.05,.10,.15]
    cells = {}
    for m in MEASURES:
        mask,y,C = layout(f,m)
        rng = np.random.default_rng([SEED,MEASURES.index(m)])
        x = f.Extraversion.to_numpy()[mask]
        counts = np.zeros(3,int)
        for _ in range(20):
            noise = z(y)
            artificial = z(rng.permutation(x))
            bank = np.stack([rng.permutation(artificial) for i in range(200)])
            for j,size in enumerate(sizes):
                planted = noise+size*artificial
                beta = slopes(artificial,planted,C)
                band = np.quantile(np.abs(slopes(bank,planted,C)),.95)
                counts[j] += int(beta>band)
        rising = bool(np.all(np.diff(counts)>=0) and counts[-1]>counts[0])
        cells[m] = dict(people=len(y),passes=counts.tolist(),rising=rising,
                        detectable=next((s for s,n in zip(sizes,counts) if n>=16),None) if rising else None)
    return cells


def verdict(beta,limits,band,size):
    if size is None:
        return 'description'
    lo,hi = limits
    if beta>band and lo>0:
        return 'met'
    if beta < -band:
        return 'against'
    if lo<=0<=hi and hi<size:
        return 'missed'
    return 'could not say'


def exposure(u,tag):
    k = '0056' if tag=='EXPO-0056' else '0057'
    f = di.expo(k)
    names = TRAITS if k=='0057' else ('Neuroticism',)
    f = f.dropna(subset=list(names))
    if tag=='EXPO-cal':
        return dict(calibrations=calibrate(f),sizes=[.05,.1,.15],copies=20,decision='calibration')
    cal = result(w.PREFIX+'EXPO-cal')['calibrations'] if tag in ('EXPO-any','EXPO-one') else {}
    rng = np.random.default_rng(SEED)
    joint = np.stack([rng.permutation(len(f)) for _ in range(200)])
    rows = []
    reference = np.zeros((2,200),int)
    for t in names:
        if tag=='EXPO-one' and t!='Extraversion':
            continue
        x = f[t].to_numpy(float)
        for m in MEASURES:
            if (tag=='EXPO-any' and m in ('e4','e6')) or m[:2] not in f or (tag=='EXPO-one' and m[:2]!='e1'):
                continue
            mask,y,C = layout(f,m)
            observed = slopes(x[mask],y,C)
            # Marginal shuffles preserve the exact roster of the fitted cell.
            stream = np.random.default_rng([SEED,TRAITS.index(t),MEASURES.index(m),1])
            bank = np.stack([stream.permutation(x[mask]) for _ in range(200)])
            limit = np.quantile(abs(slopes(bank,y,C)),.95)
            ci = boot(x[mask],y,C,stream)
            rows.append(dict(trait=t,measure=m,people=len(y),slope=observed,interval=ci,
                             band=limit,outside=bool(abs(observed)>limit)))
            if tag=='EXPO-any' and m in MEASURES[:4]+('e1all',):
                null = abs(slopes(x[joint][:,mask],y,C))>limit
                if m!='e1all':
                    reference[0] += null
                if m!='e1':
                    reference[1] += null
    out = dict(rows=rows,shuffles=200,draws=2000,decision='description')
    if tag=='EXPO-one':
        a = rows[0]
        out.update(detectable=cal['e1']['detectable'],
                   decision=verdict(a['slope'],a['interval'],a['band'],cal['e1']['detectable']))
    if tag=='EXPO-any':
        for label,first_measure in [('without','e1'),('with','e1all')]:
            measures = [first_measure,'e2','e3','e5']
            observed = sum(r['outside'] for r in rows if r['measure'] in measures)
            counts = reference[int(label=='with')]
            bound = np.quantile(counts,.95)
            out[label] = dict(over=observed,cut=bound,distribution=np.bincount(counts,minlength=21).tolist())
            if label=='without' and all(cal[m]['detectable'] is not None for m in measures):
                out['decision'] = 'met' if observed>bound else 'could not say'
        out['rows'] = [r for r in rows if r['measure'] not in ('e4','e6')]
    return out

def contrast(z,reverse):
    a,b = ('next_','') if reverse else ('','next_')
    g = z.dropna(subset=['same',a+di.ANGER,b+di.ANGER,b+di.RESPECT])
    out = dict(people=g.id.nunique(),pairs=len(g))
    if g.same.nunique()<2 or g.id.nunique()<2:
        return dict(**out,reason='insufficient variation')
    X = np.column_stack((np.ones(len(g)),g.same.astype(float),g[a+di.ANGER],g[b+di.RESPECT],np.log(g.minutes)))
    y = g[b+di.ANGER].to_numpy(float)
    if np.linalg.matrix_rank(X[:,[0,2,3,4]])==np.linalg.matrix_rank(X):
        return dict(**out,reason='role not identified')
    ids = np.unique(g.id,return_inverse=True)[1]
    stack = np.zeros((out['people'],5,6))
    np.add.at(stack,ids,X[:,:,None]*np.column_stack((X,y))[:,None,:])
    rng = np.random.default_rng(SEED)
    weights = rng.multinomial(len(stack),np.full(len(stack),1/len(stack)),size=2000)
    A = (weights@stack.reshape(len(stack),-1)).reshape(-1,5,6)
    slopes = (np.linalg.pinv(A[:,:,:5])@A[:,:,5:])[:,1,0]
    return dict(**out,estimate=np.linalg.lstsq(X,y,rcond=None)[0][1],interval=np.quantile(slopes,[.025,.975]))


def role(k):
    _,p = di.x21(k)
    output = {}
    for cue in [di.RESPECT]+(['comfort'] if k=='0057' else []):
        z = di.warm(p,cue)
        floor = di.support(z)['partner']['both']
        for label,g in di.groups(z):
            if label in ('all','partner'):
                output[cue+'/'+label] = (dict(held=True,paired_people=floor) if label=='partner' and floor<80
                                         else dict(forward=contrast(g,False),reverse=contrast(g,True)))
    return dict(decision='description',fits=output,draws=2000)


def fixture():
    import pandas as pd
    rng = np.random.default_rng(SEED)
    x = rng.normal(size=100)
    c = np.column_stack([np.ones(len(x)),rng.normal(size=len(x))])
    assert np.isclose(slopes(x,x,c),1) and np.isclose(slopes(x,-x,c),-1)
    assert verdict(.2,[.1,.3],.1,.15)=='met' and verdict(-.2,[-.3,-.1],.1,.15)=='against'
    assert verdict(0,[-.09,.09],.1,.1)=='missed' and verdict(0,[-.2,.2],.1,.1)=='could not say'
    same = rng.integers(2,size=100)
    g = pd.DataFrame(dict(id=np.arange(100)//2,same=same,int_angry=x,next_int_angry=x+2*same,
                          next_status_respected=c[:,1],status_respected=c[:,1],minutes=np.exp(rng.normal(size=100))))
    assert np.isclose(contrast(g,False)['estimate'],2) and np.isclose(contrast(g,True)['estimate'],-2)
    return dict(positive=True,negative=True,reverse=True,unresolved=True,binding=di.fixture())


def run(u,d,mode):
    tag = w.name(u)
    family = tag.split('-')[0]
    if family=='EXPO':
        out = exposure(u,tag)
        limit = 'One wave of self-reports. Rating shares can reflect interpretation as well as exposure.'
    else:
        out = role('0056' if tag.endswith('0056') else '0057')
        limit = 'Role does not identify a person outside the partner group. Anger and respect are rated together.'
    summary(d,u,seen=di.SEEN[family],limit=limit,**out)
