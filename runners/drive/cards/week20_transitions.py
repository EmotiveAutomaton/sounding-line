"""Stage 15 Week 20, amendments MX through NC.
DESIGN CHECK (2026-12-29)
Lessons read: LESSONS §§2, 3, 4 and 5, CONTROLS §6.
Under the null, leakage inflates calls. Under a planted alternative missing
support and reversed keys suppress recovery. Refuse mismatched provenance,
unsafe atoms and unverified clocks. Hold a failed arm, keep its siblings.
A qualified control only admits its own next step, never a release.
"""
import numpy as np
import pandas as pd
from pathlib import Path
from .week20_source import BASE, LOCAL, entries, path, pin, read, tick, need, completed, history, controls, sha
from .week20_align import LOCK, SUPPORT, FILES as ALIGN, pst
FILES=ALIGN+['week20_align.py']
HUMAN=False
PEAK=2
def review(args):
    need(args==['ds003987'] and sha(path(SUPPORT))==LOCK,'Scope')
    return dict(receipt=LOCK,structure=completed('codes02')['checks'],raw=[e['sha256'] for e in entries(args[0])])
def fixture():
    x=np.array([31,34,32,31,35,39])
    t=np.arange(6)
    n,ix=pst(x,np.zeros(6),np.array([0,1,1,3,4,5]))
    return controls() and ix.tolist()==[3] and len(pst(x,np.array([1,1,2,2,2,3]),t)[1])==0
def execute(d,rec):
    e,=[e for e in entries('ds003987') if e['path'].endswith('events.tsv')]
    f=pd.read_csv(pin(e),sep='\t',usecols=['participant_id','file_index','onset','value','source_row'])
    v=f.value.to_numpy(int);file=f.file_index.to_numpy()
    need(v.min()>=65280 and v.max()<=65535,'Changed code type')
    q,good=pst(v,file,f.onset.to_numpy())
    need(q['complete']==rec['parameters']['structure']['complete'],'Changed projection')
    ids=f.participant_id
    u=set(ids);possible=set(ids[v%256==31]);timed=set(ids.iloc[good])
    # Relax the clock only to establish the upper bound on support. Never
    # derive outcomes for the ambiguous transitions, never shift a response.
    c=np.flatnonzero(v%256==31)
    a=c[c+2<len(v)]
    matches=a[np.isin(v[a+1]%256,[34,35])&np.isin(v[a+2]%256,[32,39])&(file[a]==file[a+2])]
    eligible=set(ids.iloc[matches])
    return dict(release=False,human_fold=False,whole_size=len(u),all_have_pairs=possible==u,
       upper_form_valid=history(u,[u],[eligible]),strict_form_valid=history(u,[u],[timed]),
       would_ties_restore=eligible!=timed,missing_feedback_rule=True,cash_stakes_verified=False)
