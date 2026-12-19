"""Dependence and timing diagnostics on generated examples only.

DESIGN CHECK (2026-12-18)
Lessons read: LESSONS sections 2 to 5 and CONTROLS section 1.
Gates, null/alternative/direction: under the null the policies have equal
payoff because independence makes the assumed likelihood exact. Under the
alternative copying weakens the second message and can increase regret.
Under the null the removed event-day jump leaves noise and at most 20 calls.
Under the alternative a true decay produces a positive matched projection
and at least 160 hits at .05. A shifted jump can inflate false positives.
Verdict bands per arm, exhaustive: stop on broken invariants. Show zero or
positive regret under the stated finite law. Over 20 false calls, reversal
or fewer than 160 hits hold a timing cell. Show 180 separately. Otherwise
describe detection in this law only. Neither arm tests human mechanisms.
"""
from pathlib import Path
from time import perf_counter
import numpy as np
from scipy.stats import binomtest
from . import week13 as w, week13_learn as L, week13_heads as H

CROSS=(.796-.7806)/.096
READS=(0.,.1,.25,.5,1.,CROSS)
ARCHIVES=(0.,.1,.25,.5)
PLANTS=(.025,.05,.1)
RIVALS=('stable','ramp',-2,-1,0,1,2)

def inputs(u):
    return {w.DESIGN/'RANK5.md':None,Path(L.__file__):None,Path(H.__file__):None}

def payoffs(copy,accuracy):
    # Columns are true states. Rows are the two possible second messages.
    channels=copy*np.array([[1,1],[0,0]])+(1-copy)*np.array(
        [[accuracy,1-accuracy],[1-accuracy,accuracy]])
    joint=channels*np.array([.8,.2])
    return joint@np.array([[.9,0,.75],[0,.9,.75]])

def policy(q,r):
    a=(.78-.8*r)/(1-r)
    w.require(0<=a<=1 and abs(.8*r+(1-r)*a-.78)<1.e-12,'Archive reliability')
    tables=[payoffs(q,.8),payoffs(r,a)]
    actions=[np.argmax(t,axis=1) for t in tables]
    values=[.75]+[float(t.max(1).sum()-c) for t,c in zip(tables,(.02,.03))]
    ties=[i for i,v in enumerate(values) if max(values)-v<1.e-12]
    return ties[0],values,tables,actions,len(ties)>1

def contrast(q,r):
    informed,v,actual,_,tie=policy(q,r)
    naive,_,_,acts,_=policy(q,0.)
    payoff=.75 if not naive else float(actual[naive-1][np.arange(2),acts[naive-1]].sum()-(.02,.03)[naive-1])
    gap=v[informed]-payoff
    w.require(gap>=-1.e-12 and (r!=0 or abs(gap)<1.e-12),'Information inequality')
    return [q,r,informed,naive,tie,v[informed],payoff,max(gap,0.)]

def source():
    cells=[contrast(q,r) for r in ARCHIVES for q in READS]
    mean=float(np.mean([c[-1] for c in cells]))
    switches=sum(c[2]!=c[3] for c in cells)
    rows=[['average payoff loss',mean,'payoff per decision'],['changed first choices',switches,'of 24 cells'],
          ['informed ties',sum(c[4] for c in cells),'of 24 cells'],
          ['largest payoff loss',max(c[-1] for c in cells),'payoff per decision']]
    for r in ARCHIVES:
        group=[c for c in cells if c[1]==r]
        rows.extend([[f'copy {r:g} changes',sum(c[2]!=c[3] for c in group),'of 6 cells'],
                     [f'copy {r:g} mean loss',float(np.mean([c[-1] for c in group])),'payoff per decision']])
    return w.report('Can hidden copying reduce the value of an equally accurate archive?',
        'One first reading and one optional purchase. Six reread regimes crossed with four archive regimes, each cell weighted equally.',
        'Enumerate both faults and both messages. Keep archive accuracy at .78 by adjusting its independent branch. Price rereading at .02 and the archive at .03. Score the independence policy under the true law, including its final act. Give ties to stopping, then rereading.',
        rows,'The mixture weights, fallback and payoffs are stipulated. The exact grid carries no sampling uncertainty or human estimate.',
        basis=f'Ignoring copying changes {switches} of 24 first choices and costs {mean:.6g} payoff per decision on average.',
        columns=['reread copy','archive copy','informed source','independence source','informed tie',
                 'informed payoff','independence payoff','regret'],sources=['stop','reread','archive'],cells=cells,
        headline=rows[0][0],sizes={rows[0][0]:24})

def signal(arm):
    t=L.LAGS
    if arm=='stable':return np.zeros_like(t)
    if arm=='ramp':return .10*np.clip((t+1)/3,0,1)
    if arm in PLANTS:return arm*np.exp(-np.maximum(t,0)/3)*(t>=0)
    w.require(arm in RIVALS,'Unknown change point')
    return .10*(t>=arm)

def generated(n,arm,stage,k):
    g=w.rng('LEARN-shifts',n,arm,stage)
    count=g.binomial(n,.75,(k,len(L.LAGS))).clip(1)
    out=.16*g.standard_normal(count.shape)/np.sqrt(count)
    margin=np.sqrt(n*.75*(56-12))
    out+=.16*g.normal(size=(k,1))/margin
    out+=.035*g.normal(size=(k,1))*np.sin((L.LAGS+4)*np.pi/6)/margin
    return out+signal(arm)

def shifts():
    frozen=w.result('LEARN-lengths')['cells']
    rows=[]; ivs={}; sizes={}; cells=[]
    for n in (300,1678):
        bound,=[c['bound'] for c in frozen if c['shape']==[n,56,3.,.75,0,1.]]
        start=perf_counter()
        for arm in RIVALS+PLANTS:L.detect(generated(n,arm,'pilot',20))
        pilot=perf_counter()-start
        def count(arm,stage='audit'):
            y=generated(n,arm,stage,200)
            calls=L.detect(y)[0]>bound
            if arm==.05:w.require(np.array_equal(calls,L.detect(y.copy())[0]>bound),'Indistinguishable twin')
            hits=int(calls.sum())
            name=f'{n} {stage} '+(f'jump {arm:+d}' if isinstance(arm,int) else str(arm))
            rows.append([name,hits,'sets'])
            ivs[name]=[float(a*200) for a in binomtest(hits,200).proportion_ci()]
            sizes[name]=200
            return hits
        false=[count(a) for a in RIVALS]
        power=np.asarray([count(a) for a in PLANTS])
        se=np.sqrt(power*(1-power/200))
        reversal=bool((np.diff(power)<-2*np.hypot(se[:-1],se[1:])).any())
        extra=[count(a,'repeat') for a in PLANTS] if reversal else []
        failed=[str(a) for a,c in zip(RIVALS,false) if c>20]
        clean=not failed and not reversal
        cells.append(dict(n=n,bound=bound,pilot_seconds=pilot,false=false,plants=power.tolist(),
            failed=failed,reversal=reversal,repeat=extra,ordinary=bool(clean and power[1]>=160),
            strict=bool(clean and power[1]>=180)))
        rows.append([f'{n} false conditions above limit',len(failed),'of 7 rivals'])
    summary=' '.join(f"At {c['n']} people the rivals above 20 of 200 were {', '.join(c['failed']) or 'none'}. The useful transient cleared {c['plants'][1]} times." for c in cells)
    return w.report('Can a permanent jump near an event pass for a transient?',
        'Generated 56-day diaries at 75% observation, 300 or 1,678 people, centered on a signed event. Each of ten conditions per size has 20 excluded pilot sets and 200 independent audit sets.',
        'Retain the LEARN-lengths threshold for a three-day decay without delay or sign error. Compare permanent .10 jumps at five offsets in days, a ramp and no change with three decays. Report exact 95% binomial limits in sets of 200. Repeat large reversals once. A rival above 20 holds the layout even with 160 or 180 useful recoveries.',
        rows,'The timing perturbation tests one model of event alignment. Identical observed responses cannot identify their cause. The earlier qualification stays fixed.',
        basis=summary,intervals=ivs,sizes=sizes,cells=cells,headline='300 false conditions above limit')

def fixture(u):
    if u=='SOURCE-stress':
        for q in READS:
            w.require(np.allclose(policy(q,0.)[1],H.posterior(q),rtol=0,atol=1.e-10),'Independent crossover')
            w.require(contrast(q,0.)[-1]<1.e-12,'Independent policy mismatch')
        w.require(policy(CROSS,0.)[4] and policy(CROSS,0.)[0]==1,'Tie order')
        w.require(contrast(1.,.5)[-1]>0,'Hidden dependence lost')
        return dict(grid=24,tie=True,independent=True)
    y=generated(300,.05,'fixture',20)
    w.require(np.array_equal(L.detect(y)[0],L.detect(y.copy())[0]),'Twin discrimination')
    w.require(np.max(np.abs(L.residuals()@signal(0)))<1.e-10 and
              np.max(np.abs(L.residuals()@signal(1)))>.01,'Event alignment')
    w.require(np.allclose(signal(.1),.1*L.shapes()[1]),'Decay shape')
    return dict(twin=True,exact_jump_removed=True,offset_retained=True)

def run(u,d):
    return source() if u=='SOURCE-stress' else shifts()
