"""Stage 15 Week 20, amendments MX through NC.
DESIGN CHECK (2026-12-29)
Lessons read: LESSONS §§2, 3, 4 and 5, CONTROLS §6.
Under the null, leakage inflates calls. Under a planted alternative missing
support and reversed keys suppress recovery. Refuse mismatched provenance,
unsafe atoms and unverified clocks. Hold a failed arm, keep its siblings.
A qualified control only admits its own next step, never a release.
"""
import numpy as np
from pathlib import Path
from scipy.optimize import minimize
from .week20_items import FILES as ITEMS, project,T,BFI, eiv
from .week20_source import LOCAL, entries, sha, need, pin, controls, completed, history
FILES=ITEMS+['week20_items.py']
HUMAN=False
PEAK=2
def review(args):
    need(args==['c2'],'Scope')
    return dict(mask=completed('model-h1')['checks']['mask'],versions=[e['sha256']for e in entries('c2')])
def weights(cov):
    # Analytic common factor interior, constrained normal likelihood on a
    # boundary. Diagonal uniqueness >= 1% of the standardized variance.
    diag=np.sqrt(np.diag(cov))
    need(np.all(diag>1.e-10),'Scale')
    c=cov/np.outer(diag,diag)
    need(np.min(c[np.triu_indices(3,1)])>0 and np.linalg.eigvalsh(c).min()>1.e-10,'Concordance')
    a,b,t=c[0,1],c[0,2],c[1,2]
    x=np.sqrt([a*b/t,a*t/b,b*t/a])
    if np.max(x**2)<=.99:
        return eiv(c)/diag,False
    def target(theta):
        l=theta[:3]
        m=np.outer(l,l)+np.diag(theta[3:])
        w=np.linalg.inv(m);g=w-w@c@w
        return np.linalg.slogdet(m)[1]+np.sum(w*c),np.r_[2*g@l,np.diag(g)]
    l=np.minimum(x,np.sqrt(.99))
    fit=minimize(target,np.r_[l,1.-l*l],jac=True,method='L-BFGS-B',
       bounds=[(.000001,2.)]*3+[(.01,2.)]*3,options=dict(ftol=1e-13,gtol=1e-9,maxiter=500))
    need(fit.success and np.all(np.isfinite(fit.x)),'Factor convergence')
    l=fit.x[:3];u=fit.x[3:]
    return (l/u)/(1+(l*l/u).sum())/diag,True
def fixture():
    l=np.array([.65,.48,.77]);c=np.outer(l,l)+np.diag(1-l*l)
    w,edge=weights(c)
    need(not edge and np.allclose(w,np.linalg.solve(c,l)),'Known solution')
    v=np.array([[1,.4,.76],[.4,1,.72],[.76,.72,1.]])
    a,edge=weights(v)
    b,_=weights(v[::-1,::-1])
    return bool(edge and np.all(a>0) and np.allclose(a,b[::-1],atol=1e-6) and controls())
def execute(d,rec):
    pp={Path(e['path']).name:pin(e)for e in entries('c2')}
    x=np.vstack([project(pp['Selection_Study_'+k+'_Final.csv'],
           ['bfas_'+t for t in T]+['bfi_'+t for t in BFI]).to_numpy(float)for k in ('Prolific','REP')])
    dest=LOCAL/'model-h1/work/masks.npz'
    need(sha(dest)==rec['parameters']['mask'],'Wrong mask')
    with np.load(dest)as f:
        present=np.vstack([f['Prolific_y'],f['REP_y']])
    groups=np.r_[np.arange(377)%5,np.arange(667)%5]
    count=0;failed=0
    for test in range(5):
        for j in range(5):
            a=x[:,[j*2,j*2+1,10+j]]
            try:
                w,edge=weights(np.cov(a[(groups!=test)&np.isfinite(a).all(1)].T))
                need((w>0).all(),'Negative')
                count+=int(edge)
            except ValueError:failed+=1
    u=set(range(len(x)));frame=set(np.flatnonzero(present.any(1)&np.isfinite(x).all(1)))
    return dict(release=False,human_fold=False,training_cells=25,constrained=count,failed=failed,
        eligible=history(u,[],[frame]),full=frame==u,
        raw_items=False,compare='three indicators per domain on pooled available criteria')
