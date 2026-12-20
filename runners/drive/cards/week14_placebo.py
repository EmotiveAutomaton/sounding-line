"""Do fixed fake draws on the same played gambles mimic personal improvement?
DESIGN CHECK (2026-12-20)
Lessons read: LESSONS sections 2 to 5 and CONTROLS section 1.
The direction of this error is a false positive when noise inflates the gain.
In the other direction, chance cancellation pushes the estimate too low
and may hide a real bias in the comparison, a false negative.
Gates, null/alternative/direction: under the null an independent label
adds no predictive information. Under the alternative selection may mimic
a positive gain even when the label is random.
Failure direction: leakage pushes gain too high, producing false positives.
Counting an unrelated draw as timing evidence would overstate specificity.
Verdict bands per arm, exhaustive: broken pins, support or timing void the
panel. Under 20 players retain counts only. All other cases are descriptive.
"""
from pathlib import Path
from time import perf_counter
import numpy as np
from runners.stage14.common import atomic
from . import week14_history as h
from .week14_history import (scaled, windows, g, T, C, REPO, DESIGN, STATE, read, require,
                             rng, report, digest, freeze, interval, means, prior_plays, prefix, surfaces, fit)


def inputs(u):
    return {**h.inputs(u),Path(h.__file__):None,DESIGN/'HISTORY_PLACEBO.md':None,
            REPO/'tools/week14_placebo.py':None}


def fixture(u):
    a = h.fixture(u)
    b = scaled.fixture(u)
    require(a['time']==b['window'] and b['fixed_support'],'Sham fixture')
    return dict(**a,sham=b['sham_seed'])


def run(u,d):
    name = u.split('-')[-1]
    start_time = perf_counter()
    x,start,count,allcount = g.data()
    require(np.isfinite(x[:,:,6:8]).all() and np.isin(x[:,:,6],[0,1]).all(),'Prior plays')
    ids,offset,index,averages = prior_plays(x,start,count)
    hist = x[start[:,None]+np.arange(3)].reshape(len(start),90,-1)
    v = g.offers(hist)
    plays = x[index]
    z = g.offers(plays)
    past = prefix(plays,z)
    p = np.repeat(ids,len(T))
    y = plays[:,T,6].ravel()
    shock,bet = scaled.clocks(plays,windows.WINDOWS[name],True)
    shock = shock.ravel()
    gamble = bet.ravel()
    require(len(y)==359227 and len(start)==4240 and np.isin(y,[0,1]).all(),'Common panel')
    folds = rng('game',0).permutation(len(start))%5
    last = plays[:,T-1,6].ravel()
    amount = plays[:,T-1,7].ravel()
    current = z[:,T,:].reshape(len(y),-1)
    fixed = np.column_stack([current,z[:,T-1,:].reshape(len(y),-1),last,amount,
        past[:,:,4].ravel(),np.repeat(offset,len(T)),np.tile(T,len(ids)),shock,abs(shock),gamble,
        shock*last,shock*current[:,2],last*amount,past[:,:,-12:-7].mean(2).ravel()])
    extra = np.column_stack([np.repeat(averages,len(T),axis=0),past[:,:,:4].reshape(len(y),-1),
                            past[:,:,5:].reshape(len(y),-1),shock*current[:,0],shock*current[:,1]])
    def designs(train):
        recent,own,other,common = surfaces(hist,v,z,ids,train)
        base = np.column_stack([fixed,recent,own,other,shock*recent])
        # Include lapse and population displacement under signed and absolute shocks respectively.
        rich = np.column_stack([base,extra,shock*common,abs(shock)*(.5-recent),shock*past[:,:,3].ravel()])
        opposition = (own*common<0)&(own*(.5-recent)<0)&(own*other<0)&(shock!=0)
        return (base,rich),own,other,opposition
    rev = read(STATE/'reviews'/read(d/'RESERVATION.json')['review']['review'])
    pin = digest([u,rev['pins']])
    results = []
    for k in range(5):
        target = d/f'fold-{k}.json'
        old = d.parent/u/target.name
        if old.exists():
            rec = read(old)
            require(rec['pin']==pin and rec['fold']==k and rec['digest']==digest(rec['body']),'Changed fold')
        else:
            outer = folds==k
            inner = folds==((k+1)%5)
            train = ~(inner|outer)
            routes,_,_,_ = designs(train)
            trials = []
            for model,design in enumerate(routes):
                for c in C:
                    ll,_ = fit(design,y,train[p],inner[p],c)
                    trials.append((float(means(ll,p[inner[p]]).mean()),model,c))
            _,model,c = min(trials)
            del routes,design
            routes,own,other,opp = designs(~outer)
            te = outer[p]
            use = routes[model]
            vals,opposed,coefs = [],[],[]
            for term in (None,own,other):
                design = use if term is None else np.column_stack([use,shock*term])
                ll,coef = fit(design,y,~te,te,c)
                vals.append(means(ll,p[te]).tolist())
                opposed.append(means(ll[opp[te]],p[te&opp]).tolist() if (te&opp).any() else [])
                coefs.append(coef)
            body = dict(model=model,c=c,loss=vals,opposed=opposed,n=int((te&opp).sum()),
                        people=np.flatnonzero(outer).tolist(),own=coefs[1],donor=coefs[2])
            rec = dict(pin=pin,fold=k,digest=digest(body),body=body)
        freeze(target,rec)
        results.append(rec['body'])
        atomic(d/'progress-history.json',dict(finished=k+1,total=5,wall=perf_counter()-start_time))
    require(sorted(i for b in results for i in b['people'])==list(range(len(start))),'Player coverage')
    rows = [['Players',len(start),'players'],['Decisions',len(y),'decisions'],
            ['Prior to filter',len(allcount),'players'],['Opposed nonzero shocks',sum(r['n'] for r in results),'decisions'],
            ['Full history selected',sum(r['model'] for r in results),'folds']]
    sizes,cis = {},{}
    for key,label in [('loss','All'),('opposed','Opposed')]:
        values = np.column_stack([np.asarray(r[key]) for r in results])
        require(np.isfinite(values).all(),'Finite losses')
        n = values.shape[1]
        rows.append([label+' contributors',n,'players'])
        if n<20:
            continue
        for j,tag in enumerate((' rival',' personal',' donor')):
            rows.append([label+tag+' loss',float(values[j].mean()),'nats per decision'])
        for j,tag in [(0,' personal gain'),(2,' advantage over donor')]:
            dif = values[j]-values[1]
            rows.append([label+tag,float(dif.mean()),'nats per decision'])
            sizes[label+tag]=n
            cis[label+tag]=interval(dif,u+tag+label)
    for i,r in enumerate(results,1):
        for key in ('model','c','own','donor'):
            rows.append([f'Fold {i} '+key,r[key],'full history indicator' if key=='model' else 'ridge C' if key=='c' else 'logit coefficient'])
    return report('Can a fixed sham draw mimic personal improvement against selected history on the '+name+' clock?',
        'Returning game players with at least four plays. Hold out people. Evaluate trials 13 through 29 from play four onward on the original scaled panel.',
        'Use earlier offers and choices to estimate early and replacement policies. Choose a short or fuller history model and penalty in an inner person fold. Rebuild using the other four folds. Compare personal and donor displacements interacted with the fixed independent sign on each played, nonconstant gamble. Keep the observed payoff history. Resample 2,000 player means. Opposed requires a nonzero shock and disagreement with population, chance and donor.',
        rows,('The future draw is unavailable at choice time. This is a timing falsification only. ' if name=='lead' else '')+
        'One sham schedule is a falsification check only. Observed return and gamble decisions are selected. Donors share a training pool. Intervals describe the evaluated players conditional on the fitted policies. No causal, effort or retrieval claim.',
        sizes=sizes,intervals=cis)
