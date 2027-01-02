"""Stage 15 Week 20, amendments MX through NC.
DESIGN CHECK (2026-12-29)
Lessons read: LESSONS §§2, 3, 4 and 5, CONTROLS §6.
Under the null, leakage inflates calls. Under a planted alternative missing
support and reversed keys suppress recovery. Refuse mismatched provenance,
unsafe atoms and unverified clocks. Hold a failed arm, keep its siblings.
A qualified control only admits its own next step, never a release.
"""
from .week20_controls import *
from .week20_chess import PREV, N
FILES=FILES+['week20_chess.py','../../../docs/design/stage-15/week20/CONTROL_RULES.md']
HUMAN=False
PEAK=2
DOSES=(.015,.025,.040)
def review(args):
    need(args in [['chess'],['chess','pace01']],'Source')
    first=completed('coarse01')
    need(first['eligible'] and completed('month01')['bytes']==29051046504,'Prior')
    return dict(bind=admissible('chess'),membership=first['mask'],doses=list(DOSES))
def strata(people,lag):
    n=people.max()+1
    size=np.bincount(people)
    f=np.bincount(people,weights=lag)/size
    # Conditional variance within exact player-level lag-count patterns.
    ix=np.column_stack([size,np.rint(f*size).astype(int)])
    ix=np.unique(ix,axis=0,return_inverse=True)[1].ravel()
    ng=np.bincount(ix)
    def evaluate(diff):
        values=np.bincount(people,weights=diff)/size
        centers=np.bincount(ix,weights=values)/ng
        dof=n-len(ng)
        need(dof>0,'No replicates')
        # Within-pattern unbiased residual variance. Singleton or sparse
        # cells use the larger of pooled and unstratified influence variance.
        ss=np.bincount(ix,weights=(values-centers[ix])**2)
        cv=np.where(ng>=2,ss/np.maximum(1,ng-1),max(ss.sum()/dof,values.var(ddof=1)))
        variance=np.dot(ng,cv)/n**2
        return values.mean(),np.sqrt(variance),values
    return evaluate
def fixture():
    p=np.arange(12);y=np.arange(12,dtype=float)
    m,se,z=strata(p,np.zeros(12))(y)
    return bool(controls() and np.isclose(se,y.std(ddof=1)/np.sqrt(12)) and m==5.5 and np.array_equal(y,z))
def execute(d,rec):
    geom=PREV/'chess-match'
    file=geom/'work/layout.npz'
    need(sha(file)==read(geom/'STRUCTURE.json')['geometry'],'Week 19 index')
    with np.load(file,allow_pickle=False)as z:e=z['events']
    cf=LOCAL/'coarse01/work/pairs.npy'
    need(sha(cf)==rec['parameters']['membership'],'Pairs')
    p=np.load(cf,allow_pickle=False)
    p=p[p[:,2]<2]
    m,g=np.unique(e[p[:,0],0],return_inverse=True)
    g=g.ravel()
    need(len(m)==1734 and np.array_equal(e[p[:,1],0],m[g]),'Membership')
    lag=p[:,2];estimate=strata(g,lag)
    crit=student.ppf(.975,len(m)-1)
    def call(y):
        mu,se,_=estimate(y)
        return bool(se>0 and mu>=.010 and mu>crit*se)
    def run(i):
        r=rng('strict',i)
        def draw(selected):
            # Common paired time control and rating effects cancel only
            # after differencing. Shocks are correlated within a triple.
            clock=r.uniform(-np.pi,np.pi,size=(len(p),2))
            drift=.25*np.cos(clock)+.15*r.normal(size=len(m))[g,None]
            shocks=r.normal(size=(len(p),2,2))
            shocks[:,:,1]=.5*shocks[:,:,0]+np.sqrt(.75)*shocks[:,:,1]
            if selected:
                # Selection by impatience at return, same propensity in
                # either arm conditional on player and exact lag bin.
                choose=r.normal(size=(len(p),2,3))
                shocks[:,:,1]+=.25*choose.max(axis=-1)/(1+lag[:,None])
            a=shocks[:,:,0]+drift
            b=shocks[:,:,1]+drift+.05*np.sin(clock)
            return (b-a)[:,0]-(b-a)[:,1]
        y=draw(False);v=draw(True);z=draw(False)
        return [call(y),call(v),*[call(z+delta) for delta in DOSES]]
    return bank(d,'chess',run,190,DOSES,start=rec['args'][1]if len(rec['args'])==2 else None)
