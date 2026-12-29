"""Week 19, MB–MG. Design check dated 28 December 2026.
Lessons 2, 3 and 5 and Controls 6. Leakage inflates null calls and noise hides
plants. Test constructed rivals and recoveries independently. Fail closed on
source drift, a missing condition or disagreement. No partial release.
"""

"""Matched lag diagnostic on linked opportunities, without drawing a human outcome.
A perfect neutral match per opportunity is an intentionally favorable assumption.
A failure with such matches still blocks the test. No timing or control invented
by this diagnostic qualifies an arm for human evaluation.
"""
import numpy as np
from .week19_run import R,LOCAL,sha,read,need,freeze,atomic,now,verify
from .week19_kernel import summarize,rng
FILES=['week19_run.py','week19_bind.py','week19_kernel.py','week19_cal.py','week19_stack.py','week19_trade.py']
PEAK=2
HUMAN=False
PINS={'stack':'c142fe1207571c9be864c289fcaef803189bbf71c1c708fcbe77c4898104b1e4',
      'c4':'e5af51a61f5c3fff73d9d44b8010b69b6170b49660b562f26130b43594bd0680'}
def layout(tag,pin):
    d=LOCAL/tag
    verify(d)
    end=read(d/'BLOCK_DONE.json')
    need(sha(d/'BLOCK_DONE.json')==pin and end['review']==sha(d/'REVIEW.json') and end['result']==sha(d/'RESULT.json')
         and end['usage']==sha(d/'EXECUTE_JOB_USAGE.json') and not end['release'] and not end['human_fold']
         and not (d/'FAILED.json').exists() and sha(d/'STRUCTURE.json')==read(d/'RESULT.json')['structure'],'Control parent')
    return read(d/'STRUCTURE.json')
def review(args):
    src,=args
    s=layout('spill-layout-'+src,PINS[src])
    arm='SPILL-1-'+src
    need(('ordered_upper_bound' in s)==(src=='c4'),'Clock design')
    return dict(arm=arm,bind=PINS[src],bank=R['arms'][arm],
        method='Within cluster post and reverse lead paired controls. Simulate both lag and matched neutral response. Require strict lag gradient for recovery.',
        admission='Diagnostic only pending real exposure time and pair support')
def geometry(src,s):
    if src=='stack':
        a=np.array([x[1:7] for x in s['account_histogram']for _ in range(x[-1])if sum(x[1:7])])
        a=a[:,:3]+a[:,3:]
        g,k=np.nonzero(a)
        return s['universe'],np.repeat(g,a[g,k]),np.repeat(k,a[g,k])
    sizes=s['ordered_upper_bound']
    g=np.repeat(np.arange(len(sizes)),sizes)
    return len(sizes),g,None
def matched(n,g,k,y):
    # Zeros for the rest of the entire universe are included algebraically.
    weight=np.exp(-np.array([3.,10.,22.5])[k]/8)
    num=np.bincount(g,y*weight)
    den=np.bincount(g,weight*weight)
    v=num/np.maximum(den,1.e-15)
    total=v.sum()
    sd=np.sqrt(max(0.,(n*(v@v)-total**2)/(n-1)))
    return total/sd if sd else 0.
def panel(src,geo,j,doses):
    n,g,k=geo
    q=rng('spill',src,j)
    count=len(g)
    if k is None:k=q.integers(0,3,size=count)
    lag=q.uniform(np.array([1.,5.,15.])[k],np.array([5.,15.,30.])[k])
    need(set(k)=={0,1,2},'Lag-bin support')
    hour=q.uniform(0,24,(count,2))
    skill=q.normal(size=int(g.max())+1)[g,None]
    shock=q.normal(size=(count,2))
    pre=.65*shock+np.sqrt(1-.65**2)*q.normal(size=shock.shape)
    post=.65*shock+np.sqrt(1-.65**2)*q.normal(size=shock.shape)
    nowtime=2*np.pi*hour/24
    def pair(noise,offset):
        x=skill+.20*np.cos(nowtime+offset)+noise
        return x[:,0]-x[:,1]
    before=pair(pre,-.1)
    after=pair(post,2*np.pi*lag[:,None]/1440)
    stats=[abs(matched(n,g,k,x)) for x in (after,before)]
    for dose in doses:
        y=after+dose*np.exp(-lag/8)
        means=np.bincount(k,y)/np.bincount(k)
        stats.append(matched(n,g,k,y) if np.all(np.diff(means)<0) else 0.)
    return stats
def fixture():
    k=np.tile(np.arange(3),12)
    g=np.repeat(np.arange(12),3)
    a=matched(50,g,k,np.ones(36))
    return bool(a>0 and abs(a+matched(50,g,k,-np.ones(36)))<1e-10
                and matched(50,g,k,np.zeros(36))==0 and a<matched(14,g,k,np.ones(36)))
def execute(d,rec):
    src,=rec['args']
    geo=geometry(src,read(LOCAL/('spill-layout-'+src)/'STRUCTURE.json'))
    spec=rec['parameters']['bank']
    freeze(d/'STRUCTURE.json',dict(source=src,parent=PINS[src],assumed_matches=True,minute_support_verified=src=='stack'))
    bank={}
    for i in range(200):
        a=list(map(float,panel(src,geo,i,spec['doses'])))
        bank[i]=a
        freeze(d/'work'/f'{i:04d}.json',dict(panel=i,statistics=a))
        if i%20==19:atomic(d/'STEP.json',dict(at=now(),source=src,completed=i+1))
    return dict(release=False,human_fold=False,admit=False,arm=rec['parameters']['arm'],structure=sha(d/'STRUCTURE.json'),
                panels={str(i):sha(d/'work'/f'{i:04d}.json')for i in bank},decision=summarize(bank,spec))
