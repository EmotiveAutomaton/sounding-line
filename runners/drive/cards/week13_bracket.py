"""Explore resolution above the frozen LOOK margin without changing the parent.

DESIGN CHECK · 2026-12-18. LESSONS 2–5, CONTROLS 1, LOOK_BRACKET.md.
Null: direct and two motor laws must each yield at most 20/200 joint calls.
Alternative: recovery rises with separation. Guard false precision at a
strict boundary. Report a tested floor only for a complete stable suffix
at 160/200 or 180/200. Otherwise report unresolved or unqualified.
"""
from pathlib import Path
import time
import numpy as np
from scipy.optimize import brentq
from scipy.special import softmax, rel_entr
from scipy.stats import binomtest
from . import week13_resolution as parent
from .week13 import RAW, STATE, DESIGN, UNITS, require, report, result, digest, seed
from runners.stage14.common import read, filehash, atomic

LEVELS=(.00525,.0055,.006,.0075)
SIGNAL=tuple('gain-'+format(k,'.5f') for k in LEVELS)
CONTROLS=parent.ARMS[:3]
KINDS=CONTROLS+SIGNAL
BASE='LOOK-resolution'

def inputs(u):
    return {**parent.inputs(BASE),Path(parent.__file__):None,
            DESIGN/'RESOLUTION.md':None,DESIGN/'LOOK_BRACKET.md':None}

def bracket(counts,bar):
    for i,level in enumerate(LEVELS):
        if min(counts[i:])>=bar:
            return level
    return None

def reversal(counts):
    p=np.asarray(counts,float)
    se=np.sqrt(p*(1.-p/200.))
    return bool(np.any(np.diff(p)<-2.*np.hypot(se[1:],se[:-1])))

def measure(draws,margin):
    gain,lo,hi=np.asarray(draws,dtype=float).T
    require(np.isfinite([gain,lo,hi]).all() and np.all(lo<=hi),'invalid paired interval')
    return float(gain.mean()),int((lo>0).sum()),int(((lo>0)&(gain>margin)).sum())

def calibrate(B,ok,people,base,anchor,start,goals):
    # The log density ratio is the parent's planted direction up to an
    # additive row constant and scale. It is only defined on legal acts.
    require(np.all(base[ok]>0) and np.all(anchor[ok]>0),'degenerate law')
    origin=np.full_like(base,-np.inf)
    origin[ok]=np.log(base[ok])
    direction=np.zeros_like(base)
    direction[ok]=np.log(anchor[ok])-origin[ok]
    ids=np.unique(people,return_inverse=True)[1]
    w=1./np.bincount(ids)[ids]
    w*=len(w)/w.sum()
    def gap(a):
        law=softmax(origin+a*direction,axis=1)
        slope=parent.solve(B,law,ok,start,0.,w)
        rival=softmax(np.where(ok,B@slope,-np.inf),axis=1)
        return float(np.average(rel_entr(law,rival).sum(1),weights=w)),law
    result={}
    for label,goal in goals:
        a=brentq(lambda v:gap(v)[0]-goal,0.,1.,xtol=1.e-8)
        actual,law=gap(a)
        require(abs(actual-goal)<1.e-6 and np.all(law[~ok]==0),'bad oracle')
        result[label]=(actual,law)
    return result

def fixture(u):
    proof=parent.fixture(BASE)
    require(bracket([161,150,190,200],160)==.006 and bracket([2,4,6,8],160) is None,'suffix')
    require(reversal([188,50,190,200]) and not reversal([110,159,190,200]),'reversal')
    require(measure([[.005,.001,.009],[.006,0.,.012],[.006,.001,.011]],.005)[1:]==(2,1),'strict margin')
    # Three legal acts, unequal group sizes, no linear column can
    # single out the middle act. Verify the known symmetric rival.
    B=np.tile(np.array([[[-1.],[0.],[1.],[3.]]]),(7,1,1))
    ok=np.tile([True,True,True,False],(7,1))
    base=np.tile([1/3,1/3,1/3,0.],(7,1))
    other=np.tile([.2,.6,.2,0.],(7,1))
    test=calibrate(B,ok,[1,1,1,2,2,3,4],base,other,np.zeros(1),zip(SIGNAL,LEVELS))
    for key,goal in zip(SIGNAL,LEVELS):
        p=test[key][1][0,:3]
        require(abs(float(p@np.log(3*p))-goal)<1.e-6,'fixture projection')
    return dict(**proof,oracle=True,strict_boundary=True,stable_suffix=True)

def run(u,d):
    from tools.week13_block import DRAIN
    old=result(BASE)
    require(old['complete'],'incomplete anchor')
    anchor={k:v for k,v,_ in old['rows']}
    margin=anchor['decision threshold']
    require(margin==.005,'different frozen threshold')
    first=time.process_time()
    X,ok,p,_,_=parent.panel()
    laws,_,start=parent.law(X,ok,p)
    grid=calibrate(X[:,:,:15],ok,p,laws['direct'],laws['twice'],start,zip(SIGNAL,LEVELS))
    A=np.ascontiguousarray(X[:,:,[*range(15),16]])
    folds=parent.st.folds(p,'LOOK')
    require(len(set(folds))==5,'missing fold')
    for label,(_,law) in grid.items():laws[label]=law
    def stamp(folder):
        r=read(folder/'RESERVATION.json')['review']
        f=STATE/'reviews'/r['review']
        require(filehash(f)==r['hash'] and r['unit']==u and r['attempt']==folder.name,'review mismatch')
        return digest(read(f)['pins'])
    pin=stamp(d)
    if d!=RAW/u:require(stamp(RAW/u)==pin,'input changed')
    progress={}
    history={}
    repairs=[]
    def draw(stage,label,i):
        key=[u,label,stage,i]
        name=stage+'-'+str(i).zfill(3)+'-'+label.replace(' ','_')+'.json'
        src=RAW/u/name
        if d!=RAW/u and src.is_file():
            box=read(src)
        else:
            before=time.perf_counter()
            notes=[]
            vals=parent.trial(u,label,stage,i,A,ok,p,folds,laws[label],np.r_[start,0.],notes)
            r=dict(key=key,seed=seed(*key),stamp=pin,gain=vals,wall=time.perf_counter()-before,repairs=notes)
            box=dict(record=r,sha256=digest(r))
        r=box['record']
        require(digest(r)==box['sha256'] and r['key']==key and r['stamp']==pin and r['seed']==seed(*key)
                and r['wall']>0 and all(n['residual']<=1.e-8 for n in r['repairs']),'corrupt draw')
        measure([r['gain']],margin)
        atomic(d/name,box)
        repairs.extend(r['repairs'])
        history[name]=filehash(d/name)
        progress[stage][label].append(r['gain'])
    def phase(stage,kinds,n):
        progress[stage]={k:[] for k in kinds}
        for i in range(n):
            elapsed=time.process_time()-first
            left=min(DRAIN-time.time(),(UNITS[u][2]-time.process_time())/2)
            if left<240+max(180,3*len(kinds)*elapsed/max(1,len(history))):return False
            for k in kinds:draw(stage,k,i)
            atomic(d/'CURRENT.json',dict(sets=len(history),stage=stage,completed_per_arm=i+1,
                   elapsed_cpu=time.process_time()-first,arms=kinds))
        return True
    rows=[['fixed states',len(A),'opportunities'],['held people',len(np.unique(p)),'participants'],
          ['frozen margin',margin,'nats per decision']]
    for k,(actual,_) in grid.items():rows.append([k+' oracle',actual,'nats per decision'])
    intervals={}
    def tally(stage):
        calls=[]
        for k,draws in progress[stage].items():
            if not draws:continue
            gain,positive,joint=measure(draws,margin)
            tag=k+' '+stage
            rows.extend([[tag+' mean gain',gain,'nats per decision'],
                         [tag+' positive lower bound',positive,'of '+str(len(draws))+' sets'],
                         [tag+' clears',joint,'of '+str(len(draws))+' sets']])
            intervals[tag+' clears']=[float(x)*len(draws) for x in binomtest(joint,len(draws)).proportion_ci()]
            calls.append(joint)
        return calls
    ok_pilot=phase('pilot',KINDS,20)
    rows.append(['pilot CPU',time.process_time()-first,'seconds including setup'])
    full=ok_pilot and phase('audit',KINDS,200)
    tested=len(progress.get('audit',{}).get('direct',[]))
    rows.append(['audit count',tested,'sets per kind'])
    rates=tally('audit') if tested else []
    established=False
    if full:
        flip=reversal(rates[3:])
        if flip:
            full=phase('repeat',SIGNAL,200)
            tally('repeat')
        established=not flip and max(rates[:3])<=20
        rows.extend([['reversal',int(flip),'one if triggered'],['valid controls',int(max(rates[:3])<=20),'one if clear']])
        for bar in (160,180):
            threshold=bracket(rates[3:],bar) if established else None
            rows.append([str(bar)+' resolved',int(threshold is not None),'one if a tested suffix clears'])
            if threshold is not None:rows.append([str(bar)+' first tested gain',threshold,'nats per decision'])
    rows.extend([['omitted first audit sets',1400-tested*7,'sets'],['certified fallback fits',len(repairs),'fits']])
    atomic(d/'INVENTORY.json',dict(stamp=pin,files=history,repairs=repairs))
    status=('Time-limited prefix. No bracket.' if not full else
            'Read only the tested levels with a stable suffix.' if established else 'A control or ordering check held the bracket.')
    return report('At what tested gain above the useful margin does the fixed search comparison become reliable?',
        'Generated decisions at 14,561 fixed random-price opportunities from 250 people. No new observed choices.',
        'Use the parent detector unchanged. Compare five-fold held-person logits with and without bounded value. Refit by fold and resample person means 2,000 times. Exclude 20 pilots per kind. Audit 200 fresh sets per kind, with three conditional controls. Count positive lower bounds separately from also exceeding the frozen margin. Give exact binomial 95% intervals on the count scale. Require at most 20 false alarms per control and a stable suffix of 160 or 180 recoveries.',
        rows,status+' This exploratory map cannot upgrade the original .005 result, identify a cause or establish a human effect. No interpolation between levels.',
        intervals=intervals,complete=bool(full),valid=bool(established),headline=SIGNAL[0]+' audit clears' if tested else 'audit count',
        rival='direct history with price and motor distance')
