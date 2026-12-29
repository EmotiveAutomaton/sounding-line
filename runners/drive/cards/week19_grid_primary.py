"""Week 19, MB–MG. Design check dated 28 December 2026.
Lessons 2, 3 and 5 and Controls 6. Leakage inflates null calls and noise hides
plants. Test constructed rivals and recoveries independently. Fail closed on
source drift, a missing condition or disagreement. No partial release.
"""

from .week19_run import read,LOCAL,STAGE,need,sha,now,atomic
from . import week19_grid as grid,week19_chess_primary as pace
from .week19_history import release_check
from .week19_kernel import rng
from .week19_reconcile import local
import numpy as np
HUMAN=True
FILES=grid.FILES+pace.FILES+['week19_chess_primary.py','week19_grid.py']
PEAK=5
def verified_masks(tag):
    d=LOCAL/tag
    rc=local(tag)
    need(read(d/'REVIEW.json')['module']=='grid' and
         read(d/'RESULT.json')['structure']==sha(d/'STRUCTURE.json'),'Bank')
    scores=read(d/'STRUCTURE.json')['rows']
    ok=[]
    for k in grid.TYPES:
        entry=scores[k]
        if not entry['support']:
            need(not entry['passed'],'Unvetted')
            continue
        file=d/'work'/(k+'.json')
        need(sha(file)==entry['ledger'],'Changed panel')
        z=np.asarray(read(file)['statistics'])
        need(z.shape==(200,5) and np.all(np.isfinite(z)),'Panels')
        v=np.count_nonzero(z>1.959963984540054,axis=0).tolist()
        a,b,x,y,w=v
        pass_gate=max(a,b)<=10 and a+b<=18 and x<=y<=w and y>=185
        need(pass_gate==entry['passed'] and v==entry['decision']['counts'],'Panel quorum')
        if pass_gate:ok.append(k)
    return dict(terminal=rc['terminal'],grids=ok)
def review(args):
    tag,=args
    rows=verified_masks(tag)
    need(rows['grids'],'No admitted grid')
    return dict(bank=rows,pace=pace.review(['a1']),history=sha(STAGE/'SPILL_PACE.json'),target='universe')
def fixture():
    return pace.fixture() and grid.fixture()
def vector(t,g,bins,mask,n,clock,tc):
    lead=pace.speed(clock,t[mask,:,1],tc)
    post=pace.speed(clock,t[mask,:,3],tc)
    sd=float(lead.std())
    need(sd>0,'Missing variance')
    prior=(lead[:,0]-lead[:,1])/sd
    after=(post[:,0]-post[:,1])/sd
    group=g[mask]
    slot=bins[mask]
    _,_,decay,adjust=grid.ca.estimator(n,group,slot,after,prior)
    y=after-prior if adjust else after
    def est(j):
        w=slot==j
        need(len(set(group[w]))>=11,'Insufficient accounts')
        z=np.bincount(group[w],weights=y[w],minlength=g.max()+1)
        m=np.bincount(group[w],minlength=g.max()+1)
        return z/np.maximum(1,m)
    early=est(0)
    return [early,early-est(2)],bool(decay),bool(adjust)
def execute(d,rec):
    n,t,g,bins=grid.ca.read_frame()
    need(release_check(range(n),[range(n)]),'History')
    tc=grid.cache('tc')
    masks=grid.select(t,tc)
    file=pace.START/'work'/'first-ten-ms.i4'
    need(sha(file)==read(pace.START/'RESULT.json')['clock_hash'],'Clock file')
    ticks=np.memmap(file,mode='r',dtype='<i4',shape=(pace.TOTAL,10))
    return measure(n,t,g,bins,masks,ticks,tc,rec['parameters']['bank']['grids'],
                   lambda i:atomic(d/'STEP.json',dict(at=now(),completed=i)))
def measure(n,t,g,bins,masks,ticks,tc,grids,progress):
    cols={};flags={}
    for k in grids:
        val,drop,diff=vector(t,g,bins,masks[k],n,ticks,tc)
        cols[k+'-early'],cols[k+'-difference']=val
        flags[k]=[drop,diff]
    x=np.stack(list(cols.values()),axis=1)
    size=len(x);probs=np.full(size+1,1/n);probs[-1]=(n-size)/n
    rand=rng('r2','joint-players')
    samples=[]
    for i in range(100):
        samples.append(rand.multinomial(n,probs,size=20)[:,:-1]@x/n)
        if (i+1)%10==0:progress((i+1)*20)
    vals=np.column_stack([x.sum(axis=0)/n,np.percentile(np.vstack(samples),[2.5,97.5],axis=0).T])
    need(np.isfinite(vals).all(),'Numerical')
    return dict(human_fold=True,release=False,n=n,target='universe',flags=flags,summary=dict(zip(cols,vals.tolist())))
