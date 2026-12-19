"""Person-first paired reductions. Exchange only a specified increment, never the rival."""
import numpy as np
from scipy.special import expit,logit
from .week13 import rng, require,seed
from scipy.stats import binomtest

def folds(ids,source):
    groups,ix=np.unique(ids,return_inverse=True)
    shuffled=rng(source,'master',0).permutation(len(groups))%5
    return shuffled[ix]

def means(x,ids):
    _,i=np.unique(ids,return_inverse=True)
    return np.bincount(i,weights=x)/np.bincount(i)

def interval(vals,key):
    g=rng(key,'aggregate bootstrap')
    vals=np.asarray(vals)
    draws=np.concatenate([vals[g.integers(len(vals),size=(50,len(vals)))].mean(1) for i in range(40)])
    return np.quantile(draws,[.025,.975]).tolist()

def estimate(delta,p,task,key,rows,ivs,sizes):
    vals=means(delta,p)
    rows.append([key,float(vals.mean()),'nats per decision'])
    ivs[key]=interval(vals,key)
    sizes[key]=len(vals)
    for h in range(2):
        part=vals[rng(key,'half').permutation(len(vals))[h::2]]
        rows.append([key+f' half {h+1}',float(part.mean()),'nats per decision'])
        sizes[rows[-1][0]]=len(part)
    alt=means(delta,task)
    rows.append([key+' task check',float(alt.mean()),'nats per decision'])
    ivs[rows[-1][0]]=interval(alt,key+' task')
    sizes[rows[-1][0]]=len(alt)

def guard(values,key,rows,ivs):
    # One row per exchange and one column per held participant.
    values=np.asarray(values)
    require(values.ndim==2 and len(values)==200 and np.isfinite(values).all(),'Exchange shape')
    n=values.shape[1]
    avg=values.mean(1)
    passes=int(np.sum((avg>.005)&(avg>1.96*values.std(1,ddof=1)/np.sqrt(n))))
    rows.append([key+' control passes',passes,'of 200 exchanges'])
    label=key+' control pass rate'
    rows.append([label,passes/200,'fraction'])
    ivs[label]=list(binomtest(passes,200).proportion_ci())
    return passes

def validate():
    v=np.array([1.,1.,1.,-1.])
    require(np.allclose(means(v,np.array([0,0,0,1])),[1,-1]),'Row weighting')
    require(interval([2.,2.],'fixed')==[2.,2.],'Paired resampling')
    require(guard(np.zeros((200,4)),'null',[],{})==0,'Null exposed')
    require(guard(np.ones((200,4)),'plant',[],{})==200,'Plant lost')
    return dict(bootstrap=2000,unit='person',exchanges=200,null_and_plant=True)
