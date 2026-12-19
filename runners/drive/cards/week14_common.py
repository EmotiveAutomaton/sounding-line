"""Shared Week 14 observation envelope and person-level panel intervals."""
from dataclasses import dataclass
from .week14 import rng,require

@dataclass(frozen=True)
class Event:
    source:str
    person:int
    session:int
    index:int
    options:tuple
    cutoff:float
    prefix:tuple
    availability:tuple
    target:float
    end:float
    group:int

def interval(v,key):
    import numpy as np
    v=np.asarray(v,float)
    require(len(v)>1 and np.isfinite(v).all(),'No independent panel')
    gen=rng('panel',key)
    a=np.concatenate([gen.choice(v,(100,len(v))).mean(1) for _ in range(20)])
    return list(map(float,np.quantile(a,[.025,.975])))

def means(y,p):
    import numpy as np
    _,i=np.unique(p,return_inverse=True)
    return np.bincount(i,weights=y)/np.bincount(i)
