"""Crossed negotiator separation under frozen early-count features.
DESIGN CHECK (2026-12-21)
Lessons read: LESSONS sections 2, 3, 5 and CONTROLS section 1.
Gates, null/alternative/direction: under the null permuted issue labels
carry no predictive value beyond the prior. Under the alternative held
targets retain informative mentions. The failure direction of reused
partners in training is optimism. Exclude both training seats.
Verdict bands per arm, exhaustive: absent pairing closes, underlinking
limits to description, 21 false passes holds, otherwise check intervals.
"""
import numpy as np
from pathlib import Path
from sklearn.linear_model import LogisticRegression
from .week15 import read,require,report,rng,completed,freeze,DESIGN
from . import week15_pareto as p
from runners.stage14.common import atomic,now

def inputs(u):
    return {**p.inputs(u),p.GROUP:None,Path(p.__file__):None,DESIGN/'SEPARATION.md':None}

def samples():
    x=[]
    y=[]
    for a in p.records():
        for k,r in sorted(a['participant_info'].items()):
            x.append(p.base.counts(a['chat_logs'],k))
            y.append(p.base.issues.index(r['value2issue']['High'].lower()))
    return np.array(x),np.array(y),np.array(read(p.GROUP))

def scores(x,y,folds):
    n=len(x)
    ll=np.zeros((n,2))
    for i in range(5):
        tr=np.repeat((folds!=i).all(1),2)
        te=folds.reshape(-1)==i
        require(not np.any(tr&te),'Train overlap')
        prior=(np.bincount(y[tr],minlength=3)+1)/(tr.sum()+3)
        model=LogisticRegression(max_iter=500).fit(x[tr],y[tr])
        require(model.n_iter_.max()<500,'Fit')
        ll[te,0]=-np.log(prior[y[te]])
        ll[te,1]=-model.predict_log_proba(x[te])[np.arange(te.sum()),y[te]]
    return ll.reshape(-1,2,2).mean(1)

def compute(x,y,groups):
    n=len(groups)
    sums=np.zeros((2,n,2))
    count=np.zeros((2,n))
    for r in range(10):
        folds=(rng('W15-split',r).permutation(groups.max()+1)%5)[groups]
        ll=scores(x,y,folds)
        both=folds[:,0]==folds[:,1]
        sums[0]+=ll
        sums[1,both]+=ll[both]
        count[0]+=1
        count[1]+=both
    return sums,count

def fixture(u):
    gen=rng('W15-split-test')
    g=np.arange(240).reshape(-1,2)
    y=gen.integers(0,3,len(g)*2)
    f=g%5
    ll=scores(np.eye(3)[y],y,f)
    require((ll[:,0]-ll[:,1]).mean()>.5 and not (f[:,0]==f[:,1]).any(),'Separation')
    return dict(distinct=True,signal=True)

def run(u,d):
    x,y,g=samples()
    if u.endswith('null'):
        gains=[]
        for i in range(200):
            perm=rng(u,i).permuted(x,axis=1)
            require(np.array_equal(perm.sum(1),x.sum(1)),'Volume')
            loss,n=compute(perm,y,g)
            v=(loss[:,:,0]-loss[:,:,1]).sum(1)/n.sum(1)
            freeze(d/f'panel-{i:03}.json',dict(i=i,gains=v.tolist()))
            gains.append(v)
            atomic(d/'PANELS.json',dict(at=now(),done=i+1,total=200))
        totals=(np.array(gains)>.005).sum(0)
        return report('Can shuffled early counts pass the separated gain screen?',p.SAMPLE,
           'Permute the three issue counts within each role in each of 200 panels. Refit training priors and logistic heads in every fold of ten repeats. Hold the affected scope at 21 gains above .005.',
           [['Target exceedances',int(totals[0]),'of 200 panels'],['Both exceedances',int(totals[1]),'of 200 panels'],
            ['Roles with unequal counts',int((np.ptp(x,axis=1)>0).sum()),'roles']],
           'The null preserves talk volume and cannot establish person identity.',gate='closed' if totals[0]>=21 else 'open')
    anchor=scores(x,y,np.repeat((rng('DYAD-casino').permutation(len(g))%5)[:,None],2,axis=1))
    prior=anchor[:,0]-anchor[:,1]
    require(round(float(prior.mean()),3)==.188,'Anchor')
    loss,count=compute(x,y,g)
    rows=[]
    ints={}
    gen=rng(u)
    n=g.max()+1
    for label,weights in [('dialogue',gen.multinomial(len(g),np.full(len(g),1/len(g)),2000)),
                          ('key',gen.multinomial(n,np.full(n,1/n),2000))]:
        if label=='key':
            weights=weights[:,g[:,0]]*weights[:,g[:,1]]
        weights=weights.astype(float)
        for j,scope in enumerate(('Target','Both')):
            diff=loss[j,:,0]-loss[j,:,1]
            denom=weights@count[j]
            require((denom>0).all(),'Empty panel')
            if label=='dialogue':
                rows.extend([[scope+' unique dialogues',int((count[j]>0).sum()),'dialogues'],
                             [scope+' role tests',int(count[j].sum()*2),'repeated role tests'],
                             [scope+' prior loss',float(loss[j,:,0].sum()/count[j].sum()),'nats per role'],
                             [scope+' calibrated loss',float(loss[j,:,1].sum()/count[j].sum()),'nats per role']])
            for name,z in [('gain',diff),('paired drop',prior*count[j]-diff)]:
                key=scope+' '+name+' by '+label
                rows.append([key,float(z.sum()/count[j].sum()),'nats per role'])
                ints[key]=np.quantile(weights@z/denom,[.025,.975]).tolist()
    return report('Does early issue information transfer across separated negotiator roles?',p.SAMPLE,
        'Assign whole grouping keys to five folds in ten repeats. Exclude both held keys from training. Score each target and the subset with both roles in the same fold. Pair the baseline by dialogue with the same repeat weights. Use 2,000 dialogue draws and 2,000 key draws with product weights.',
        rows,'Key equality is a proxy for repeated participation. Intervals condition on the ten fitted partitions. The null and independent reconstruction govern any transfer claim.',intervals=ints,headline='Target gain by dialogue')
