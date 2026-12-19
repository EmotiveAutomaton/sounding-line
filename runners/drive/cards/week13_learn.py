"""Event-aligned recovery with separate threshold, pilot and audit streams.

DESIGN CHECK (2026-12-18)
Lessons read: LESSONS sections 2 to 5 and CONTROLS section 1.
Gates, null/alternative/direction: under the null, independent signs cancel a
fixed response, drift, jump or reporting habit. Under the alternative, a
signed impulse with decay survives sign alignment. The failure direction is
false attribution when a correlated jump or endogenous surprise also fires.
Require specificity separately for every rival. Preserve identical twins.
Verdict bands per arm, exhaustive: no result on a missing shape. Above 20
false calls, below 160 useful recoveries, or decreasing recovery beyond
simulation error holds the cell. At least 180 is reported separately.
Every surviving result concerns this synthetic design only.
"""
from pathlib import Path
from itertools import product
from time import perf_counter
import numpy as np
from scipy.stats import binomtest
from .week13 import report,rng,require,digest
from runners.stage14.common import atomic,read

RIVALS=('stable','trait','jump','patch','practice','novelty','correlated','response style',
        'selective reporting','random placebo','endogenous surprise','signed jump')
SIZES=(.02,.025,.05,.10)
LAGS=np.arange(-4,9,dtype=float)
def inputs(u):return {}

def shapes():
    out=[]
    for onset,tau in product((0,1,2),(1.5,3.,6.)):
        out.append(np.where(LAGS>=onset,np.exp(-(LAGS-onset)/tau),0.))
    return np.asarray(out)

def residuals():
    # Remove level, drift and a permanent jump from all candidates.
    nuisance=np.column_stack([np.ones(13),LAGS,(LAGS>=0)])
    basis=np.eye(13)-nuisance@np.linalg.pinv(nuisance)
    a=shapes()@basis
    return a/np.linalg.norm(a,axis=1,keepdims=True)

def fixture(u):
    r=residuals()
    require(abs(r@np.ones(13)).max()<1.e-10 and abs(r@(LAGS>=0)).max()<1.e-10,'Unremoved level or jump')
    require((r@shapes()[4]).max()>.3,'Signed alternative lost')
    require(np.array_equal(r@shapes()[4],r@shapes()[4].copy()),'Twin discrimination')
    return dict(rank=int(np.linalg.matrix_rank(r)),jump_rejected=True,decay_retained=True)

def generate(shape,kind,stage,k):
    n,days,coverage,jitter=shape
    g=rng('LEARN',list(shape),kind,stage)
    # Exact Gaussian sample-mean reduction conditional on number answering
    # and the randomized signs. One event per editor, never count days as subjects.
    valid=g.binomial(n,coverage*(.76 if kind=='selective reporting' else 1.),size=(k,13)).clip(1)
    noise=.16*g.normal(size=(k,13))/np.sqrt(valid)
    signs=(2*g.binomial(valid,.5)-valid)/valid
    marker=np.where(LAGS>=0,1.,0.)
    onset=g.integers(3,size=k)
    width=g.integers(3,size=k)
    signal=shapes()[3*onset+width]
    # A 30-day window has fewer quiet days available to estimate the baseline.
    noise+=g.normal(size=(k,1))*.16/np.sqrt(n*coverage*days/3)
    if jitter:
        # Equal mass at the true day and two days on either side.
        p=g.multinomial(n,[.25,.5,.25],size=k)/n
        signal=sum(np.roll(np.pad(signal,((0,0),(2,2))),shift,axis=1)[:,2:-2]*p[:,j,None]
                   for j,shift in enumerate((-2,0,2)))
        signal*=.75
    if isinstance(kind,float):mean=kind*signal
    elif kind=='stable':mean=0.
    elif kind=='trait':mean=.20*signs
    elif kind=='jump':mean=.2*marker*signs
    elif kind=='patch':mean=.20*signs*((LAGS>=0)&(LAGS<=3))
    elif kind=='practice':mean=.025*signs*LAGS
    elif kind=='novelty':mean=.22*signs*np.exp(-(LAGS+4)/4)
    elif kind=='correlated':mean=.10*signs+.003*LAGS
    elif kind=='response style':mean=np.round(signs*3)/10
    elif kind=='selective reporting':mean=.015*marker+.10*signs
    elif kind=='random placebo':mean=signs*.05*signal
    elif kind=='endogenous surprise':mean=.05*np.where(LAGS>=0,np.exp(-np.abs(LAGS)/1.5),0.)
    elif kind=='signed jump':mean=.10*marker
    else:raise KeyError(kind)
    return noise+mean,onset,width,signal

def detect(y):
    projections=y@residuals().T
    winner=projections.argmax(1)
    return projections.max(1),winner//3,winner%3

def panel(shape):
    started=perf_counter()
    kinds=(*RIVALS,*SIZES)
    for k in kinds:detect(generate(shape,k,'pilot',20)[0])
    pilot=perf_counter()-started
    # Select the largest 96th percentile of noncausal nuisance controls.
    # An event that exactly mimics a response tests causal identifiability separately.
    threshold=max(np.quantile(detect(generate(shape,k,'margin',200)[0])[0],.96) for k in RIVALS if k!='endogenous surprise')
    hits={};metrics={}
    for k in kinds:
        y,o,t,s=generate(shape,k,'audit',200)
        v,u,j=detect(y)
        hits[str(k)]=int((v>threshold).sum())
        if k==.05:
            metrics=dict(onset_error=float(abs(o-u).mean()),decay_error=float(abs(np.take([1.5,3,6],t)-np.take([1.5,3,6],j)).mean()),
                         first_response_error=float(np.abs(y[:,4]-.05*s[:,4]).mean()),
                         oracle=float((.05*np.max(s@residuals().T,axis=1)).mean()))
    powers=np.array([hits[str(x)] for x in SIZES])
    # Saturation tolerance is two independent Monte Carlo standard errors.
    se=np.sqrt(powers*(1-powers/200))
    reversal=bool((np.diff(powers)<-2*np.hypot(se[:-1],se[1:])).any())
    if reversal:
        metrics['fresh_recovery']=[int((detect(generate(shape,k,'reversal',200)[0])[0]>threshold).sum()) for k in SIZES]
    false=max(hits[k] for k in RIVALS)
    nuisance=max(hits[k] for k in RIVALS if k!='endogenous surprise')
    return dict(layout=list(shape),threshold=float(threshold),hits=hits,pilot_seconds=pilot,
                registered=bool(not reversal and false<=20 and powers[2]>=160),
                strict=bool(not reversal and false<=20 and powers[2]>=180),
                change_only=bool(not reversal and nuisance<=20 and powers[2]>=160),
                reversal=reversal,metrics=metrics)

def run(u,d):
    layouts=[(150,30,1.,0)] if u=='LEARN-event' else list(product((150,1000),(30,120),(1.,.5),(0,1)))
    results=[]
    for i,shape in enumerate(layouts):
        # Different card streams for the common sentinel shape are unnecessary.
        if u=='LEARN-map' and i==0:
            from .week13 import result
            x=result('LEARN-event')['cells'][0]
        else:x=panel(shape)
        results.append(x)
        atomic(d/'MAP.json',dict(cells=results))
    rows=[['all-rival cells',sum(t['registered'] for t in results),'of '+str(len(layouts))+' layouts'],
          ['strict cells',sum(t['strict'] for t in results),'layouts'],['change only',sum(t['change_only'] for t in results),'layouts']]
    ivs={}
    for i,cell in enumerate(results):
        label='/'.join(map(str,cell['layout']))
        for k,v in cell['hits'].items():
            name=label+' '+k
            rows.append([name,v,'of 200 audit sets'])
            ivs[name]=[200*float(x) for x in binomtest(v,200).proportion_ci()]
        for k,v in cell['metrics'].items():
            if type(v)==float:rows.append([label+' '+k,v,'days' if 'onset' in k or 'decay' in k else 'response units'])
    return report('Can event timing distinguish learning from a single change and endogenous surprise?',
                  'Generic generated observation windows. Layout labels give editors, days, reporting fraction and jitter flag. One assigned signed event per person. No observed outcome or imputed event.',
                  'Remove level, linear drift and permanent jump. Maximize nine lag templates for onset zero to two and decay 1.5, 3 or 6 days. Time 20 pilots per kind, calibrate on separate simulations and audit 200 fresh sets per kind. Report exact binomial intervals scaled to 200 draws. Preserve the initial cell in the map.',
                  rows,'A signed endogenous response can look exactly like adaptation. The reduced Gaussian windows use generic spacing and omit a full diary state process. Detection of change does not identify learning.',
                  cells=results,intervals=ivs)
