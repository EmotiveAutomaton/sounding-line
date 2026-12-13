"""Use only the saved eligible T21 result for the registered longitudinal comparison.

DESIGN CHECK (2026-12-12). Lessons read: LESSONS sections 2, 3 and 5.
Gates, null/alternative/direction: under the null, interleaved and chronological
halves give equal repeat. Under the alternative the chronological repeat is lower.
Failure direction: a shorter later half can increase the drop without genuine
learning. Verdict bands per arm, exhaustive: above the source margin with a
positive interval is met, wholly below is missed, overlapping is could not say,
and absent second halves are void. A closed parent is never run.
"""
from runners.stage14.common import read
from . import week11_topup_worlds as worlds
from .week11_topup_gear import ROOT


def eligible(r):
    return r['panels']['all-features']['readings']['a']['verdict']=='met'


def design(u):
    if u=='T23-dial-0057':
        from . import week11_topup_dial
        return week11_topup_dial.design()
    diary=u.split('-')[-1]
    if diary not in ('0056','0057') or u!='T23-drift-'+diary:raise ValueError(u)
    parent=ROOT/('T21-'+diary)/'execute_SUMMARY.json'
    if not eligible(read(parent)):raise ValueError('This diary did not open the drift branch')
    return dict(source='T21 two day-splits on the corresponding diary',operations=['execute'],peak=.2,cap=300,
                requires=['T21-'+diary,'T21-cal-'+diary],inputs=[parent,*worlds.provenance('weights')])


def fixture():
    assert not eligible({'panels':{'all-features':{'readings':{'a':{'verdict':'undecided'}}}}})
    return {'requires_source_qualified_personal_split':True}


def run(u,d,mode):
    if u=='T23-dial-0057':
        from . import week11_topup_dial
        return week11_topup_dial.run(u,d)
    k=u[-4:];source=read(ROOT/('T21-'+k)/'execute_SUMMARY.json')
    if not eligible(source):raise ValueError('Closed branch')
    panel=source['panels']['all-features'];m=source['margins']['m_drop']
    v=worlds.operator('weights').verdict(panel,'drifts',m=m)
    c=read(ROOT/('T21-cal-'+k)/'execute_SUMMARY.json')
    lines=(ROOT/('T21-cal-'+k)/c['table']).read_text('utf8').splitlines()
    rates={}
    for line in lines:
        f=line.split('\t')
        if len(f)>4 and f[1]=='met at margin' and f[2] in ('DRIFT_SLOW','DRIFT_FAST'):
            rates[f[2]]=float(dict(zip(f[3::2],f[4::2]))['drop'])
    if set(rates)!={'DRIFT_SLOW','DRIFT_FAST'}:raise ValueError('Missing drift calibration')
    worlds.summary(d,u,drop=panel['outcomes']['int_pleasure']['drop'],reading=v,m_drop=m,
                   people=panel['counts']['people'],interactions=panel['counts']['rows'],
                   power='At this source size the slow and fast planted drifts were detected in '+str(round(20*rates['DRIFT_SLOW']))+' and '+str(round(20*rates['DRIFT_FAST']))+' of 20 simulated diaries.',
                   limit='Day splits use the available observation span. Short diaries have little power for gradual drift.')


check=worlds.check
