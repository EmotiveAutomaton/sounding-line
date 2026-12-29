"""Week 19, MB–MG. Design check dated 28 December 2026.
Lessons 2, 3 and 5 and Controls 6. Leakage inflates null calls and noise hides
plants. Test constructed rivals and recoveries independently. Fail closed on
source drift, a missing condition or disagreement. No partial release.
"""
import hashlib
import numpy as np

def require(ok,msg):
    if not ok: raise ValueError(msg)

def rng(*labels):
    return np.random.default_rng(int.from_bytes(hashlib.sha256(
        ('W19-v1/'+'/'.join(map(str,labels))).encode()).digest()[:16],'big'))

def test(x):
    x=np.asarray(x,float)
    require(x.ndim==1 and np.all(np.isfinite(x)) and len(x)>=11,'Cluster vector')
    s=x.std(ddof=1)
    return 0. if s<1e-12 else float(x.mean()*np.sqrt(len(x))/s)

def summarize(records,spec,start=0,end=200):
    require(sorted(records)==list(range(start,end)), 'Incomplete bank')
    a=np.array([records[i] for i in range(start,end)])
    require(a.shape==(end-start,2+len(spec['doses'])) and np.isfinite(a).all(),'Panel width')
    counts=(a>1.959963984540054).sum(axis=0).tolist()
    n1,n2,*powers=counts
    ratio=(end-start)/200
    k=spec['doses'].index(spec['gate_dose'])
    gate=bool(n1<=10*ratio and n2<=10*ratio and n1+n2<=18*ratio and powers==sorted(powers)
              and powers[k]>=spec['recovery']*ratio)
    return dict(pass_gate=gate,counts=counts,doses=spec['doses'],panels=end-start)

def folds(n,arm):
    p=rng(arm,'fold').permutation(n)
    return p%5
