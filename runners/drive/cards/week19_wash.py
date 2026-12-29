"""Week 19, MB–MG. Design check dated 28 December 2026.
Lessons 2, 3 and 5 and Controls 6. Leakage inflates null calls and noise hides
plants. Test constructed rivals and recoveries independently. Fail closed on
source drift, a missing condition or disagreement. No partial release.
"""
import hashlib
import numpy as np


SHAPE={'c1':(19,73840),'c1b':(78,54442),'urai':(27,67175)}
DOSES=(.25,.30,.40)

def check(ok,why):
    if not ok:raise ValueError(why)

def stream(*args):
    data=('W19-WASH-r1/'+'/'.join(map(str,args))).encode()
    return np.random.default_rng(int(hashlib.sha256(data).hexdigest()[:24],16))

def project(x,y,mode='qr'):
    if mode=='qr':
        a=x.astype(float).copy()
        q=[]
        piv=[]
        for j in range(a.shape[1]):
            norms=np.einsum('ij,ij->j',a,a)
            p=norms.argmax()
            mag=np.sqrt(norms[p])
            if mag<1.e-10*(piv[0] if piv else 1.):break
            piv.append(mag)
            v=a[:,p]/mag
            q.append(v)
            # Two modified Gram-Schmidt passes at the largest residual column.
            for _ in (0,1):a-=v[:,None]*(v@a)[None,:]
        u=np.column_stack(q)
        size=np.asarray(piv)
    else:
        u,size,_=np.linalg.svd(x,full_matrices=False)
    q=u[:,size>size.max()*1.e-10]
    return y-q@(q.T@y)

def interval(vector,seed):
    n=len(vector)
    check(n>=11 and np.isfinite(vector).all(),'Nonfinite or incomplete groups')
    mean=float(vector.mean())
    se=vector.std(ddof=1)/np.sqrt(n)
    check(se>1.e-12,'Flat input')
    samples=vector[seed.integers(n,size=(2000,n))]
    scales=samples.std(axis=1,ddof=1)/np.sqrt(n)
    check(scales.min()>1.e-12,'Degenerate studentization')
    t=(samples.mean(axis=1)-mean)/scales
    high,low=np.quantile(t,[.975,.025])
    return mean, float(mean-se*high),float(mean-se*low)

def estimate(src,m,method='qr'):
    # Columns are event order, baseline, gain, RT, design, prior, response.
    t,base,gain,rt,design,prior,response=m.T
    x=np.column_stack([np.ones(len(t)-2),t[2:],t[2:]**2,base[1:-1],base[:-2],rt[2:]])
    if src=='c1':
        # Design is the within-visit response mapping. The drug contrast
        # is formed across visits, after adjustment within each one.
        x=np.column_stack([x,design[2:],prior[2:],gain[2:]])
        term=base[2:]*prior[2:]
    else:
        x=np.column_stack([x,design[2:],prior[2:],gain[2:]])
        term=base[2:]*gain[2:]
    x=np.column_stack([x,base[2:]])
    a,b=project(x,np.column_stack([term,response[2:]]),method).T
    check(a@a>1.e-10,'Slope not identified')
    return a@b/(a@a)

def fixture():
    r=stream('fixture')
    x=r.normal(size=(96,7))
    x[:,5]=x[:,2]
    y=r.normal(size=(96,3))
    check(np.max(abs(project(x,y)-project(x,y,'svd')))<1.e-9,'Repeated nuisance')
    for src in SHAPE:
        m=r.normal(size=(200,7))
        m[:,0]=np.linspace(-1.,1.,len(m))
        m[:,6]=m[:,0]+.7*m[:,1]*m[:,5 if src=='c1' else 2]
        check(max(abs(estimate(src,m,k)-.7)for k in ('qr','svd'))<1.e-9,'Known coefficient')
    v=np.linspace(-1,1,19)
    mu,lo,hi=interval(v,r)
    check(lo<mu<hi,'Interval ordering')
    return True

def trial(src,n,visit,order,r):
    t=np.linspace(-1,1,n)
    time=np.arange(240)
    kernel=(.88**(time+1)-.50**(time+1))/.38
    base=np.convolve(r.normal(size=n+240),kernel,mode='valid')[1:]/np.linalg.norm(kernel)
    prior=r.choice(np.array([-1.,1.]),size=n)
    rt=np.exp(.22*r.normal(size=n)+.14*base+.08*t)
    base+=.20*t+.08*visit
    design=r.choice(np.array([-1.,1.]),size=n) if src=='c1' else r.normal(size=n)
    phase=.3*design+.25*rt+r.normal(size=n)
    y=.3*t+.2*t*t+.25*base+.2*rt+.4*prior+.25*phase+.2*design+r.normal(size=n)
    return np.column_stack([t,base,phase,rt,design,prior,y])

def one(src,i,world):
    n,events=SHAPE[src]
    visits=2 if src=='c1' else 1
    r=stream(src,i,world)
    all_est=[]
    for u in range(n):
        effects=[]
        for visit in range(visits):
            order=(u+i)%2
            cell=u*visits+visit
            length=events//(n*visits)+int(cell < events%(n*visits))
            mat=trial(src,length,visit,order,r)
            if world=='shift':
                mat[:,1:3]=np.roll(mat[:,1:3],int(r.integers(5,length-4)),axis=0)
            val=estimate(src,mat)
            if i==0:
                check(abs(val-estimate(src,mat,'svd'))<1.e-8,'Projection disagreement')
            doses=(0.,) if world!='plant' else DOSES
            job=[]
            for dose in doses:
                if dose==0:job.append(val);continue
                copy=mat.copy()
                if src=='c1':
                    on=float(visit==order)
                    copy[:,6]-=dose*on*mat[:,1]*mat[:,5]
                else:copy[:,6]-=dose*mat[:,1]*mat[:,2]
                job.append(estimate(src,copy))
            effects.append(job)
        delta=np.array(effects[order])-np.array(effects[1-order]) if visits==2 else np.array(effects[0])
        all_est.append(-delta)
    values=np.asarray(all_est)
    out=[]
    for v in values.T:
        mean,lo,hi=interval(v,stream(src,i,world,'studentize'))
        out.append(int(lo>0 or (world!='plant' and hi<0)))
    return out

def run(src,record):
    check(src in SHAPE and fixture(),'WASH assignment')
    rows=[]
    for i in range(200):
        rows.append([v for mode in ('practice','shift','plant') for v in one(src,i,mode)])
        if i%5==4:record({'completed':i+1})
    counts=np.array(rows).sum(axis=0).tolist()
    passed=max(counts[:2])<=10 and sum(counts[:2])<=18 and counts[2:]==sorted(counts[2:]) and counts[3]>=180
    return dict(synthetic_only=True,release=False,shape=SHAPE[src],doses=DOSES,draws=2000,stats=rows,counts=counts,passed=passed)
