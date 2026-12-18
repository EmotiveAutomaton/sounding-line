"""Recompute the two AQ14 diary estimators from the original interaction ratings.

DESIGN CHECK. LESSONS sections 2 to 5, CONTROLS section 1.
Check the registered rosters before comparing any estimates. A deterministic
weight fit must match at three decimals. The ten-fold rank fit has a .005
tolerance. An inconsistent denominator is an error, not evidence of a reversal.
Constructed checks include known rank, opposing personal slopes, a zero
component and a deliberately inadequate calendar. No operator imports.
"""
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.optimize import root
from scipy.special import expit
from scipy.stats import t

from . import week12 as w, week12_inventory as inv
from .week11_r44_common import summary

KEYS=tuple(key for code in ('0057','0056') for key in
           ('T21-'+code+'-c1','T21-'+code+'-c2','T91-rank-'+code))


def reference(key,aggregate):
    if key.startswith('T21-'):
        data=aggregate['panels']['all-features']
        stat='repeat_split' if key.endswith('c1') else 'gain'
        item=data['outcomes']['int_pleasure'][stat]
        features=data['features']
        outcomes=['int_pleasure']
    else:
        data=aggregate['result']
        assert data['counts']['rank']==2 and data['counts']['n_folds']==10
        item=data['share']
        features=list(data['patterns'][0]['features'])
        outcomes=list(data['cuts'])
    return dict(counts=data['counts'],features=features,outcomes=outcomes,
                estimate=item['est'],interval=[item['lo'],item['hi']])


def design(bound):
    key,leg,fit,ref,pins,public,review=bound
    if leg not in ('replay','halves','early'):
        raise ValueError('Unknown component')
    assert len(ref['features'])==ref['counts']['features']
    return w.plan(fit['source'],pins,[w.PREFIX+'HARD-list-retry1'],1200,1.8,
                  [Path(__file__),Path(inv.__file__),public,review])


def eligible(frame,rank):
    by_id=frame.groupby('id').day
    if rank:
        return frame.loc[by_id.transform('size')>=6]
    late=by_id.rank(method='dense') > (by_id.transform('nunique')+1)//2
    keep=pd.Series(True,index=frame.index)
    for arm in (late,frame.day.mod(2)):
        keep &= frame.groupby(['id',arm]).day.transform('size').groupby(frame.id).transform('min').ge(3)
        keep &= arm.groupby(frame.id).transform('nunique').eq(2)
    return frame.loc[keep]


def ratings(path,ref,rank):
    x,y=ref['features'],ref['outcomes']
    cols=['id','day','beep','interaction',*x,*y]
    f=pd.read_csv(path,sep='\t',usecols=cols,dtype={'id':str},low_memory=False)
    f=f.loc[(f.interaction==1)&f.id.notna()&f.day.mod(1).eq(0)]
    f=eligible(f.dropna(subset=x+y),rank).sort_values(['id','day','beep'])
    if not f[x+(y if rank else [])].isin(range(1,7)).all().all():
        raise ValueError('Unexpected interaction scale')
    if not rank and not f.int_pleasure.between(0,100).all():
        raise ValueError('Unexpected pleasure scale')
    if (f.id.nunique(),len(f))!=(ref['counts']['people'],ref['counts']['rows']):
        raise ValueError('Original diary denominator changed')
    return f


def slopes(X,y,unit,day,split):
    # Centre within each person and parity. The shared model has a separate
    # column for each nonreference response level, the personal model does not.
    person=pd.factorize(unit,sort=True)[0]
    n=person.max()+1
    h=np.asarray(day,int)%2
    cell=person*2+h
    def within(a):
        matrix=pd.DataFrame(a)
        return (matrix-matrix.groupby(cell).transform('mean')).to_numpy()
    z=within(X)
    scale=np.linalg.norm(z,axis=0)/np.sqrt(len(z)-2*n)
    z=z/np.where(scale==0,1,scale)
    response=within(y).ravel()
    dummy=pd.get_dummies(pd.DataFrame(X).astype('category'),drop_first=True,dtype=float)
    design=within(dummy.to_numpy())
    coeff=np.stack([np.linalg.lstsq(design[h==side],response[h==side],rcond=None)[0]
                    for side in range(2)])
    forecast=design@coeff.T
    fitted=forecast[np.arange(len(h)),h]
    other=response-forecast[np.arange(len(h)),1-h]
    residue=response-fitted
    groups=np.split(np.argsort(cell,kind='stable'),np.cumsum(np.bincount(cell))[:-1])
    d=np.zeros((2*n,z.shape[1]))
    for side in range(2):
        terms=[]
        for ix in groups[side::2]:
            a=z[ix]
            b=residue[ix]
            df=len(ix)-1
            if split:
                f=fitted[ix]
                if f@f>1e-12:
                    v=f/np.linalg.norm(f)
                    a=a-np.outer(v,v@a)
                    b=b-v*(v@b)
                    df-=1
            terms.append((a.T@a,a.T@b,b@b,df))
        gram,rhs,sse,df=map(np.asarray,zip(*terms))
        tr=np.trace(gram,axis1=1,axis2=2).sum()
        moments=[[df.sum(),tr],[tr,np.square(gram).sum()]]
        try:
            noise,signal=np.linalg.solve(moments,[sse.sum(),np.square(rhs).sum()])
        except np.linalg.LinAlgError:
            continue
        if min(noise,signal)>0:
            system=gram+(noise/signal)*np.eye(z.shape[1])
            d[side::2]=np.linalg.solve(system,rhs[...,None])[...,0]
    if split:
        direction=np.linalg.lstsq(z,response,rcond=None)[0]
        if direction@direction>0:
            direction/=np.linalg.norm(direction)
            d-=np.outer(d@direction,direction)
        return d[::2],d[1::2]
    adjustment=(z*d[cell^1]).sum(axis=1)
    return np.bincount(person,other**2),np.bincount(person,(other-adjustment)**2)


def compare(a,b,split):
    if not split:
        return 1-b.sum()/a.sum() if a.sum()>0 else 0.
    x=a-a.mean(axis=0)
    y=b-b.mean(axis=0)
    norm=np.linalg.norm(x)*np.linalg.norm(y)
    return (x*y).sum()/norm if norm else 0.


def binary(values):
    levels=np.unique(values)
    if len(levels)<2:
        return None
    cut=min(levels[1:],key=lambda c:abs((values>=c).mean()-.5))
    above=values>=cut
    return above.astype(float) if .02<above.mean()<.98 else None


def logistic(a,y):
    if y.min()==y.max():
        return np.zeros(a.shape[1])
    penalty=np.eye(a.shape[1])
    penalty[0,0]=0
    def equations(b):
        p=expit(a@b)
        score=a.T@(p-y)+penalty@b
        jac=a.T@(a*(p*(1-p))[:,None])+penalty
        return score,jac
    fit=root(equations,np.zeros(a.shape[1]),jac=True,method='lm')
    if not fit.success or np.max(np.abs(fit.fun))>1e-6:
        raise ValueError('Logistic score did not converge')
    return fit.x


def excess(tables):
    held=[]
    for j,m in enumerate(tables):
        training=np.delete(tables,j,axis=0).mean(axis=0)
        left,_,right=np.linalg.svd(training,full_matrices=False)
        held.append(np.diag(left.T@m@right.T))
    held=np.asarray(held)
    def share(a):
        return a[:,2:].sum()/a.sum() if a.sum()>0 else 0.
    n=len(held)
    loo=np.array([share(np.delete(held,j,axis=0)) for j in range(n)])
    radius=t.ppf(.975,n-1)*np.sqrt(n-1)*loo.std()
    return share(held),[share(held)-radius,share(held)+radius]


def ranked(X,Y,unit):
    ids=pd.factorize(unit,sort=True)[0]
    order=np.random.default_rng([0,0]).permutation(ids.max()+1)
    folds=np.argsort(order)[ids]%10
    z=(X-X.mean(axis=0))/np.where(X.std(axis=0)>0,X.std(axis=0),1)
    averages=pd.DataFrame(z).groupby(ids).transform('mean').to_numpy()
    a=np.column_stack([np.ones(len(ids)),z,averages])
    cuts=[binary(y) for y in Y.T]
    if any(y is None for y in cuts):
        raise ValueError('Unsupported registered feeling')
    tables=[]
    for j in range(10):
        use=folds==j
        m=np.column_stack([logistic(a[use],y[use])[1:1+X.shape[1]] for y in cuts])
        tables.append(m)
    tables=np.stack(tables)
    spread=np.sqrt(tables.var(axis=0,ddof=1).mean(axis=0))
    return excess(tables/np.where(spread>0,spread,1))


def divided(frame,rank,leg,half):
    if leg=='halves':
        side=frame.id.map(half)
        return [frame.loc[side.eq(k)] for k in (0,1)]
    if leg!='early':
        raise ValueError('Unknown diary split')
    g=frame.groupby('id').day
    late=g.rank(method='dense')>(g.transform('nunique')+1)//2
    pieces=[eligible(frame.loc[late.eq(k)],rank) for k in (False,True)]
    common=set(pieces[0].id)&set(pieces[1].id)
    return [p.loc[p.id.isin(common)] for p in pieces]


def split_summary(bound,u,d,f):
    from .week12_hard import half
    key,leg,fit,ref,_,_,_=bound
    rank=key.startswith('T91-')
    split=key.endswith('c1')
    people=leg=='halves'
    q=[dict(label='Filed estimate',val=ref['estimate'],iv=ref['interval'],
            n=f.id.nunique(),obs=len(f),unit='diarists')]
    labels=['Person half zero','Person half one'] if people else ['Earlier days','Later days']
    pieces=divided(f,rank,leg,half)
    for label,p in zip(labels,pieces,strict=True):
        if p.id.nunique()<(10 if rank else 2):
            raise ValueError('Insufficient people to fit a half')
        a=p[ref['features']].to_numpy(float)
        b=p[ref['outcomes']].to_numpy(float)
        if rank:
            value=ranked(a,b,p.id)[0]
        else:
            first,second=slopes(a,b[:,0],p.id,p.day,split)
            value=compare(first,second,split)
        if not np.isfinite(value):
            raise ValueError('Undefined half')
        q.append(dict(label=label,val=value,n=p.id.nunique(),obs=len(p),unit='diarists'))
    same=all(np.sign(z['val'])==np.sign(ref['estimate']) for z in q[1:])
    basis=('Assign people by the low bit of the first SHA-256 byte of their source key.' if people else
           'Split each person’s distinct observed days in order, giving an odd middle day to the earlier part. Reapply the original observation floors in each part and retain people eligible in both.')
    method=('Refit the share beyond two feature patterns with ten person folds and ridge logistic score equations.' if rank else
            'Refit the correlation of personal weights orthogonal to the common direction across odd and even days.' if split else
            'Refit the share of common squared error removed by personal weights from the other day parity.')
    code=key[-4:] if rank else key.split('-')[1]
    floor='Six complete reports per person.' if rank else 'At least three reports per person on each side of both the parity and calendar partitions.'
    summary(d,u,source=fit['source']+'.',sample='Complete interactions in diary '+code+'. '+floor,
            method=method,basis=basis+' Compare signs only. No size threshold applies.',
            decision='sign kept' if same else 'sign changed',quantities=q,
            limit='These are subsets of the original diary. Splitting the observations cannot establish independent replication.')


def fixture():
    toy=pd.DataFrame(dict(id=['a']*8+['b']*8,day=list(range(1,9))+[1,3,5,7]*2))
    assert eligible(toy,False).id.unique().tolist()==['a']
    assert len(eligible(toy,True))==16
    cal=pd.DataFrame(dict(id=['a']*25+['b']*9,day=list(range(1,26))+list(range(1,10))))
    for rank in (True,False):
        left,right=divided(cal,rank,'early',None)
        assert (len(left),len(right))==(13,12) and left.day.max()<right.day.min()
        x,y=divided(cal,rank,'halves',lambda k:int(k=='a'))
        assert len(x)==9 and len(y)==25 and set(x.id).isdisjoint(y.id)
    ids=np.repeat(np.arange(36),48)
    day=np.tile(np.arange(48),36)
    rng=np.random.default_rng(523)
    X=rng.integers(1,5,(len(ids),3)).astype(float)
    y=X[:,0]*3+(X[:,1]-X[:,2])*(ids%2*2-1)*5+rng.normal(size=len(ids))
    for split in (True,False):
        a,b=slopes(X,y,ids,day,split)
        assert compare(a,b,split)>.7
    assert compare(a,a*0,False)==1 and compare(b*0,a,True)==0
    assert negative_check()
    assert binary(np.ones(6)) is None
    assert binary(np.array([1,1,2,2,3])).sum()==3
    assert logistic(np.c_[np.ones(4),[-2,-1,1,2]],np.array([0,0,1,1]))[1]>0
    for last in (0.,1.):
        point,iv=excess(np.tile(np.diag([4.,2.,last]),(10,1,1)))
        assert np.isclose(point,last/(6+last)) and np.allclose(iv,point)
    return dict(rosters=True,planted_weights=True,zero_signal=True,rank_two_and_three=True,
                complete_people=True,ordered_days=True)


def negative_check():
    a=np.arange(6.).reshape(3,2)
    return np.isclose(compare(a,-a,True),-1) and compare(a,2*a,False)<0


def run(bound,u,d,classify):
    key,_,fit,ref,pins,_,_=bound
    rank=key.startswith('T91-')
    code=key[-4:] if rank else key.split('-')[1]
    path,=[p for p in pins if p.name==code+'_ryvkina_ts.tsv']
    f=ratings(path,ref,rank)
    if bound[1]!='replay':
        return split_summary(bound,u,d,f)
    x=f[ref['features']].to_numpy(float)
    y=f[ref['outcomes']].to_numpy(float)
    if rank:
        point,interval=ranked(x,y,f.id)
        method=('Dichotomize each feeling at the closest balanced cut. Fit ridge logistic models within ten disjoint person folds with person means as controls. Estimate the share beyond two patterns on each held-out fold using directions learned in the other nine.')
        basis='Random folds allow 0.005 absolute error. The 95% interval uses the leave-one-fold-out jackknife.'
    else:
        split=key.endswith('c1')
        a,b=slopes(x,y[:,0],f.id,f.day,split)
        point=compare(a,b,split)
        rng=np.random.default_rng(451218)
        draws=[]
        for _ in range(2000):
            idx=rng.integers(0,len(a),len(a))
            draws.append(compare(a[idx],b[idx],split))
        interval=np.quantile(draws,[.025,.975])
        method=('Fit common response levels and personal slope departures separately on odd and even days. '+
                ('Remove the common fitted response before estimating departures and compare the remaining weights perpendicular to the pooled slope.' if split else
                 'Use personal departures trained on the other parity to calculate the reduction in squared error relative to common predictions.'))
        basis='Compare to three decimals. The 95% interval resamples whole people 2,000 times with fitted weights fixed.'
    sizes=dict(n=int(f.id.nunique()),obs=len(f),unit='diarists')
    summary(d,u,source=fit['source']+'.',sample='Complete interactions in diary '+code+
            (', at least six per person.' if rank else ', at least three per person in both halves of both day partitions.'),
            method=method,decision='reproduces' if classify(point,ref['estimate'],rank) else 'differs',
            basis=basis,limit='The same people rated the interaction and their feelings at one prompt. The replay checks the computation on that source.',
            quantities=[dict(label='Filed estimate',val=ref['estimate'],iv=ref['interval'],**sizes),
                        dict(label='Independent replay',val=point,iv=interval,**sizes)])
