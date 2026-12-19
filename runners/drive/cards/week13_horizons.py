"""Rank-three horizon table and two-step planning check on paid prefixes.

DESIGN CHECK (2026-12-18)
Lessons read: LESSONS sections 2 to 5 and CONTROLS section 1.
Gates, null/alternative/direction: under the null the direct history
forecast suffices. Under the alternative a continuation plan improves
early choice. Conditioning on longer trajectories biases either direction.
Retain every trial through observed stopping and check held subjects.
Verdict bands per arm, exhaustive: invalid support voids affected arm.
Missing baseline or model closes that comparison. All remaining cells,
including adverse estimates, are descriptive on this exposed inventory.
"""
from pathlib import Path
import numpy as np
from . import week13_heads as h,week13_stats as st,week13_look as look
from .week13 import require,report,result,rng,digest
from runners.stage14.common import atomic

def inputs(u):
    return {**look.inputs('LOOK-next'),Path(look.__file__):None}

def fixture(u):
    x=np.ones(25);p=np.ones(25)
    a=look.two_step(x,p,np.zeros(5))
    b=look.two_step(x,p,np.ones(5)*11)
    require(np.allclose(a,b) and np.ptp(a)<1e-10,'translation or tie error')
    require(np.all(a>=h.worth(x,0,p)-1e-10),'stopping option absent')
    return dict(**look.fixture(u),two_purchase=True)

def run(u,d):
    data=look.setup()
    rows=[];sizes={};ivs={};audit=[]
    for layout in h.COUNTS:
        group=[t for t in data if t['layout']==layout]
        X,y,allowed,p,task,meta=look.build(group,'paid',False)
        folds=st.folds(p,'LOOK');trial=meta[:,0]
        require(len(group)==2500 and len(np.unique(trial))==len(group),'missing start')
        trialp=np.array([t['pid'] for t in group])
        start=meta[:,1]==0
        short=meta[:,1]<4
        losses={}
        slots=[('price',[0,1,2,3,4,5,12]),('history',list(range(15))),
               ('continuous',list(range(16))),('discrete',list(range(15))+[16])]
        for label,cols in slots:
            z=np.empty(len(y))
            for f in range(5):
                te=folds==f
                require(not (set(p[te])&set(p[~te])),'overlap')
                score,_=look.fit(X[:,:,cols],y,allowed,~te,te)
                z[te]=look.loss(score,y[te],allowed[te])
                for horizon in (1,2,3,4):
                    valid=te&(meta[:,1]<horizon)
                    require(valid.any(),'empty fold')
                    audit.append([layout,f,label,horizon,int(valid.sum()),float(st.means(z[valid],p[valid]).mean())])
                atomic(d/'fit.json',dict(folds=len(audit)//4,latest=audit[-1][:4]))
            losses[label]=z
        for horizon in (1,2,3,4):
            use=meta[:,1]<horizon
            tag=f'{layout} first {horizon}'
            rows.extend([[tag+' opportunities',int(use.sum()),'decisions'],[tag+' trials',len(group),'starts']])
            summed={}
            for model,z in losses.items():
                a=np.bincount(trial[use],weights=z[use],minlength=len(group))
                summed[model]=a
                rows.append([tag+' '+model,float(st.means(a,trialp).mean()),'nats per sequence'])
                rows.append([tag+' '+model+' normalized',float(st.means(z[use],p[use]).mean()),'nats per decision'])
            delta=losses['history']-losses['discrete']
            st.estimate(delta[use],p[use],task[use],tag+' incremental gain',rows,ivs,sizes)
            c=summed['history']-summed['discrete']
            if horizon==4:
                rows.append([tag+' cumulative gain',float(st.means(c,trialp).mean()),'nats per sequence'])
        # Extended planning versus the exact single-purchase forecast on the same first decisions.
        R=X[start].copy()
        require(np.array_equal(trial[start],np.arange(len(group))),'trial ordering')
        R[:,:25,-1]=np.array([look.two_step(t['weights'],t['price'],np.zeros(5)) for t in group])
        plan,_=look.baseline(R,y[start],allowed[start],p[start],task[start],layout,slots[-1][1])
        one,_=look.baseline(X[start],y[start],allowed[start],p[start],task[start],layout,slots[-1][1])
        diff=look.loss(one,y[start],allowed[start])-look.loss(plan,y[start],allowed[start])
        st.estimate(diff,p[start],task[start],layout+' two reveal gain',rows,ivs,sizes)
        # Chronological extrapolation is separate from the held-person scores.
        early=meta[:,4]<20
        late=~early
        scores=[]
        for _,cols in (slots[1],slots[-1]):
            z,_=look.fit(X[:,:,cols],y,allowed,early,late)
            scores.append(look.loss(z,y[late],allowed[late]))
        st.estimate(scores[0]-scores[1],p[late],task[late],layout+' chronological gain',rows,ivs,sizes)
        atomic(d/(layout+'.json'),dict(cells=[a for a in audit if a[0]==layout],prefix=digest(rows)))
    require(len(audit)==240,'grid incomplete')
    return report('When in the first four purchase decisions does a value-based forecast help?',
        'Experiment 5, all 7,500 trials and all starting decisions. Five person folds, three layouts, four models and four horizons. Retain a stop if it occurs within the horizon.',
        'Fit each model on training trajectories once. Score held prefixes through each action limit. Resample held-person mean losses 2,000 times and check tasks. Compare an exact two-reveal rollout with an immediate stopping option against a one-reveal calculation on first actions. Test the final ten trials per person separately after training on the first twenty.',
        rows,'The 240 fold cells reuse the same people. Horizons count paid decisions or termination. Two-reveal planning treats a completed reveal as a single purchase at its full price. The chronological arm reuses participants. No model sees hidden prize realizations.',
        headline='random first 4 incremental gain',intervals=ivs,sizes=sizes,fold_table=audit,
        rival='direct price and visible history',direction='higher')
