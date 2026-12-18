"""Independent OWN1 replays. Every choice is held back, not later.

DESIGN CHECK. LESSONS 2 to 5. Compare crowd gain to three decimals
and the random stranger comparison to .005. Keep the same hash assignment
for both facets of a response. Test order reversal, odd counts, holdout
isolation, both gain signs and leave-one-browser-out rates on invented rows.
"""
from contextlib import closing
from itertools import groupby
from pathlib import Path
import gzip
import hashlib
import json
import sqlite3
import numpy as np

from runners.stage14.common import read,atomic,now
from . import week12 as w, week12_inventory as inv
from .week11_r44_common import summary

KEYS=tuple('W10-OWN1-all-heldback-b2-c'+c for c in '12')
# Original scenario dimensions. No attribute of a respondent is read.
DIMS=('Species','Intervention','Gender','Fitness')
ARMS=('crowd','stranger')
PRIOR=(.5,1,2,4,8,16,32,64,128,256)


def inputs(pins):
    db,=[p for p in pins if p.name=='source.sqlite']
    members,=[p for p in pins if p.name=='PRIVATE_COUNTS.jsonl.gz']
    history,=[p for p in pins if p.name=='execute_SUMMARY.json' and p.parent.name=='OWN1-all-heldback-b2']
    base=read(history)
    if tuple(base['dimensions'])!=DIMS or base['seed']!=41:
        raise ValueError('Choice order changed')
    cfg=base['fit']['counts']
    if tuple(cfg['a_grid'])!=PRIOR or cfg['n_strangers']!=20 or cfg['n_refused']:
        raise ValueError('Different choice estimator')
    return db,members,cfg


def design(bound):
    from .week12_hard import LIST
    key,leg,fit,ref,pins,public,review=bound
    if leg not in ('replay','halves') or ref['name']!='held back, not later / own_over_'+ARMS[KEYS.index(key)]:
        raise ValueError('Wrong choice comparison')
    inputs(pins)
    return w.plan(fit['source'],pins,[LIST],1800,2.5,[public,review,Path(__file__),Path(inv.__file__)])


def partition(records):
    keys=[r[1] for r in records]
    ranks=sorted((hashlib.sha256(('OWN1:41:'+k).encode()).digest(),k) for k in keys)
    return {key for _,key in ranks[:len(keys)//2]}


def tabulate(records):
    test=partition(records)
    counts=[[0]*4 for _ in range(4)]
    for _,k,choice,kind,levels,positive in records:
        offset=2*int(k in test)
        counts[offset][1]+=1
        counts[offset+1][1]+=choice
        if levels==1 and kind in DIMS and kind!='Intervention':
            j=DIMS.index(kind)
            counts[offset][j]+=1
            counts[offset+1][j]+=positive
    return counts


def collect(pins,d,half=None):
    db,source,cfg=inputs(pins)
    roster={}
    with gzip.open(source,'rt',encoding='utf8') as stream:
        for item in map(json.loads,stream):
            if item['eligible']:
                roster[item['user']]=tuple(tuple(item['dimensions'][k][:2]) for k in DIMS)
    if len(roster)!=cfg['n_people']:
        raise ValueError('Different returning cohort')
    matrix=np.empty((len(roster),4,4),float)
    assignment=np.empty(len(roster),np.int8) if half else None
    query=('SELECT usr,rid,chosen,dim,levels,positive FROM pairs '
           'WHERE bad=0 AND interventions=1 AND saved=1 AND n=2 ORDER BY usr,rid')
    i=0
    with closing(sqlite3.connect(db.as_uri()+'?mode=ro&immutable=1',uri=True)) as conn:
        conn.execute('PRAGMA query_only=ON')
        conn.execute('PRAGMA cache_size=-32768')
        for user,items in groupby(conn.execute(query),key=lambda r:r[0]):
            if user not in roster:
                continue
            n,k,h,t=tabulate(list(items))
            expected=roster.pop(user)
            if any((n[j]+h[j],k[j]+t[j])!=expected[j] for j in range(4)):
                raise ValueError('Per-browser count changed')
            matrix[i]=(n,k,h,t)
            if half:
                assignment[i]=half(user)
            i+=1
            if i%10000==0:
                atomic(d/'COUNT_PROGRESS.json',dict(at=now(),fingerprints=i))
    if roster or i!=len(matrix):
        raise ValueError('Missing returning fingerprint')
    n,k,h,t=matrix.transpose(1,0,2)
    if (n.sum(),h.sum())!=(cfg['n_trace'],cfg['n_heldout']) or min(n.sum(1).min(),h.sum(1).min())<=0:
        raise ValueError('Changed held-back support')
    return n,k,h,t,assignment


def shrink(n,k):
    remaining=n.sum(0)-n
    rates=np.divide(k.sum(0)-k,remaining,out=np.full(n.shape,.5),where=remaining>0)
    observed=n>0
    yes=k[observed]
    no=(n-k)[observed]
    prior=rates[observed]
    def risk(a):
        scale=yes+no-1+a
        p=(yes-1+a*prior)/scale
        q=(no-1+a*(1-prior))/scale
        return -(yes@np.log(np.clip(p,.02,.98))+no@np.log(np.clip(q,.02,.98)))
    alpha=min(PRIOR,key=risk)
    return rates,(k+alpha*rates)/(n+alpha),alpha


def gains(n,k,h,t,stranger):
    rates,own,alpha=shrink(n,k)
    size=len(n)
    def loss(p):
        p=np.clip(p,.02,.98)
        return -(t*np.log(p)+(h-t)*np.log1p(-p)).sum(1)/h.sum(1)
    if stranger:
        rng=np.random.default_rng(41)
        each=np.arange(size)
        other=np.zeros(size)
        # Match the reference's single-precision stranger probabilities.
        for _ in range(20):
            indexes=(each+rng.integers(1,size,size=size))%size
            p=(k[indexes].astype('f')+(alpha*rates).astype('f'))/(n[indexes].astype('f')+np.float32(alpha))
            other+=loss(p)/20
    else:
        other=loss(rates)
    return other-loss(own)


def fixture():
    simple=[('x',str(i),1,'Species',1,0) for i in range(11)]
    assert tabulate(simple)==tabulate(simple[::-1])
    assert tabulate(simple)[2]==[5,5,0,0] and tabulate(simple)[3]==[0,5,0,0]
    n=np.full((40,4),10.)
    k=n*(np.arange(40)%2)[:,None]
    p,_,_=shrink(n,k)
    assert np.isclose(p[0,0],20/39)
    for other in (False,True):
        assert gains(n,k,n,k,other).mean()>0 and gains(n,k,n,n-k,other).mean()<0
        sides=np.repeat([0,1],20)
        test=k.copy()
        test[sides==1]=n[sides==1]-k[sides==1]
        answers=split_gains(n,k,n,test,sides,other)
        assert answers[0]['val']>0>answers[1]['val'] and sum(r['n'] for r in answers)==40
    return dict(odd=True,stable=True,two_dimensions=True,leave_one_out=True,reversal=True,split=True)


def split_gains(n,k,h,t,side,stranger):
    out=[]
    for j in (0,1):
        use=side==j
        if use.sum()<2:
            raise ValueError('Too few distinct browser keys')
        gain=gains(n[use],k[use],h[use],t[use],stranger)
        out.append(dict(label='held back, not later / '+ARMS[int(stranger)]+' / browser half '+str(j),
                        val=gain.mean(),n=len(gain),obs=int(h[use].sum()),unit='browser fingerprints'))
    return out


def run(bound,u,d,classify):
    from .week12_hard import half
    key,leg,fit,ref,pins,_,_=bound
    arm=KEYS.index(key)
    n,k,h,t,side=collect(pins,d,half if leg=='halves' else None)
    if (len(n),h.sum())!=(ref['people'],ref['observations']):
        raise ValueError('Published choice totals differ')
    if leg=='halves':
        rows=split_gains(n,k,h,t,side,bool(arm))
        same=all(np.sign(r['val'])==np.sign(ref['estimate']) for r in rows)
        summary(d,u,source='Awad et al. (2018), Moral Machine. [Source archive](https://osf.io/3hvt2/).',
                sample='Returning browser fingerprints, held back, not later. Each browser has equal weight.',
                method='Hash each fingerprint into one half by the first SHA-256 byte. Preserve the seeded within-browser split. Refit shrinkage and crowd rates in each half, excluding the target browser. Compare own log loss against '+
                       ('20 other traces drawn from the same half.' if arm else 'the crowd in the same half.'),
                decision='sign kept' if same else 'sign changed',
                basis='Compare only the sign of the reduction in log loss per choice against the filed sign.',
                limit='The split is not in time. A browser’s own choices can predict other choices without showing that earlier choices predict later ones. A fingerprint can represent multiple visitors.',
                quantities=[dict(label='held back, not later / '+ARMS[arm]+' / filed gain',
                                 val=ref['estimate'],iv=ref['interval'],n=len(n),unit='browser fingerprints',obs=int(h.sum())),*rows])
        return
    values=gains(n,k,h,t,bool(arm))
    point=values.mean()
    rng=np.random.default_rng(451827)
    draws=[rng.choice(values,len(values)).mean() for _ in range(2000)]
    sizes=dict(n=len(values),unit='browser fingerprints',obs=int(h.sum()))
    label='held back, not later / '+ARMS[arm]
    summary(d,u,source='Awad et al. (2018), Moral Machine. [Source archive](https://osf.io/3hvt2/).',
        sample='Returning browser fingerprints, held back, not later. Each browser has equal weight.',
        method='Hold back the lowest half of seeded response hashes inside each browser. Estimate crowd rates without the target browser and choose shrinkage by leaving out one trace choice at a time. Compare log loss in nats per choice against '+
               ('20 randomly selected other traces per fingerprint.' if arm else 'the crowd.'),
        decision='reproduces' if classify(point,ref['estimate'],bool(arm)) else 'differs',
        basis=('Random stranger agreement uses a tolerance of 0.005.' if arm else 'Point estimates must match to three decimals.')+
              ' The independent 95% interval resamples whole fingerprints 2,000 times.',
        limit='The split is not in time. A browser’s own choices predict other choices, without showing that earlier choices predict later ones. A fingerprint can represent multiple visitors.',
        quantities=[dict(label=label+' / filed gain',val=ref['estimate'],iv=ref['interval'],**sizes),
                    dict(label=label+' / independent gain',val=point,iv=np.quantile(draws,[.025,.975]),**sizes)])
