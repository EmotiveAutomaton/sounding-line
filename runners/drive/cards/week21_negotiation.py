"""NW. Full provider graph for synthetic controls without response access.
DESIGN CHECK (2026-12-30)
Lessons read: LESSONS §§2–5 and CONTROLS §6.
Under the null leakage or polarity errors inflate calls. Under a planted
alternative a weak, missigned or over-shrunk instrument loses recovery.
Require both nulls <=10/200 and sum <=18, nondecreasing recovery and the
registered middle minimum. Incomplete, nonfinite or other failures hold
this arm. No human admission from an engineering test.
"""
import numpy as np
from scipy.stats import t as student
from . import week18_specificity_bridge as prior,week21_bank as bank,week21_bind as bind
from .week21_run import need,sha,LOCAL,freeze
FILES=bank.FILES+['week21_bind.py','week18_specificity_bridge.py','week18_specificity_linkage.py',
 'week18_specificity_repair.py','week18_companion_queue.py','../../../docs/design/stage-15/week21/CASINO.md']
HUMAN=False
PEAK=1
DOSES=(.15,.25,.40)

def review(args):
    need(args[0]=='casino','Source')
    pins,members=prior.receipts()
    src,=bind.base_sources('casino')
    entry,=[f for f in src['local_files'] if f['sha256']==prior.ORIGINAL]
    need(entry['path'].startswith('open/casino/'),'Package')
    return dict(**bank.review_slice(args),inputs=pins,zip=prior.DIGEST,members=members,
                local_pin=entry['sha256'],authority='structural grouping only')

def graph(edges):
    index={}
    def root(a):
        index.setdefault(a,a)
        while a!=index[a]:
            index[a]=index[index[a]]
            a=index[a]
        return a
    for a,b in edges:
        need(a!=b,'Self pair')
        x,y=root(a),root(b)
        index[max(x,y)]=min(x,y)
    keys=list(dict.fromkeys(a for pair in edges for a in pair))
    workers={a:i for i,a in enumerate(keys)}
    groups={}
    c=np.array([groups.setdefault(root(a),len(groups))for a in keys])
    w=np.array([workers[a]for pair in edges for a in pair])
    g=c[w]
    need((g[::2]==g[1::2]).all() and len(keys)==len(index),'Split worker')
    return w,g

def split(g):
    counts=np.bincount(g)
    fold=np.zeros(len(counts),dtype=int)
    size=np.zeros(5,dtype=int)
    for k in np.argsort(-counts,kind='stable'):
        i=np.argmin(size)
        size[i]+=counts[k];fold[k]=i
    need(size.min()>0,'Fold support')
    return fold[g]

def estimate(X,Y,g,fold):
    u,v,s,agr,neutral,warm,breach=X.T
    care=.5*(s+agr)
    base=np.column_stack((np.ones(len(X)),s,agr,neutral,warm))
    self_only=np.column_stack((base,u))
    models=(self_only,np.column_stack((base,u+v)),np.column_stack((base,u,v,breach)),
            np.column_stack((base,u,v,breach,care*v,-care*breach)))
    gain=np.zeros((len(X),Y.shape[1],3));theta=[]
    for f in range(5):
        t=fold!=f;h=~t
        need(set(g[t]).isdisjoint(g[h]),'Split component')
        pred=[]
        for j,x in enumerate(models):
            train=x[t]
            b=np.linalg.solve(train.T@train+np.diag(np.r_[0.,np.ones(train.shape[1]-1)]),train.T@Y[t])
            pred.append(x[h]@b)
            if j==0:var=((train@b-Y[t])**2).mean(0)
        theta.append(b[-2:])
        for j in range(3):
            gain[h,:,j]=((pred[j]-Y[h])**2-(pred[3]-Y[h])**2)/(2*var)
    out=np.zeros((g.max()+1,Y.shape[1],3));np.add.at(out,g,gain)
    out/=np.bincount(g)[:,None,None]
    need(np.isfinite(out).all() and (out.std(0)>1e-12).all(),'Component variance')
    wins=(out.mean(0)*np.sqrt(len(out))/out.std(0,ddof=1)>student.ppf(.975,len(out)-1)).all(1)
    return wins,(np.mean(theta,axis=0)>0).all(0)

def simulate(w,g):
    folds=split(g)
    def panel(i):
        r=bank.rng('NW','casino',i)
        nw=w.max()+1
        disposition=r.choice([0.,1.,-1.],size=nw,p=[.05,.475,.475])[w]
        agree=r.normal(size=nw)[w]
        care=(disposition+agree)*.5
        halo=r.normal(size=nw)[w]+r.normal(size=g.max()+1)[g]*.4
        house=r.normal(size=len(g)//2).repeat(2)
        warm=.4*halo+house+r.normal(size=len(g))
        u=r.normal(size=len(g))+.3*house
        v=u[np.arange(len(g))^1]
        gap=np.maximum(0.,-.5-v)
        x=np.column_stack((u,v,disposition,agree,disposition==0,warm,gap))
        noise=r.normal(size=len(g))+.3*halo+.3*house
        y=.6*u+.25*warm+noise
        fixed=.5*(u+v)+.25*warm+noise
        plant=care*(v-gap);plant/=plant.std()
        ok,sign=estimate(x,np.column_stack((y,fixed,*[fixed+d*plant for d in DOSES])),g,folds)
        return [*ok[:2],*(ok[2:]&sign[2:])]
    return panel

def fixture():
    w,g=graph([(1,2),(3,4),(2,5),(7,8),(9,10),(10,7)])
    if g[0]!=g[4] or g[0]==g[2] or g[-1]!=g[-3] or w[1]!=w[4]:return False
    a,b=graph([(2*j,2*j+1)for j in range(44)])
    return len(simulate(a,b)(0))==5

def execute(d,rec):
    src,=bind.base_sources('casino')
    obj,=[f for f in src['local_files']if f['sha256']==prior.ORIGINAL]
    bind.prior.pin(obj)
    # The CC BY provider release is checked entirely in memory; no identifiers,
    # utterances, orientation values or crosswalk are saved.
    people,lookup,turns=prior.provider(rec['parameters']['members'])
    need(len(turns)==1030 and len(lookup)==2060 and set(lookup.values())==set(people),'Full roster')
    w,g=graph([tuple(lookup[key,s] for s in prior.SEATS) for key in sorted(turns)])
    del people,lookup,turns
    out=bank.run(d,rec,simulate(w,g),180,DOSES)
    out.update(complete_graph=True,human_ready=False)
    return out
