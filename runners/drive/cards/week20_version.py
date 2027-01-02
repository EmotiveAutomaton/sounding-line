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
from .week20_source import entries,pin,history
FILES=DEF
HUMAN=False
PEAK=1
def review(args):
    need(args==['c1'],'scope')
    return dict(bind=admissible('c1'),receipt=sha(LOCAL.parent/'WASH_KEY_RECEIPT.json'))
def verify(f):
    codes=f.version.fillna('').str.strip().str.upper()
    mapping=read(LOCAL.parent/'WASH_KEY_RECEIPT.json')['c1']['version_to_drug_then_sr_mapping']
    check=sum(int(((codes==s)&((f.drug!=i)|(f.sr_mapping!=j))).sum()) for s,(i,j) in mapping.items())
    valid=codes.isin(mapping)
    return dict(unknown=int((~valid & (codes!='')).sum()),missing=int((codes=='').sum()),conflict=check,
                retained=int(valid.sum()),whole=bool(set(f.subject_id)==set(f.subject_id[valid]) and
                f[valid].groupby('subject_id').drug.nunique().eq(2).all()))
def fixture():
    f=pd.DataFrame(dict(version=['A','B','C','D',None,'E'],drug=[0,1,1,1,1,1],sr_mapping=[0,0,1,1,1,1],subject_id=[1]*6))
    return verify(f)==dict(unknown=1,missing=1,conflict=1,retained=4,whole=True)
def execute(d,rec):
    p,=[pin(e) for e in entries('c1') if e['path'].endswith('/df.csv')]
    f=pd.read_csv(p,usecols=['version','subject_id','drug','sr_mapping'])
    v=verify(f)
    return dict(**v,human_fold=False,release=False,eligible=bool(not v['unknown'] and not v['conflict'] and v['whole']))
