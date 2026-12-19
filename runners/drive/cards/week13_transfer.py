"""Transfer of paid search forecasts to a held-out price layout.

DESIGN CHECK (2026-12-18)
Lessons read: LESSONS sections 2 to 5 and CONTROLS section 1.
Gates, null/alternative/direction: under the null shared prices and travel
suffice and exchanging the added path cannot reliably improve loss. Under
the alternative the correct value path adds predictive information and
shuffling it should remove that advantage. The failure direction is an
upward bias from reusing a participant, problem or price layout in training.
Exclude all three together.
Verdict bands per arm, exhaustive: abort on leakage or an illegal action.
No exchange or 21 positives voids a comparison. Missing support leaves no
reading. Otherwise give the exposed description at any sign or size.
"""
from pathlib import Path
import numpy as np
from runners.stage14.common import atomic,read,filehash
from . import week13 as w,week13_look as look,week13_stats as st,week13_resolution as fit

def inputs(u):
    return {**fit.inputs('LOOK-next'),Path(fit.__file__):None,w.DESIGN/'RANK5.md':None}

def partition(p,t,layout):
    person=st.folds(p,'LOOK')
    task=st.folds(t,'LOOK-transfer-task')
    for arm in np.unique(layout):
        hold=layout==arm
        for i in np.unique(person[hold]):
            for j in np.unique(task[hold&(person==i)]):
                test=hold&(person==i)&(task==j)
                train=(~hold)&(person!=i)&(task!=j)
                w.require(not any(np.intersect1d(v[train],v[test]).size for v in (p,t,layout)),'Exposure leak')
                yield str(arm),int(i),int(j),train,test

def paths(p,ticks):
    starts=np.flatnonzero(ticks==0)
    w.require(len(starts) and starts[0]==0,'Missing first decision')
    bucket={}
    for a,n in zip(starts,np.diff(np.r_[starts,len(p)])):
        w.require(np.all(p[a:a+n]==p[a]) and np.array_equal(ticks[a:a+n],np.arange(n)),'Split trial')
        bucket.setdefault((p[a],n),[]).append(a)
    return [np.array(ids)[:,None]+np.arange(n) for (_,n),ids in bucket.items() if len(ids)>1]

def exchange(groups,g,n):
    donor=np.arange(n)
    for group in groups:
        a=g.permutation(group)
        donor[a.ravel()]=np.roll(a,1,axis=0).ravel()
    return donor

def fixture(u):
    result=look.fixture(u)
    fit.fixture(u)
    a,p,t=np.indices((3,6,6)).reshape(3,-1)
    visits=np.zeros(len(p),int)
    for _,_,_,train,test in partition(p,t,a):
        w.require(train.any() and test.any(),'Empty fixture')
        visits[test]+=1
    w.require(np.all(visits==1),'Coverage')
    ids=np.array([0,0,0,0,1,1,0])
    idx=exchange(paths(ids,np.array([0,1,0,1,0,1,0])),w.rng(u,'fixture'),len(ids))
    w.require(idx.tolist()==[2,3,0,1,4,5,6],'Time order or singleton')
    price=np.arange(7)+1
    gross=np.arange(7)**2
    w.require(np.array_equal((gross-price)-gross+gross[idx],gross[idx]-price),'Changed recipient price')
    return dict(result,held_layout=True,held_problem=True,exhaustive=True,matched_trajectory=True)

def coefficients(u,d,stamp,arm,i,j,k,A,Y,ok,train):
    key=[stamp,arm,i,j,k]
    name=f'fit-{arm}-{i}-{j}-{k}.json'
    old=w.RAW/u/name
    path=d/name
    if old.exists():
        prior=read(old)
        w.require(prior['key']==key and w.digest([key,prior['b']])==prior['digest'],'Stale fit')
        if old!=path:atomic(path,prior)
    else:
        b=fit.solve(A[train,:,:k],Y[train],ok[train],np.zeros(k)).tolist()
        atomic(path,dict(key=key,b=b,digest=w.digest([key,b])))
    r=read(path)
    w.require(r['key']==key and len(r['b'])==k and r['digest']==w.digest([key,r['b']]),'Fit readback')
    return np.asarray(r['b'])

def run(u,d):
    review=read(d/'RESERVATION.json')['review']
    f=w.STATE/'reviews'/review['review']
    w.require(filehash(f)==review['hash'],'Review changed')
    stamp=w.digest(read(f)['pins'])
    data=look.setup()
    counts=look.h.COUNTS
    w.require(len({(r['pid'],r['index']) for r in data})==len(data)==sum(counts.values()),'Trial keys')
    X,y,ok,p,t,m=look.build(data,'paid',False)
    layout=np.asarray([r['layout'] for r in data])[m[:,0]]
    w.require(all(sum(r['layout']==a for r in data)==n for a,n in counts.items()),'Layout support')
    w.require(np.all(ok[np.arange(len(y)),y]) and np.isfinite(X).all(),'Illegal action')
    # State 25, stop, stays the zero reference. Omit both prior-trial summaries.
    A=np.concatenate((X[:,:,:13],X[:,:,7:8]**2,X[:,:,-1:]),axis=2)
    Y=np.eye(26)[y]
    folds=list(partition(p,t,layout))
    if len(np.unique(t))<2 or any(not tr.any() for _,_,_,tr,_ in folds):
        return w.report('Can the value comparison transfer to an unseen layout?',
            'Exposed Experiment 5 decisions.','Exclude people, tasks and layouts simultaneously.',
            [['problems',len(np.unique(t)),'problems']],'Empty training fold. No transfer estimate.',reading='Unsupported')
    seen=np.zeros(len(y),int)
    logits=np.empty((3,len(y),26))
    beta=np.empty(len(y))
    for pos,(arm,i,j,train,test) in enumerate(folds):
        for k in (13,14,15):
            b=coefficients(u,d,stamp,arm,i,j,k,A,Y,ok,train)
            logits[k-13,test]=A[test,:,:k]@b
        beta[test]=b[-1]
        seen[test]+=1
        atomic(d/'CURRENT.json',dict(stage='fit',folds=pos+1,total=len(folds)))
    w.require(np.all(seen==1) and np.isfinite(logits).all(),'Prediction coverage')
    loss=np.array([look.loss(v,y,ok) for v in logits])
    rows=[];ivs={};sizes={};passed={};samples={}
    revealed=(~ok[:,:25]).any(axis=1)
    for arm,n in counts.items():
        mask=layout==arm
        for name,value,unit in [
            ('held trials',n,'trials'),('decisions',int(mask.sum()),'decisions'),
            ('people',len(np.unique(p[mask])),'people'),('problems',len(np.unique(t[mask])),'problems'),
            ('no purchase stops',int(np.sum(mask&(m[:,1]==0)&(y==25))),'trials'),
            ('censored endings',int(n-np.sum(mask&(y==25))),'trials'),
            ('test folds',sum(a==arm for a,*_ in folds),'intersections')]:
            rows.append([arm+' '+name,value,unit])
        for i,name in enumerate(('linear','quadratic','with value')):
            rows.append([arm+' '+name+' loss',float(st.means(loss[i,mask],p[mask]).mean()),'nats per decision'])
        for label,sel,a,b in [('value',mask,1,2),('motor',mask,0,1),('before reveal',mask&~revealed,1,2),
                              ('after reveal',mask&revealed,1,2)]:
            tag=arm+' '+label
            rows.append([tag+' decisions scored',int(sel.sum()),'decisions'])
            if len(np.unique(p[sel]))>=2:
                st.estimate(loss[a,sel]-loss[b,sel],p[sel],t[sel],tag+' gain',rows,ivs,sizes)
        groups=paths(p[mask],m[mask,1])
        samples[arm]=sum(int(group.size) for group in groups)
        rows.append([arm+' exchangeable',samples[arm],'decisions'])
        if not groups:
            passed[arm]=None
            continue
        g=w.rng(u,arm,'gross')
        gross=X[mask,:,-1]+X[mask,:,1]
        coef=beta[mask,None]
        base=logits[2,mask]-coef*gross
        reference=loss[1,mask]
        people=p[mask]
        choice=y[mask]
        legal=ok[mask]
        values=[]
        for draw in range(200):
            donor=exchange(groups,g,len(people))
            delta=reference-look.loss(base+coef*gross[donor],choice,legal)
            values.append(st.means(delta,people))
            if draw%25==24:atomic(d/'CURRENT.json',dict(stage='exchange',layout=arm,draws=draw+1))
        passed[arm]=st.guard(values,arm,rows,ivs)
        sizes[arm+' control pass rate']=200
    flags={a:k is not None and k<21 for a,k in passed.items()}
    for a,v in flags.items():rows.append([a+' control clear',int(v),'one for yes'])
    return w.report('Does bounded information value help when the price layout is absent from training?',
        'Experiment 5. All 7,500 exposed trials, including immediate stops. Each forecast excludes the entire target layout and both the participant and problem folds. Unobserved endings are censored.',
        'Use five participant folds crossed with five problem folds. Compare linear travel, added squared travel, then the exact bounded value of one look. Omit earlier-trial summaries. Positive gains reduce log loss. Average by person with 2,000 resamples, halves and a task check. In 200 controls rotate only gross-value paths within person, layout and length. Retain recipient prices, masks, travel, fitted coefficients and rival. Singletons stay fixed.',
        rows,'The primary layout is random prices. A layout with no exchange or at least 21 control passes is void. Matching on duration makes this an implementation check. Exposure prevents fresh confirmation or a claim about mental computation.',
        reading='Description' if flags['random'] else 'Void',headline='random value gain',intervals=ivs,sizes=sizes,
        controls=passed,exchanged=samples,clear=flags,rival='direct search with linear and quadratic travel costs')
