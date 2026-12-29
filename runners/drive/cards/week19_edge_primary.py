"""Week 19, MB–MG. Design check dated 28 December 2026.
Lessons 2, 3 and 5 and Controls 6. Leakage inflates null calls and noise hides
plants. Test constructed rivals and recoveries independently. Fail closed on
source drift, a missing condition or disagreement. No partial release.
"""

"""Final clock estimate, W only. Both masks share the full pace scale."""
from . import week19_edge as edge,week19_reserve_checks as rc,week19_chess_primary as pace
from .week19_run import read,sha,need,LOCAL,STAGE,F,atomic,now
from .week19_history import release_check
from .week19_kernel import rng
import numpy as np
HUMAN=True
FILES=edge.FILES+['week19_edge.py','week19_reserve_checks.py','week19_reply_frame.py','week19_reply_cal.py',
                  'week19_openers.py','week19_membership.py','week19_arrival.py']
PEAK=5
def review(args):
    need(args==['a1'] and F['forms']['W19-EXT-CLOCK-EDGE']['target']=='universe','Rule')
    q=rc.verified('edge-cal','edge',args,edge.RULE)
    need(q['passed'] and edge.gate(),'Clock hold')
    return dict(gate=q,clock=sha(STAGE/'CLOCK_GRIDS.json'),early=sha(STAGE/'SPILL_PACE.json'))
def fixture():
    return pace.fixture() and edge.fixture()
def measure(n,t,g,bins,clock,tc,tick):
    prior=pace.speed(clock,t[:,:,1],tc)
    post=pace.speed(clock,t[:,:,3],tc)
    scale=prior.std()
    need(scale>0,'Common reference')
    x=(prior[:,0]-prior[:,1])/scale
    y=(post[:,0]-post[:,1])/scale
    adj=bool(edge.grid.ca.estimator(n,g,bins,y,x)[3])
    v=edge.paired(g,bins==0,(t[:,:,5]==1).all(axis=1),y-x if adj else y)
    p=np.full(len(v)+1,1/n);p[-1]=(n-len(v))/n
    r=rng('edge','players')
    out=[]
    for i in range(100):
        out.extend((r.multinomial(n,p,size=20)[:,:-1]@v)/n)
        if i%10==9:tick((i+1)*20)
    return dict(summary=[float(v.sum()/n),*np.quantile(out,[.025,.975]).tolist()],n=n,adjusted=adj)
def execute(d,rec):
    n,t,g,bins=edge.grid.ca.read_frame()
    need(release_check(range(n),[range(n)]),'Disclosure')
    p=pace.START/'work/first-ten-ms.i4'
    need(sha(p)==read(pace.START/'RESULT.json')['clock_hash'],'Clocks')
    raw=np.memmap(p,dtype='<i4',mode='r',shape=(pace.TOTAL,10))
    z=measure(n,t,g,bins,raw,edge.grid.cache('tc'),lambda i:atomic(d/'STEP.json',dict(at=now(),completed=i)))
    ref=read(STAGE/'SPILL_PACE.json')['verified']
    need(z['adjusted']==ref['early']['pretrend_adjusted'] and
         abs(z['summary'][0]-(ref['strict']['estimate']-ref['early']['estimate']))<1.e-8,'Initial identities')
    return dict(**z,human_fold=True,release=False,target='universe')
