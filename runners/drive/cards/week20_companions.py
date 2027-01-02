"""Stage 15 Week 20, amendments MX through NC.
DESIGN CHECK (2026-12-29)
Lessons read: LESSONS §§2, 3, 4 and 5, CONTROLS §6.
Under the null, leakage inflates calls. Under a planted alternative missing
support and reversed keys suppress recovery. Refuse mismatched provenance,
unsafe atoms and unverified clocks. Hold a failed arm, keep its siblings.
A qualified control only admits its own next step, never a release.
"""
from .week20_controls import *
from .week20_controls import fixture as baseline
from .week20_source import entries,pin
from . import week20_bipartite as bip
import pandas as pd
FILES=FILES+['week20_bipartite.py','../../../docs/design/stage-15/week20/CONTROL_RULES.md']
PEAK=2
HUMAN=False
def review(args):
    k,=args
    need(k in ('daunay','multipico'),'Site')
    return dict(bind=admissible(k),sources=[e['sha256']for e in entries(k)])
def discriminate(x,person,context):
    n=person.max()+1;result=np.zeros(n)
    for f in range(5):
        h=person%5==f
        v=x[~h];y=context[~h]
        sd=v.std(0).clip(min=1.e-6)
        v=v/sd
        centers=np.vstack([v[y==i].mean(0)for i in range(8)])
        delta=v-centers[y]
        cov=delta.T@delta/len(v)
        precision=np.linalg.inv(.8*cov+.2*np.eye(v.shape[1]))
        dist=x[h,None,:]/sd-centers
        score=-.5*np.einsum('ijk,kl,ijl->ij',dist,precision,dist)
        logp=score[np.arange(h.sum()),context[h]]-np.logaddexp.reduce(score,axis=1)+np.log(8.)
        result+=np.bincount(person[h],logp,minlength=n)/np.maximum(np.bincount(person[h],minlength=n),1)
    return result
def stream_noise(a):return rng("contexts").normal(size=(len(a),8))*.12
def fixture():
    a=np.repeat(np.arange(25),8);b=np.tile(np.arange(8),25)
    return baseline() and bip.fixture() and compare(discriminate(np.eye(8)[b]+stream_noise(a),a,b))
def sounds(p):
    cols=['speaker_token','context_8','is_highpass_75hz','clip_token']
    t=pd.read_csv(p,usecols=cols,dtype=str)
    f=t[t.is_highpass_75hz.str.lower().isin(['false','0'])]
    a=bip.group(f.speaker_token);b=bip.group(f.context_8)
    need(len(a)==382 and a.max()==48 and b.max()==7 and f.clip_token.is_unique,'Context')
    def panel(i):
        r=rng('daunay',i);base=r.normal(size=(len(a),7))
        rival=base+r.normal(size=(49,7))[a]
        # duration, three points on the pitch contour, harmonicity,
        # spectral tilt, burst cadence. Generalize to held speakers.
        signal=r.normal(size=(8,7))[b]
        def call(x):return compare(discriminate(x,a,b))
        return [call(base),call(rival),*[call(rival+delta*signal)for delta in (.15,.25,.4)]]
    return panel
def execute(d,rec):
    k=rec['args'][0]
    e,=[e for e in entries(k)if e['path'].endswith('wav_manifest.csv'if k=='daunay'else 'ratings.csv')]
    p=pin(e)
    model=bip.simulator(p,k) if k=='multipico'else sounds(p)
    return bank(d,k,model,170,(.15,.25,.4))
