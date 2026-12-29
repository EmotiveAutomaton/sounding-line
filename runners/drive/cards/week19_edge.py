"""Week 19, MB–MG. Design check dated 28 December 2026.
Lessons 2, 3 and 5 and Controls 6. Leakage inflates null calls and noise hides
plants. Test constructed rivals and recoveries independently. Fail closed on
source drift, a missing condition or disagreement. No partial release.
"""

"""Tier 4. Paired population contrasts under two clock rules."""
from . import week19_grid as grid,week19_grid_primary as primary
from .week19_run import STAGE,LOCAL,need,read,freeze,sha,atomic,now
from .week19_reconcile import local
from .week19_kernel import rng,summarize
import numpy as np
HUMAN=False
PEAK=3
FILES=primary.FILES+['week19_grid_primary.py','week19_grid_check.py','../../../docs/design/stage-15/week19/CLOCK_EDGE.md']
RULE=dict(doses=[.15,.25,.4],gate_dose=.25,recovery=185)
def gate():
    rec=read(STAGE/'CLOCK_GRIDS.json')
    if not rec['pace'] or not rec['controls']['strict']['passed']:return False
    need('strict-early'in rec['verified'] and rec['deep']==sha(STAGE/'DEEP.json')and
         rec['parents']['SPILL_PACE']==sha(STAGE/'SPILL_PACE.json'),'Clock sensitivity provenance')
    need(all(local(k)['terminal']==v for k,v in rec['terminals'].items()) and
         'strict'in primary.verified_masks('grid-cal')['grids'],'Rechecked input')
    return True
def review(args):
    p=STAGE/'REPLIES.json'
    need(p.is_file() and read(p)['verified'] and read(p)['prior']==sha(STAGE/'CLOCK_GRIDS.json'),'Tier 3 pending')
    need(args==['a1'] and gate(),'Strict grid withheld')
    return dict(rule=RULE,prior=sha(p),basis=sha(STAGE/'CLOCK_GRIDS.json'))
def paired(g,early,strict,values):
    def contribution(w):
        ids=g[w];m=g.max()+1
        return np.bincount(ids,values[w],minlength=m)/np.maximum(1,np.bincount(ids,minlength=m))
    return contribution(early&strict)-contribution(early)
def z(n,a):
    v=a.sum();s=np.sqrt(max(0.,(n*(a@a)-v*v)/(n-1)))
    return v/s if s else 0.
def fixture():
    g=np.arange(48)%24
    y=np.arange(48,dtype=float)
    keep=y<24;every=y>=0
    need(not paired(g,every,every,y).any(),'Identity')
    delta=paired(g,every,keep,np.where(keep,0.,-1.))
    return (delta==.5).all().item() and bool(z(100,delta)>2)
def simulate(info,strict,i):
    n,g,bins,_,p,idx,order,_,secs=info
    early=bins==0
    r=rng('r4','edge',i)
    x=r.normal(size=len(p))
    grid.ca.serial(order,p,x)
    x+=r.normal(size=int(p.max())+1)[p]+.15*np.cos(2*np.pi*(secs%86400)/86400)
    pre=x[idx[:,0,0]]-x[idx[:,1,0]]
    post=x[idx[:,0,2]]-x[idx[:,1,2]]
    omitted=(~strict)&early
    def one(a,b):
        mu,_=grid.ca.pooled(n,g,a);prev,lead=grid.ca.pooled(n,g,b)
        y=a-b if abs(lead)>1.959963984540054 and abs(prev)>.25*abs(mu)else a
        return z(n,paired(g,early,strict,y))
    trend=.25*omitted
    return [abs(one(post,pre)),abs(one(post+trend,pre+trend)),
            *(one(post-d*omitted,pre)for d in RULE['doses'])]
def execute(d,rec):
    n,t,g,bins=grid.ca.read_frame()
    strict=(t[:,:,5]==1).all(axis=1)
    need(n==read(STAGE/'SPILL_PACE.json')['verified']['early']['n'],'Roster')
    ok=all(len(np.unique(g[(bins==0)&mask]))>=11 for mask in (strict,~strict))
    stats={};decision=None
    if ok:
        a=grid.ca.prepare()
        for i in range(200):
            stats[i]=list(map(float,simulate(a,strict,i)))
            if i%20==19:atomic(d/'STEP.json',dict(at=now(),completed=i+1))
        decision=summarize(stats,RULE)
    freeze(d/'STRUCTURE.json',dict(support=ok,statistics=list(stats.values()),decision=decision))
    return dict(source='a1',eligible=bool(ok and decision['pass_gate']),release=False,human_fold=False,
                structure=sha(d/'STRUCTURE.json'))
