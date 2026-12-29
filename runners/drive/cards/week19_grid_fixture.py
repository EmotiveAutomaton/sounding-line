"""Week 19, MB–MG. Design check dated 28 December 2026.
Lessons 2, 3 and 5 and Controls 6. Leakage inflates null calls and noise hides
plants. Test constructed rivals and recoveries independently. Fail closed on
source drift, a missing condition or disagreement. No partial release.
"""

"""Constructed examples only. Do not read a game or load a live attempt."""
import numpy as np
from . import week19_grid as g,week19_grid_primary as a,week19_grid_check as c,week19_grid_release as r
from .week19_run import need
def fixture():
    for lib in (g,a,c):
        need(lib.fixture() is True,'Clock example')
    # Two sides alternate, three lags per account, two clocks and an unmatched tail of zeros.
    k=40
    n=k*6
    t=np.zeros((n,2,8),dtype=np.int64)
    i=np.arange(n)
    t[:,:,0]=(i%k)[:,None]
    t[:,:,6]=((i//k)%3)[:,None]
    t[:,:,5]=(i%4!=0)[:,None]
    t[::5,1,5]=0
    t[:,:,4]=(60000+5000*i)[:,None]
    ids=np.arange(n*6).reshape(n,2,3)*2+(i%2)[:,None,None]
    t[:,:,1:4]=ids
    fmt=np.repeat((np.where(i<k*3,60,300).astype('int64')<<32)+1,12)
    rng=np.random.default_rng(871)
    clock=100000-rng.integers(10,400,(n*6,10)).cumsum(axis=1)
    clock[ids[:,0,2]//2,(i%2)+8]+=np.where(t[:,0,6]==0,350,0)
    roster=k+23
    masks=g.select(t,fmt)
    need(all(g.prepare(t[v],roster,np.arange(len(fmt))) is not None for v in masks.values()),'Synthetic layout')
    draws=[];check=[]
    first=a.measure(roster,t,t[:,0,0],t[:,0,6],masks,clock,fmt,g.TYPES,draws.append)
    other=c.rebuild(t,roster,fmt,clock,g.TYPES,check.append)
    r.parity(first,other,g.TYPES,roster)
    need(first['summary']['bullet-early'][0]>0 and draws[-1]==check[-1]==2000,'Known perturbation')
    need(len(r.select(roster,first['summary']))==6,'Two release selectors')
    other['summary']['strict-difference'][0]+=.01
    try:r.parity(first,other,g.TYPES,roster)
    except ValueError:pass
    else:raise AssertionError('Mismatch accepted')
    need(g.prepare(t[:2],roster,np.arange(len(fmt))) is None,'Sparse layout')
    for state in (True,False):
        need(r.report(dict(controls={},verified={},pace=state)).count('## ')==7,'Template')
    return True
if __name__=='__main__':print(fixture())
