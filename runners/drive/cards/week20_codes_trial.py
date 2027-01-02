"""Stage 15 Week 20, amendments MX through NC.
DESIGN CHECK (2026-12-29)
Lessons read: LESSONS §§2, 3, 4 and 5, CONTROLS §6.
Under the null, leakage inflates calls. Under a planted alternative missing
support and reversed keys suppress recovery. Refuse mismatched provenance,
unsafe atoms and unverified clocks. Hold a failed arm, keep its siblings.
A qualified control only admits its own next step, never a release.
"""
from .week20_gate import *
import pandas as pd
FILES=DEF
HUMAN=False
PEAK=1
def review(args):
    k,=args
    need(k in ('c1','urai'),'Source')
    return dict(bind=admissible(k),cal=completed('choice-'+k)['eligible'])
def check(f,cols):
    v=f[f[cols[0]].notna()]
    return dict(complete_choice={t: sorted(set(v[t].dropna().astype(float)))for t in cols},
                missing_choice_feedback=sorted(set(f.loc[f[cols[0]].isna(),'correct'].dropna().astype(float))))
def fixture():
    f=pd.DataFrame(dict(choice=[0,1,None],correct=[1,0,-1]))
    return check(f,list(f))==dict(complete_choice=dict(choice=[0,1],correct=[0,1]),missing_choice_feedback=[-1])
def execute(d,rec):
    k,=rec['args']
    p,=[pin(e) for e in entries(k) if e['path'].endswith('/df.csv' if k=='c1' else '/2ifc_data_allsj.csv')]
    cols=('choice correct stimulus' if k=='c1' else 'resp correct stim').split()
    f=pd.read_csv(p,usecols=cols)
    need(all(f[c].nunique()<=8 for c in cols),'Not categories')
    return dict(schema=check(f,cols),human_fold=False,release=False)
