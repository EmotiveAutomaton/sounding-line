"""W21 model binding correction. Pass one pooled entry to each selector call.
DESIGN CHECK (2026-12-30)
Lessons read: LESSONS §§2–5 and CONTROLS §6.
Gates, null/alternative/direction:
Under the null the two calculations agree. Under the alternative, leakage
or duplication inflates support, missing speakers or a sign change can
erase real signal. Require a corruption witness for both directions.
Verdict bands per arm, exhaustive:
Pass only for exact membership and finite differences strictly below 1e-8.
All other outcomes hold the affected check. No release or admission follows.
"""
import numpy as np
from . import week21_bind as original
from .week20_model import layout
from .week21_run import sha, need

FILES = [*original.FILES, 'week21_bind.py']
HUMAN = False
PEAK = 2

def review(args):
    need(args==['model'],'Wrong group')
    return original.review(args)

def joint(n,known,subsets):
    return all(original.proof(n,known+subsets[:i]+subsets[i+1:],s)['floor']
               for i,s in enumerate(subsets))

def fixture():
    return (original.fixture() and joint(50,[],[range(25),range(50)]) and
            not joint(50,[],[range(25),range(26)]))

def execute(d,rec):
    checks={}
    work=d/'work'
    for k in rec['parameters']['sources']:
        src=original.base_sources(k)
        if k=='tzjgat':
            checks[k]=original.survey(k,src[0],work,None)
            continue
        digest=original.prior.completed('model-h1')['checks']['mask']
        x,sign,y,_,folds,ids=layout(k,digest)
        known=[range(706),range(205),range(205,706)] if k=='sun' else []
        n=original.COUNTS[k]
        np.savez_compressed(work/(k+'.npz'),mask=x,y=y,sign=sign if sign is not None else np.empty(0),folds=folds)
        checks[k]=dict(rows=n,eligible_rows=len(ids),frame=original.proof(n,known,ids),
                       by_endpoint=joint(n,known,[ids[col] for col in y.T]),
                       hold='Preserve pooled form and test final joint masks')
    return dict(checks=checks,products={p.name:sha(p) for p in work.glob('*.npz')},
                release=False,human_fold=False,admission=False)
