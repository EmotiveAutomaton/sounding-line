"""Stage 15 Week 20, amendments MX through NC.
DESIGN CHECK (2026-12-29)
Lessons read: LESSONS §§2, 3, 4 and 5, CONTROLS §6.
Under the null, leakage inflates calls. Under a planted alternative missing
support and reversed keys suppress recovery. Refuse mismatched provenance,
unsafe atoms and unverified clocks. Hold a failed arm, keep its siblings.
A qualified control only admits its own next step, never a release.
"""
from .week20_gate import DEF,admissible,completed,controls,LOCAL,DESIGN,need,read,tick,sha,freeze
from .week20_source import history
import hashlib
import numpy as np
from scipy.stats import t as student
FILES=DEF+['week20_controls.py']
def rng(*args):
    seed=hashlib.sha256(('W20/20261229/'+'/'.join(map(str,args))).encode()).digest()[:16]
    return np.random.default_rng(int.from_bytes(seed,'little'))
def compare(x,bar=0):
    a=np.array(x,dtype=float)
    need(a.ndim==1 and len(a)>=11 and np.isfinite(a).all(),'No eligible variance')
    sd=a.std(ddof=1)
    if sd<1.e-12:return False
    return bool(a.mean()>bar and a.mean()*np.sqrt(len(a))/sd>student.ppf(.975,len(a)-1))
def decision(counts,n,power,worlds=1):
    c=np.asarray(counts)
    need(n in (200,1000,2000) and len(c)==2+3*worlds and ((c>=0)&(c<=n)).all(),'Bank coverage')
    v=c[2:].reshape(worlds,3)
    sensitive=np.all(v[:,1]*200>=power*n) if power!=190 else np.all(v*200>=power*n)
    return dict(null_1=bool(c[0]*20<=n),null_2=bool(c[1]*20<=n),joint=bool(c[:2].sum()*100<=9*n),
                monotonic=bool((np.diff(v,axis=1)>=0).all()),recovery=bool(sensitive))
def fixture():
    return (controls() and all(decision([10,8,1,180,181],200,180).values())
            and not all(decision([10,9,1,180,181],200,180).values())
            and not all(decision([0,0,189,192,196],200,190).values())
            and not all(decision([0,0,175,192,190],200,180).values())
            and not compare(np.arange(-10,11)) and compare(np.arange(1,22)))
def bank(d,k,model,power,doses,worlds=1,start=None,check=None):
    # Fixed, index-specific seeds permit validated continuation with no new draws.
    n=200 if not start else 2000
    rows=[]; gates={};prior=[]
    if start:
        p=completed(start)
        need(p['eligible'] and p['source']==k and p['panels']==200 and p['grid']==list(doses),'Parent')
        prior=p['chunks']
    for a in range(0,n,10):
        name=f'{a:04}.json'
        if a<len(prior)*10:
            old=LOCAL/start/'work'/name
            need(sha(old)==prior[a//10],'Prefix')
            values=read(old)
        else:
            values=[]
            for j in range(a,a+10):
                y=np.asarray(model(j))
                need(y.shape==(2+3*worlds,) and np.isin(y,[0,1]).all(),'Nonbinary')
                values.append(y.astype(int).tolist())
        need(len(values)==10,'Shard')
        freeze(d/'work'/name,values)
        rows.extend(values)
        if len(rows) in (200,1000,2000):
            gates[len(rows)]=decision(np.sum(rows,axis=0),len(rows),power,worlds)
        tick(d,k+' synthetic panels',len(rows))
    if check:gates[n].update(check())
    return dict(source=k,panels=n,grid=list(doses),counts=np.sum(rows,axis=0).tolist(),gates=gates,
                chunks=[sha(d/'work'/f'{i:04}.json')for i in range(0,n,10)],
                eligible=all(all(g.values())for g in gates.values()),human_fold=False,release=False)
