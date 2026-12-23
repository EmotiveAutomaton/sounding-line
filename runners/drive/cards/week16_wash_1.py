"""Stable-state patient support. The pre-lag count is an upper bound.
DESIGN CHECK (2026-12-22)
Lessons read: LESSONS sections 3 to 5 and CONTROLS section 1.
Gates, null/alternative/direction: under the null and under the alternative
require complete records and intact clusters. Failure in either direction
can create a false positive by leakage or a false negative by mispairing.
Verdict bands per arm, exhaustive: withhold unsupported or ambiguous fields,
quarantine failed checks, otherwise retain audited structure only.
"""
import pandas as pd
from . import week16_audit as audit
from .week15 import require

ITEMS='slowness walk_well mobility_well act_problemless cheerful relaxed'.split()
STATE='parkinson_onoff'


def path():
    return audit.source('openesm-0014','*.tsv')


def inputs(u):
    return audit.registered('WASH-bind',[path()])


def counts(df):
    patients=df.id.nunique()
    a=df.dropna(subset=ITEMS+['id',STATE,'beep_start'])
    stable=a.loc[a[STATE].isin([1,3])]
    mat=stable.groupby(['id',STATE]).size().unstack(fill_value=0).reindex(columns=[1,3],fill_value=0)
    return dict(patients=int(patients),complete=len(a),stable=len(stable),
                off=int(mat[1].sum()),on=int(mat[3].sum()),
                both=int((mat.min(axis=1)>0).sum()),five_both=int((mat.min(axis=1)>=5).sum()))


def fixture(u):
    df=pd.DataFrame({'id':[1]*11+[2]*10,STATE:[1]*4+[2]*2+[3]*5+[1]*5+[3]*5,'beep_start':range(21)})
    df[ITEMS]=1.
    require(counts(df)['five_both']==1,'Transition inflated support')
    df.loc[11,'relaxed']=None
    require(counts(df)['five_both']==0,'Incomplete beep accepted')
    return dict(transition_excluded=True,incomplete_excluded=True)


def study():
    frame=pd.read_csv(path(),sep='\t',usecols=['id','beep_start',STATE,*ITEMS])
    support=counts(frame)
    require(support['five_both']<12,'Unexpected support. Review complete lag design before scoring')
    return audit.record(support['patients'],support,
        'Even before lag adjustment, too few patients have five complete beeps in both stable states.')


def assemble(u,d,token,replay=False):
    return audit.persist(d,token,replay,study)
