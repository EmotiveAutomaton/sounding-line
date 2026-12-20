"""Earlier criticism or disregard and the next reported feeling.
DESIGN CHECK (2026-12-20)
Lessons read: LESSONS sections 2 to 5 and CONTROLS section 1.
Gates, null/alternative/direction: under the null a proximity term adds
no forecast gain over prior ratings, exposure and lag. Under the
alternative a smooth change can improve prediction or lose to free bins.
The direction of this error is a false positive when a reporting pattern
looks like recovery. Subtracting an affected feeling can push change too low.
Verdict bands per arm, exhaustive: broken clock, scale or holdout voids.
Under 20 people keep counts only. Otherwise describe held predictions and
paired movements, never an identified recovery curve.
"""
from pathlib import Path
import numpy as np
from . import week14_traces as base, week11_ih_diary as ih
from .week14 import report,require,DESIGN,REPO,rng
from .week14_common import means,interval


def inputs(u):
    return {**base.inputs(u),Path(base.__file__):None,Path(ih.__file__):None,
            DESIGN/'ADJACENT.md':None,REPO/'tools/week14_benchmark.py':None,
            REPO/'tools/week14_adjacent.py':None}


def bands(minutes,shift):
    return np.clip(base.band(minutes)+shift,0,3)


def neutral_slope(a,b,ids,keep):
    require(len(np.unique(ids[keep]))>=20,'No training reference')
    _,ix,ct = np.unique(ids[keep],return_inverse=True,return_counts=True)
    weights = 1/ct[ix]
    x,y = b[keep],a[keep]
    x = x-np.average(x,weights=weights)
    y = y-np.average(y,weights=weights)
    variance = weights@(x*x)
    require(variance>0,'Constant reference')
    return float((weights@(x*y))/variance)


def fixture(u):
    minute = np.array([.1,89.9,90,240,720,1440])
    require(bands(minute,0).tolist()==[0,0,1,2,3,3] and
            bands(minute,-1).tolist()==[0,0,0,1,2,2],'Lag edge')
    a = np.arange(40,dtype=float)
    b = a*2
    b[25:] = 0
    require(abs(neutral_slope(b,a,a,a<25)-2)<1.e-12,'Held outcome entered slope')
    return dict(minutes=True,reference=True,penalties=len(base.PENALTIES))


def held_losses(x,y,p,folds):
    out = np.zeros(len(p))
    seen = np.zeros(len(p),int)
    for k in range(5):
        test = folds==k
        dev = folds==((k+1)%5)
        tr = ~(test|dev)
        require(test.any() and dev.any() and not np.intersect1d(p[test],p[~test]).size,'Held people')
        errors = [float(means(s,p[dev]).mean()) for s in base.ridge_grid(x,y,p,tr,dev)]
        require(len(errors)==8 and np.isfinite(errors).all(),'Training scores')
        pick = int(np.argmin(errors))
        out[test] = next(s for i,s in enumerate(base.ridge_grid(x,y,p,~test,test)) if i==pick)
        seen[test] += 1
    require(np.isfinite(out).all() and (seen==1).all(),'Missing predictions')
    return out


def extract(k):
    fields = [*base.CUES,*base.TARGETS]
    f = ih.sequence(k,fields)
    f['made'] = f.created_esm.map(ih.clock.clock.seconds)
    pairs = ih.paired(f,['made','answered',*fields])
    if k=='0057':
        require(len(pairs)==20905 and pairs.id.nunique()==1678,'Clock census')
    delta = (pairs.b_made-pairs.a_answered)/60
    valid = ((pairs.a_answered>=pairs.a_made)&(pairs.b_answered>=pairs.b_made)&(delta>0)&(delta<=1440))
    support = valid & pairs[[z+field for z in ('a_','b_') for field in fields]].notna().all(axis=1)
    p = np.unique(pairs.id[support],return_inverse=True)[1]
    values = [pairs.loc[support,[z+field for field in fields]].to_numpy(float) for z in ('a_','b_')]
    require(np.isin(values,np.arange(1,7)).all() and len(np.unique(p))>=100,'Ratings')
    rows = [['Adjacent pairs',len(pairs),'pairs'],['Ordered within one day',int(valid.sum()),'pairs'],
            ['Complete pairs',len(p),'pairs'],['Contributors',int(p.max()+1),'people']]
    return p,delta[support].to_numpy(float),values[0]-1,values[1]-1,rows


def run(u,d):
    _,_,name,diary = u.split('-')
    j = ('criticism','disregard').index(name)
    p,lag,a,b,rows = extract(diary)
    y = b[:,2+j].astype(int)
    focal,ref = a[:,2+j],a[:,3-j]
    cue = a[:,j]
    folds = rng('adjacent',diary).permutation(p.max()+1)[p]%5
    direct = np.column_stack([a,focal**2,cue*focal,np.log1p(lag),np.log1p(lag)*focal])
    ld = held_losses(direct,y,p,folds)
    sizes,ci = {},{}
    def compare(key,arr):
        require(np.isfinite(arr).all(),'Invalid comparison')
        sizes[key] = len(arr)
        ci[key] = interval(arr,u+key)
        rows.append([key,float(arr.mean()),'nats per item'])
    compare('Direct loss',means(ld,p))
    predictions = {}
    for label,term in [('Smooth',np.exp(-lag[:,None]/np.array([30,90,240,720]))),
                       ('Binned',np.eye(4)[bands(lag,0)])]:
        x = np.column_stack([direct,term,term*cue[:,None],term*focal[:,None]])
        predictions[label] = held_losses(x,y,p,folds)
        compare(label+' gain',means(ld-predictions[label],p))
    compare('Smooth over binned',means(predictions['Binned']-predictions['Smooth'],p))
    # For the contrast only, train a descriptive slope in low-cue first reports.
    slope = np.zeros(len(p))
    for k in range(5):
        slope[folds==k] = neutral_slope(focal,ref,p,(folds!=k)&(a[:,0]<=1)&(a[:,1]<=1))
    shift = y-focal
    other = b[:,3-j]-ref
    exposed = cue>=3
    rows.append(['Earlier high cue',int(exposed.sum()),'pairs'])
    for off in (-1,0,1):
        band = bands(lag,off)
        for i in range(4):
            use = (band==i)&exposed
            key = 'Shift '+str(off)+' band '+str(i+1)
            n = len(np.unique(p[use]))
            rows.extend([[key+' people',n,'people'],[key+' pairs',int(use.sum()),'pairs']])
            if n<20:continue
            for lam in (0.,.8,1.,1.2):
                value = means((shift-lam*slope*other)[use],p[use])
                text = key+' loading '+str(lam)
                rows.append([text,float(value.mean()),'rating steps'])
                ci[text] = interval(value,u+text)
                sizes[text] = n
    return report('Does the time since a report of '+name+' improve the forecast of the next '+('anger' if not j else 'sadness')+' rating in '+diary+'?',
        'Adjacent same-day interactions in diary '+diary+' with complete criticism, disregard, anger and sadness ratings. Earlier submission strictly precedes later creation.',
        'Hold out people. Compare a prior-rating and elapsed-time forecast with smooth and binned time interactions. Choose among eight penalties in training. Separately measure next-minus-prior change after a high cue, subtracting the other feeling at zero, 80, 100 and 120 percent of a low-cue training loading. Shift whole lag bins one step each way, clipping at the edges. Bootstrap 2,000 paired person means.',
        rows,'The forecast conditions on the observed gap at prompt creation. Bins in minutes are [0,90), [90,240), [240,720), [720,1440]. The companion rating may also respond. Report time cannot date the event. No unaffected reference, causal effect or half-life is identified.',
        sizes=sizes,intervals=ci)
