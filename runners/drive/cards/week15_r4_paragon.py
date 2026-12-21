"""R4 independent reconstruction from a pinned source.
DESIGN CHECK (2026-12-21)
Lessons read: LESSONS sections 2, 3, 5 and CONTROLS section 1.
Gates, null/alternative/direction: under the null, misordered records
can mimic a difference. Under the alternative, fixed masks, support,
sign and three decimals survive an independent implementation.
The failure direction of reusing predictions is false agreement.
Verdict bands per arm, exhaustive: quarantine a discrepancy, stop on
missing inputs, otherwise verify the technical comparison only.
"""

from .week15_r4_common import ROOT,RAW,FOLDER,read,check,gen,interval,compare,sources
import numpy as np
import pandas as pd
from pathlib import Path
from scipy.special import ndtri,softmax
from scipy.optimize import linear_sum_assignment
from scipy.linalg import solve

SIZES=(1,2,3,4,5,6,8,10,12)
CUES=['status_'+n for n in 'respected criticised sidelined ignored upstaged'.split()]
ITEMS=['int_'+n for n in 'proud success superior angry envious resentful ashamed insecure enthusiastic relaxed anxious sad'.split()]
B=np.array([[float((k>>i)&1) for i in range(5)] for k in range(32)])
X=np.column_stack((np.ones(32),B,*[B[:,i]*B[:,j] for i,j in zip(*np.tril_indices(5,-1))]))
HASHES={'0056':'a6c81ae529cb1aaa8022a67c916f271ac4e510ec426b3f113657e7bebecf3d26','0057':'fcd123f3725e977b008102fdcc30d16ac10e1ed4c7c294936e7ede6f3d059d3f'}

def raw(key):
    root=RAW.parents[2].parent/'.agent-state/drive-20261221/week15'
    r=read(RAW/'BIND/RESERVATION.json')
    import hashlib
    review=root/'reviews'/r['review']['review']
    check(hashlib.sha256(review.read_bytes()).hexdigest()==r['review']['hash'],'Changed bind')
    paths=read(review)['pins']
    f,=[Path(p) for p,h in paths.items() if h==HASHES[key] and Path(p).name==key+'_ryvkina_ts.tsv']
    return f

def inputs(u):
    key=u[-4:]
    return {**sources(u,__file__),raw(key):HASHES[key], FOLDER/'REPLAY_GEOMETRY.md':None}

def sample(key):
    data=pd.read_csv(raw(key),usecols=['id','day','beep','interaction',*CUES,*ITEMS],sep='\t',low_memory=False,dtype={'id':'str'})
    data=data.loc[data.id.notna()&data.interaction.eq(1)&data.day.mod(1).eq(0)].sort_values(['id','day','beep'])
    m=len(data)
    data=data.dropna(subset=CUES+ITEMS)
    data=data.loc[data.id.map(data.id.value_counts())>=6]
    check(data[CUES+ITEMS].isin([1,2,3,4,5,6]).all().all(),'Scale')
    labels,owner=np.unique(data.id.to_numpy(),return_inverse=True)
    check((len(data),len(labels))=={'0056':(17969,296),'0057':(37997,1429)}[key],'Roster')
    cell=(data[CUES].to_numpy()>=4)@np.array([1,2,4,8,16])
    return cell,data[ITEMS].to_numpy(int)-1,owner,m

def average(x,group):
    return np.bincount(group,weights=x)/np.bincount(group)

def loss(curve,cell,y):
    probs=np.maximum.accumulate(curve.reshape(-1,12,5).clip(0.,1.),axis=2)
    pmf=np.diff(np.pad(probs,((0,0),(0,0),(1,1)),constant_values=(0,1)),axis=2)
    return -np.log(.999*pmf[cell,np.arange(12)[:,None],y.T]+.001/6).mean(0)

def smooth(x,mass,grid):
    normal=x.T@(mass[:,None]*x)+np.diag([0]+[1]*(x.shape[1]-1))
    return grid@solve(normal,x.T*mass,assume_a='pos')

def partition(c,y,z,p,idx,stamp):
    pool=np.unique(p[idx])
    hold=gen(stamp,'develop').permutation(pool)[::5]
    dev=idx&np.isin(p,hold)
    learn=idx&~dev
    check(dev.any() and learn.any() and not np.intersect1d(p[dev],p[learn]).size,'Split')
    g=p[learn]
    w=1./np.bincount(g)[g]
    ids,ix=np.unique(c[learn],return_inverse=True)
    mass=np.bincount(ix,weights=w)
    total=np.zeros((len(ids),60))
    np.add.at(total,ix,z[learn]*w[:,None])
    baseline=total.sum(axis=0)/mass.sum()
    a=(total+5*baseline[None,:])/(mass[:,None]+5)
    return ids,a,mass,baseline,c[dev],y[dev],np.unique(p[dev],return_inverse=True)[1]

def project(x):
    ranked=-np.sort(-x,axis=1)
    levels=(np.cumsum(ranked,axis=1)-1)/np.arange(1,ranked.shape[1]+1)
    return np.clip(x-np.max(levels,axis=1)[:,None],0,None)

def train(method,a,mass,r,start):
    k=len(a)
    ids=start.choice(k,r,replace=False)
    h=a[ids].copy()
    q=start.random((k,r))
    q/=q.sum(axis=1)[:,None]
    v=np.eye(k)[ids]
    temp=max(.001,.25*a.var(0).sum())
    for j in range(35):
        if method in ['centers','mixture']:
            squared=np.square(h[None,:,:]-a[:,None,:]).sum(2)
            q=np.eye(r)[np.argmin(squared,axis=1)] if method=='centers' else softmax(-squared/temp,axis=1)
            w=q.T*mass
            weights=w.sum(axis=1)
            np.divide(w@a,weights[:,None],out=h,where=(weights>1e-10)[:,None])
        elif method=='factors':
            q*= (a@h.T)/(q@(h@h.T)+1.e-3)
            weighted=q.T*mass
            h*=(weighted@a)/((weighted@q)@h+1.e-8)
            sc=np.sqrt(np.sum(h*h,axis=1)).clip(min=1.e-8)
            q*=sc
            h/=sc[:,None]
        else:
            check(method=='simplex','Family')
            grad=(q@h-a)@h.T
            q=project(q-grad/((h*h).sum()+1.e-8))
            grad=((q.T*mass)@(q@h-a))@a.T
            length=(mass@(q*q)).sum()*(a*a).sum()
            v=project(v-grad/(1.e-8+length))
            h=v@a
    return q,h

def fit(data,stamp,method,refs=False):
    ids,a,mass,base,c,y,p=data
    mapping=smooth(X[ids],mass,X)
    if method=='ordinal':
        predicted=mapping@a
        delta=predicted-base
        _,values,axes=np.linalg.svd(np.sqrt(mass[:,None])*delta[ids],full_matrices=False)
        if refs:
            yield 'Direct',predicted,None,None
            for n in (1,2):
                coords=delta@axes[:n].T
                coords/=np.maximum(coords[ids].std(axis=0),1.e-4)
                design=np.c_[np.ones(32),coords,coords**2]
                if n==2:design=np.c_[design,coords.prod(1)]
                yield 'Quadratic '+str(n),smooth(design[ids],mass,design)@a,None,None
        for r in SIZES:
            if r>len(values) or values[r-1]<=1.e-9:continue
            weights=delta@axes[:r].T
            yield r,base+weights@axes[:r],weights,axes[:r]
        return
    for r in SIZES:
        if r>len(a):continue
        candidates=[]
        for j in range(1 if r==1 and method!='factors' else 3):
            q,profiles=train(method,a,mass,r,gen(stamp,method,r,j))
            if method=='factors':
                weights=(mapping@q).clip(min=0)
            else:
                weights=softmax(mapping@np.log(.001+q),axis=1)
                if method=='centers':weights=np.eye(r)[weights.argmax(1)]
            pred=weights@profiles
            risk=average(loss(pred,c,y),p).mean()
            candidates.append((risk,pred,weights,profiles))
        _,pred,weights,profiles=min(candidates,key=lambda v:v[0])
        yield r,pred,weights,profiles

def match(left,right):
    # The inner product of two outer products factors into two inner products.
    def prep(pair):
        q,h=pair
        if np.allclose(q.sum(axis=1),1.):h=h-h.mean(0)
        a=(q-q[0]).T
        norms=np.linalg.norm(a,axis=1)*np.linalg.norm(h,axis=1)
        a=a/np.maximum(norms,1e-9)[:,None]
        a[norms<1e-9]=0
        return a,h
    a,b=prep(left);c,d=prep(right)
    cos=((a@c.T)*(b@d.T)).clip(-1,1)
    return float(np.median(cos[linear_sum_assignment(cos,maximize=True)]))

def calculate(c,y,p,key,method,refs=False):
    z=(y[:,:,None]<np.arange(1,6)).reshape(len(c),60)
    person=gen('outer',key).permutation(len(np.unique(p)))[p]%5
    scenario=gen('situation-grid').permutation(32)[c]%5
    score={}
    seen=np.zeros(len(y),int)
    empty=0
    for f in range(25):
        i,j=divmod(f,5)
        hold=(person==i)&(scenario==j)
        if not hold.any():
            empty+=1
            continue
        seen[hold]+=1
        stamp=(key,i,j)
        data=partition(c,y,z,p,(person!=i)&(scenario!=j),stamp)
        default=loss(data[3],np.zeros(hold.sum(),int),y[hold])
        for r,pred,_,_ in fit(data,stamp,method,refs):
            score.setdefault(r,np.full(len(y),np.nan))[hold]=default-loss(pred,c[hold],y[hold])
    check((seen==1).all(),'Masks')
    stability={r:[] for r in SIZES}
    for i in range(100):
        side=gen('halves',key,i).permutation(p.max()+1)[p]%2
        both=[]
        for j in [0,1]:
            stamp=(key,'half',i,j)
            data=partition(c,y,z,p,side==j,stamp)
            both.append({r:(q,h) for r,_,q,h in fit(data,stamp,method)})
        for r in both[0].keys()&both[1].keys():
            stability[r].append(match(both[0][r],both[1][r]))
    return score,stability,empty

def fixture(u):
    z=np.c_[np.arange(10.),np.ones(10)]
    check(np.allclose(project(z).sum(1),1),'Projection')
    check(np.isclose(match((z,np.eye(2)),(z,np.eye(2))),.5),'Zero component')
    check(np.allclose(loss(np.tile(np.arange(1,6)/6,12),np.zeros(1,int),np.zeros((1,12),int)),np.log(6)),'Uniform loss')
    check(np.isclose(match((z**2,np.eye(2)),(z**2,np.eye(2))),.5),'Match')
    return dict(projection=True,uniform=True,rank=True)

def run(u,d):
    _,family,model,key=u.split('-')
    c,y,p,n=sample(key)
    scores,pairs,empty=calculate(c,y,p,key,model,True)
    counts={'Contributors':int(p.max()+1),'Complete forms':len(c),'Excluded forms':n-len(c),'Empty intersections':empty}
    estimates={}
    for r,v in scores.items():
        name='Size '+str(r) if isinstance(r,int) else r
        counts[name+' scored']=int(np.isfinite(v).sum())
        if np.isfinite(v).all():
            a=average(v,p)
            estimates[name+' gain']=(a.mean(),interval(a,(u[3:],name)),len(a))
    for r,values in pairs.items():
        label=f'Size {r} '
        counts[label+'paired fits']=len(values)
        if len(values)>=20:
            estimates[label+'median match']=(np.median(values),np.quantile(values,[.025,.975]),len(values))
    return compare(u,'OpenESM '+key+' on the registered five cues and twelve items.',
        'Reconstruct eligible forms, crossed masks and development people. Refit the size grid from the specified seeds. Use person draws for gain intervals and factorized cosine assignment on 100 split pairs for stability.',
        estimates,counts,'Nonconvex restart selection can amplify numerical differences.')
