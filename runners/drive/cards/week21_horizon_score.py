"""W21 approved forced-preparation description. Workstation only.
DESIGN CHECK (2026-12-30)
Lessons read: LESSONS §§2–5 and CONTROLS §6.
Gates, null/alternative/direction:
Under the null a weak slope inflates crossing uncertainty. Under the
alternative truncating the clock can erase real signal. The failure direction
is false support from treating an extrapolated root as measured.
Verdict bands per arm, exhaustive:
Require verified counts, controls, both endpoints and finite interior bounds.
Otherwise withhold the location. Never expose constituent curves.
"""
import numpy as np
from . import week21_horizon_control as h,week21_bank as bank,week21_receipts as checks
from .week21_run import LOCAL,DESIGN,read,need,sha,freeze
FILES=h.FILES+['week21_horizon_control.py','week21_receipts.py','../../../docs/design/stage-15/week21/HORIZON_INFERENCE.md']
PEAK=2
HUMAN=True
def authorize():
    q=read(DESIGN/'BIND_VERIFIED.json')
    need('W21-EXT-FORCED-HORIZON' in q['units'] and 'hardwick'in q['sources'] and not q['release'],'Cohort')
    o=bank.accept('horizon-control')
    need(o['active_people']==o['minimum_atom']==14 and o['changed_rows']+o['unchanged_rows']==5548,'Current coverage')
    need(o['timing_error']<=50 and o['power']==185 and checks.decide(o['counts'],185),'Synthetic controls')
    hist=bank.receipt('bind-horizon-zero')
    return (hist['all_represented'] and hist['historical']==14731 and hist['preparation']==5548
            and q['source_proofs']['hardwick']==sha(LOCAL/'horizon-control/BLOCK_DONE.json')
            and h.prior.bind.prior.history(set(range(14)),[set(range(14))],[set(range(14))]))
def review(args):
    need(args==['hardwick'] and authorize(),'Horizon')
    return dict(bind=sha(DESIGN/'BIND_VERIFIED.json'),control=sha(LOCAL/'horizon-control/BLOCK_DONE.json'),draws=2000)
def confidence(beta,indices,limits):
    mean=beta.mean(axis=0)
    cov=np.cov(beta.T)/len(beta)
    need(np.isfinite(cov).all() and np.linalg.eigvalsh(cov).min()>1.e-12,'Coefficient covariance')
    centered=beta[indices].mean(axis=1)-mean
    rms=np.sum(centered*np.linalg.solve(cov,centered.T).T,axis=1)
    radius2=float(np.quantile(rms,.95))
    a,b=mean
    c=b*b-radius2*cov[1,1]
    d=2*(a*b-radius2*cov[0,1])
    e=a*a-radius2*cov[0,0]
    det=d*d-4*c*e
    if c<=0 or det<=0 or b<=0:return None
    roots=(-d+np.array([-1.,1.])*np.sqrt(det))/(2*c)
    if roots[0]<=limits[0] or roots[1]>=limits[1]:return None
    return [float(x)for x in 525.+475.*roots]
def fixture():
    b=bank.rng('horizon','toy')
    coeff=b.normal(0,.02,(14,2));coeff[:,1]+=.65
    idx=b.integers(0,14,(2000,14))
    a=confidence(coeff,idx,[-1,1])
    need(a and a[0]<525<a[1],'Crossing')
    coeff[:,0]+=1.
    return h.fixture() and confidence(coeff,idx,[-1,1]) is None
def execute(d,rec):
    seq,unchanged=h.layout(score=True)
    x=[a[:,0]for a in seq];y=[a[:,1]for a in seq]
    need(sum(map(len,x))+sum(map(len,unchanged))==5548,'Timing selection')
    need(all(np.isin(a,[-1.,0.,1.]).all()for a in y),'Choice domain')
    m,lim=h.matrices(x)
    ok,tau,beta=h.estimate(m,lim,y)
    idx=bank.rng('NV','horizon','bootstrap').integers(0,14,(2000,14))
    bounds=confidence(beta,idx,lim) if ok else None
    # Subject-specific fits are unchanged upon whole-cluster duplication.
    control=np.array([np.mean(u)for u in unchanged])
    mean=control.mean();ci=np.quantile(control[idx].mean(axis=1),[.025,.975])
    need(authorize(),'Disclosures')
    return dict(people=14,observations=5548,changed=sum(map(len,x)),unchanged=sum(map(len,unchanged)),
                supported=bool(ok and bounds),crossing_ms=tau if bounds else None,interval_ms=bounds,
                unchanged_accuracy=[float(mean),*ci.tolist()],draws=2000,human_fold=True,products={},release=False)
