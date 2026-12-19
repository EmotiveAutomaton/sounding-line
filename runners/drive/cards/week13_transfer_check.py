"""Reconcile saved paid-search fits without invoking the transfer operator.

DESIGN CHECK (2026-12-18)
Lessons read: LESSONS sections 2 to 5 and CONTROLS section 1.
Gates, null/alternative/direction: under the null of correct reconstruction
every denominator and count agrees and gains differ by less than 1e-8.
Under the alternative a wrong fold, price or exchanged history changes a
score. The failure direction is false reassurance from shared scoring code.
Verdict bands per arm, exhaustive: reject a corrupt fit. A mismatch holds
the check. Even an exact replay never repairs a control at or over 21.
"""
from pathlib import Path
import numpy as np
from runners.stage14.common import read,atomic
from . import week13 as w,week13_replay as replay

def inputs(u):
    files=list(w.completed('LOOK-transfer').glob('fit-*.json'))
    w.require(len(files)==225,'Incomplete fit bank')
    return {**replay.inputs('CHECK-look'),Path(replay.__file__):None,w.DESIGN/'TRANSFER_CHECK.md':None,
            **{p:None for p in files}}

def losses(logits,legal,y):
    # Sum exp relative to the purchased action. Accumulate in log space.
    ref=logits[np.arange(len(y)),y]
    return np.logaddexp.reduce(np.where(legal,logits-ref[:,None],-np.inf),axis=1)

def fixture(u):
    z=np.array([[0.,1000.,0.],[1.,1.,1.]])
    ok=np.array([[1,0,1],[1,1,1]],bool)
    w.require(np.allclose(losses(z,ok,[0,2]),np.log([2,3])),'Masked log score')
    w.require(losses(z,~np.zeros_like(ok),[0,2])[0]>999,'Mask mutation')
    return dict(mask=True,logarithm=True,fit_count=225)

def assignment(keys,domain):
    ids=sorted(set(keys))
    fold=w.rng(domain,'master',0).permutation(len(ids))
    return {key:int(i%5) for key,i in zip(ids,fold)}

def run(u,d):
    src=w.completed('LOOK-transfer')
    original=w.result('LOOK-transfer')
    receipt=read(src/'RESERVATION.json')['review']
    stamp=w.digest(read(w.STATE/'reviews'/receipt['review'])['pins'])
    pars={}
    for path in src.glob('fit-*.json'):
        item=read(path)
        pin,arm,i,j,n=item['key']
        w.require(stamp==pin and path.name==f'fit-{arm}-{i}-{j}-{n}.json' and
                  len(item['b'])==n and item['digest']==w.digest([item['key'],item['b']]),'Bad fit')
        pars[arm,i,j,n]=np.array(item['b'])
    data=sorted(replay.h.trials(),key=lambda r:(r['pid'],r['index']))
    people=assignment([r['pid'] for r in data],'LOOK')
    problems=assignment([r['task'] for r in data],'LOOK-transfer-task')
    old={name:v for name,v,_ in original['rows']}
    rows=[];matched=[];keys=set()
    for arm in replay.h.COUNTS:
        ordinal={}; pats={};ids=[];states=[];trials=0
        for t in data:
            pid=t['pid']
            prior=ordinal.get(pid,0)
            ordinal[pid]=prior+1
            if t['layout']!=arm:continue
            trials+=1
            a=len(ids)
            for x,ok,y,k in replay.reconstruct(t,prior,[]):
                # History columns 13 and 14 are deliberately absent.
                w.require(ok[y] and k==len(ids)-a,'Bad prefix')
                ids.append(pid)
                states.append((np.column_stack((x[:,:13],x[:,7]**2,x[:,-1])),ok,y,people[pid],problems[t['task']]))
            if len(ids)>a:pats.setdefault((pid,len(ids)-a),[]).append(a)
        X,legal,y,p,t=map(np.asarray,zip(*states))
        _,idx=np.unique(ids,return_inverse=True)
        counts=np.bincount(idx)
        def average(v):return np.bincount(idx,weights=v)/counts
        scores=[];b=np.zeros(len(y))
        for n in (13,14,15):
            z=np.empty_like(legal,float)
            for i in range(5):
                for j in range(5):
                    take=(p==i)&(t==j)
                    key=arm,i,j,n
                    w.require(take.any(),'Missing test intersection')
                    keys.add(key)
                    z[take]=np.einsum('ijk,k->ij',X[take,:,:n],pars[key])
                    b[take]=pars[key][-1]
            scores.append(losses(z,legal,y))
        errors=[abs(average(s).mean()-old[arm+' '+name+' loss']) for name,s in zip(('linear','quadratic','with value'),scores)]
        for a,c,name in ((0,1,'motor'),(1,2,'value')):
            errors.append(abs(average(scores[a]-scores[c]).mean()-old[arm+' '+name+' gain']))
        groups=[(np.asarray(v),n) for (_,n),v in pats.items() if len(v)>1]
        support=sum(len(v)*n for v,n in groups)
        seq=np.arange(len(y));g=w.rng('LOOK-transfer',arm,'gross')
        gross=X[:,:,-1]+X[:,:,1]
        draws=[];passes=0
        for draw in range(200):
            perm=seq.copy()
            for v,n in groups:
                order=g.permutation(len(v))
                dest=v[order,None]+np.arange(n)
                perm[dest]=v[order[np.arange(len(v))-1],None]+np.arange(n)
            w.require((idx==idx[perm]).all() and np.array_equal(np.sort(perm),seq)
                      and (perm!=seq).sum()==support,'Trajectory mapping')
            alt=z+(gross[perm]-gross)*b[:,None]
            gain=average(scores[1]-losses(alt,legal,y))
            draws.append(float(gain.mean()))
            passes+=int(gain.mean()>.005 and gain.mean()-1.96*np.std(gain,ddof=1)/np.sqrt(len(counts))>0)
            if draw%25==24:atomic(d/'CURRENT.json',dict(layout=arm,draws=draw+1))
        good=bool(trials==old[arm+' held trials'] and len(ids)==old[arm+' decisions'] and
                  support==old[arm+' exchangeable'] and passes==old[arm+' control passes'] and max(errors)<1.e-8)
        matched.append(good)
        rows.extend([[arm+' maximum absolute difference',float(max(errors)),'nats per decision'],
                     [arm+' controls reproduced',passes,'of 200 exchanges'],
                     [arm+' lowest control gain',min(draws),'nats per decision'],
                     [arm+' highest control gain',max(draws),'nats per decision'],
                     [arm+' reconciled',int(good),'one for yes']])
    w.require(len(keys)==len(pars)==225,'Fit coverage')
    rows.insert(0,['layouts reproduced',sum(matched),'of 3 layouts'])
    return w.report('Does a separate calculation reproduce the failed transfer control?',
        'The same 7,500 exposed trials, 225 frozen coefficient sets and three price layouts. No new participants or fits.',
        'Recover the visible state from logged attempts with CHECK-look. Compute the cost relative to the chosen action. Rebuild the same participant and problem folds and the 200 within-person path rotations per layout. Verify a bijection, keep the original price and rival, compare counts exactly and require losses and gains within 0.00000001 nats.',
        rows,'A match verifies the calculation only. A failed control still voids the original comparison. The control range is the minimum and maximum of exactly the same exchanges.',
        reading='Description' if all(matched) else 'Void',headline='layouts reproduced',
        basis=f'{sum(matched)} of three layouts matched the saved scores, support and control counts.',
        sizes={'layouts reproduced':3},rival='recorded transfer losses and exchanges')
