"""W20 CHECK20, independent implementation.
DESIGN CHECK (2026-12-29)
Lessons read: LESSONS §§2–5, CONTROLS §6.
Gates, null/alternative/direction:
Under the null of equivalent implementations differences vanish. Under
the alternative a scale, lag, coding or identity error yields a mismatch,
in either direction. Reversing coding can create false support. A misplaced
trial or incomplete sample can erase support or leak an adjacent choice.
Verdict bands per arm, exhaustive:
Require source, prior membership, bootstrap count and score dimensions to
agree exactly, and absolute numeric discrepancies strictly below 1e-8.
Any disagreement holds the row. Non-finite or partial draws are invalid.
"""
from . import week20_replay as replay, week20_choice as a, week20_distant as b, week20_trial_valid as c, week20_timer as timer
from .week20_gate import *
FILES=replay.FILES+b.FILES+timer.FILES+c.FILES+['week20_replay.py','week20_distant.py','week20_trial_valid.py','week20_timer.py']
HUMAN=False
PEAK=2
def review(args):
    need(args==['fixtures'],'Scope')
    return dict(registration=sha(DESIGN/'REGISTRATION.json'))
def fixture():
    return bool(replay.fixture() and a.fixture() and b.fixture())
def execute(d,rec):
    n=12*10*44
    r=replay.seeds('testing only')
    error=[]
    for k in ('c1','urai'):
        ids=np.repeat(np.arange(12),440)
        group=np.repeat(np.arange(120),44)
        trial=np.tile(np.arange(44),120)
        arm=group%2
        pol=2.*(ids%2)-1. if k=='c1'else np.zeros(n)
        layout=np.stack([ids,group,trial]+([arm,ids%2] if k=='c1'else []))
        v=2.*arm-1 if k=='c1'else np.tanh(r.normal(size=n))
        response=2.*r.integers(2,size=n)-1.
        ok=r.random(n)>.01;accuracy=r.integers(2,size=n)
        signal=r.normal(size=n);rt=r.normal(size=n)
        prev=r.normal(size=n)if k=='urai'else np.zeros(n)
        _,_,_,u,_,_,_,ix,f=a.segment(layout)
        mask=ok[ix[:,None]-np.arange(9)].all(1)
        ix=ix[mask];f=f[mask]
        features=[ix,u,v,signal,rt,pol,response,accuracy,prev]
        plan=list(a.cvplan(ids[ix],f))
        first=a.fit(*a.observed_features(*features),plan)
        alt=b.fit(*b.observed_features(*features),plan)
        raw=np.column_stack([ids,group,trial,(group//2)%5 if k=='c1'else group%5,ok,pol,v,response,accuracy,signal,rt,prev])
        values=replay.readout(replay.design(raw),True)
        q=replay.student(values[:,:2],k)
        z=replay.student(values[:,2:],'masked-'+k)
        error.extend([abs(values-np.c_[first,alt]).max(),abs(q-c.interval(first,k)).max(),abs(z-c.interval(alt,'masked-'+k)).max()])
    raw=r.integers(-2,3,size=(200,50)).astype(float)
    target=r.normal(size=raw.shape)
    error.append(abs(timer.slope(raw,target)-replay.regress(raw,target)).max())
    need(max(error)<1.e-8,'Replay disagreement')
    return dict(release=False,human_fold=False,fixtures=len(error),criteria_verified=True,max_error=float(max(error)))
