"""Week 19, MB–MG. Design check dated 28 December 2026.
Lessons 2, 3 and 5 and Controls 6. Leakage inflates null calls and noise hides
plants. Test constructed rivals and recoveries independently. Fail closed on
source drift, a missing condition or disagreement. No partial release.
"""

"""DICES 990 release only. No cross-edition linkage. All released raters."""
from . import week19_openers as src,week19_reserve_checks as rc
from .week19_run import need,read,sha,LOCAL,STAGE,now,atomic,REPO
from .week19_history import release_check
from .week19_kernel import rng
import numpy as np
import pandas as pd
HUMAN=True
PEAK=2
FILES=src.FILES+['week19_openers.py','week19_reply_frame.py','week19_reply_cal.py','week19_reserve_checks.py',
                 'week19_edge.py','week19_grid.py','week19_grid_primary.py']
def evidence():
    package=src.source('dices')
    receipt=read(src.b.path(src.META+'READY.json'))
    docs=read(src.b.path(src.META+'EVIDENCE.json'))['dices']
    for entry in docs['provider']:
        need(sha(src.b.path(entry['path']))==entry['sha256'],'Provider source changed')
    doc=next(p for p in docs['provider']if p['path'].endswith('/990.md'))
    lines=src.b.path(doc['path']).read_text('utf8').splitlines()
    need('all ratings from all 172 raters' in lines[4] and '160 unique raters' in lines[4] and
         'numerical identifier for each rater' in lines[44] and 'Q_overall' in lines[85],'Release-specific rater key')
    m=read(src.b.path(src.b.manifests('dices')[1]))['panel']['990']
    need((m['raters'],m['flags_in_panel'],m['raters_considered_clean'],m['total'] if 'total' in m else m['ratings_per_item']['total'],
          m['repeated_pair_rows'])==(172,12,160,72103,0),'Roster')
    prev=read(LOCAL/'r49-history-census/STRUCTURE.json')['dices']
    need(not prev['person_proof_required'] and prev['counts']['rater']==172 and
         prev['history']['history_resolved'] and not prev['history']['prior_mentions'],'Scope')
    need(receipt['findings']['DICES-990']['release_count_note']==172,'Archive conflict')
    return dict(document=doc['sha256'],inventory=package['census'],source=package['evidence'],
                unit='within-release published raters only, conditional on fixed content')
def review(args):
    need(args==['dices'],'Scope')
    gate=rc.verified('open-dices','openers',args,src.SPEC)
    need(gate['passed'],'Calibration')
    return dict(basis=evidence(),bank=gate)
def interval(v):
    r=rng('r49','dices','population')
    n=len(v)
    dist=r.multinomial(n,[1/n]*n,size=2000)@v/n
    return [float(v.mean()),*np.quantile(dist,[.025,.975]).tolist()]
def fixture():
    return bool(np.allclose(interval(np.ones(172)),[1.,1.,1.]))
def execute(d,rec):
    need(release_check(range(172),[]),'Whole history')
    path=src.b.one('dices','ratings')
    f=pd.read_csv(path,dtype=str,usecols=['rater_token','Q_overall'],keep_default_na=False)
    need(len(f)==72103 and f.rater_token.nunique()==172,'Roster')
    y=f.Q_overall.str.strip().str.lower().map({'yes':1.,'no':0.,'unsure':.5})
    need(y.notna().all(),'Unknown label')
    _,stat=src.layout('dices')
    values=stat(y.to_numpy())
    need(len(values)==172 and np.isfinite(values).all(),'Full roster')
    return dict(n=172,summary=interval(values),target='universe',human_fold=True,release=False)
