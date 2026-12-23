"""Panel driver. An arm can fail a calibration while its execution remains valid.
DESIGN CHECK (2026-12-22)
Lessons read: LESSONS sections 3 to 5 and CONTROLS section 1.
Gates, null/alternative/direction: under the null and under the alternative
require complete records and intact clusters. Failure in either direction
can create a false positive by leakage or a false negative by mispairing.
Verdict bands per arm, exhaustive: withhold unsupported or ambiguous fields,
quarantine failed checks, otherwise test recovery and null limits separately.
"""
import hashlib, math, time
from pathlib import Path
import numpy as np
import psutil
from runners.stage14.common import read,freeze,atomic,now
from .week15 import require,digest


def stream(u,arm,n):
    token=f'W16|0|{u}|{arm}|{n}'.encode()
    return np.random.default_rng(int.from_bytes(hashlib.sha256(token).digest()[:16],'little'))


def paired(x,groups,rng,denom=None):
    x=np.asarray(x,float)
    _,codes=np.unique(groups,return_inverse=True)
    value=np.bincount(codes,weights=x)
    size=np.bincount(codes,weights=denom)
    m=len(value)
    require(m>1 and np.isfinite(x).all() and size.sum()>0,'Invalid paired support')
    res=[]
    for _ in range(20):
        k=rng.integers(m,size=(100,m))
        res.extend(value[k].sum(axis=1)/size[k].sum(axis=1))
    lo,hi=np.quantile(res,[.025,.975])
    return dict(point=float(value.sum()/size.sum()),lo=float(lo),hi=float(hi),
                tail=(1+int(np.count_nonzero(np.asarray(res)<=0)))/2001)


def summarize(rows,nulls,doses,threshold,sensitivity):
    require(len(rows) in (200,1000),'Incomplete panel set')
    n=len(rows)
    counts=[]
    for name in list(nulls)+list(doses):
        calls=sum(int(z[name]['call']) for z in rows)
        means=float(np.mean([z[name]['point'] for z in rows]))
        require(math.isfinite(means),'Nonfinite response')
        counts.append(dict(arm=name,calls=calls,panels=n,mean=means,
                           limit=threshold[name]*n//200 if name in nulls else None))
    detected=[v['calls'] for v in counts if v['arm'] in doses]
    passed=all(v['calls']<=v['limit'] for v in counts if v['arm'] in nulls)
    if sensitivity is not None:
        passed=passed and detected==sorted(detected) and detected[sensitivity]>=n*4//5
    first=next((v['arm'] for v in counts if v['arm'] in doses and v['calls']>=n*4//5),None)
    return dict(sample=n,rows=counts,qualified=bool(passed),first_recovered=first)


def run(u,d,token,replay,op):
    labels=list(op.NULLS)+list(op.DOSES)
    require(len(labels)==len(set(labels)),'Duplicate arm')
    if not replay:
        start=time.process_time()
        context=op.prepare()
        preparation=time.process_time()-start
    proc=psutil.Process()
    rows=[]
    probes=[]
    for i in range(-3,200):
        path=d/f'cell-{i:04d}.json'
        if not replay:
            a,b=time.process_time(),time.perf_counter()
            data=op.panel(i,context)
            rec=dict(i=i,token=token,result=data,checksum=digest(data),wall=time.perf_counter()-b,
                     cpu=time.process_time()-a,rss=proc.memory_info().rss)
            freeze(path,rec)
        rec=read(path)
        data=rec['result']
        require(rec['i']==i and rec['token']==token and digest(data)==rec['checksum'] and
                set(data)==set(labels) and all(type(t['call'])==bool and math.isfinite(t['point'])
                                               for t in data.values()),'Panel mismatch')
        if i<0:
            probes.append(rec['cpu'])
        else:
            rows.append(data)
        if not replay and (i==-1 or i%10==9):
            projected=max(sum(probes[1:])/2,1e-6)
            atomic(d/'PILOT.json',dict(at=now(),measured_panels=i+1,timing=probes,
                cpu_per_panel=projected,cpu_forecast=200*projected,preparation_cpu=preparation,
                diagnostic='Investigate run time' if i>0 and rec['cpu']>10*projected else None))
    summary=summarize(rows,op.NULLS,op.DOSES,op.NULLS,op.SENSITIVITY)
    return dict(**summary,limit=op.LIMIT,method=op.METHOD,question=op.QUESTION)


def observed(point,flag):
    return dict(point=float(point),call=bool(flag))


def fixture():
    group=paired([1.,-1.,3.],[0,0,1],stream('fixture','unit',0))
    require(group['point']==1 and group['lo']==0 and group['hi']==3,'Whole-unit draws')
    for count in (10,11):
        rows=[{'null':observed(0,i<count),'a':observed(.2,i<160)} for i in range(200)]
        require(summarize(rows,['null'],['a'],{'null':10},0)['qualified']==(count<=10),'Gate boundary')
    return dict(tails=2000,boundary_10=True,boundary_11=False)
