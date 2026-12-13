"""Meaning, happiness and stress in held ATUS episodes, using separate caring contrasts.

DESIGN CHECK (2026-12-12). Lessons read: LESSONS sections 2, 3 and 5, with the
registered pf_held controls. Under the null, with no within-family stress feed,
the activity-adjusted stress estimate should stay inside the simulated margin.
Under the alternative, a planted positive feed should exceed that margin on
at least 16 of 20 constructed surveys at a detectable size. Failure direction:
conditioning only on happiness can create a false positive for a positive feed.
Gates, null/alternative/direction: activity can
raise stress and meaning together under a zero within-family effect. Use
family indicators to guard that false positive. Holding happiness can also
create a positive link from nothing, so that fit is descriptive. With a real
positive feed the family-adjusted estimate should clear the source margin.
A care lift must also survive the happiness check. Read each group separately.
Verdict bands per arm, exhaustive: the operator's met, missed or could-not-say
at its source-sized margin, or void for insufficient support. The care arm
uses the registered conjunction; an opposite happiness reading stays open
unless the listed combination is met. Full-controls and companion fits describe.
"""
from pathlib import Path
import numpy as np
import pandas as pd
from runners.stage14.common import read
from . import week11_topup_survey as survey, week11_topup_worlds as worlds
from .week11_topup_gear import ROOT

BIND='T31-bind-repair1'
UNITS={'T31-cal','T31-stress','T31-care-child','T31-care-adult','T31-v2','T31-who'}


def design(u):
    if u not in UNITS:raise ValueError(u)
    p=survey.pins('T31-bind')
    return dict(source=survey.SOURCE,operations=['execute'],peak=4.,cap=70000,
                inputs=[*p,Path(survey.__file__),*worlds.provenance('held')],expected=p,
                requires=[BIND]+([] if u=='T31-cal' else ['T31-cal']))


def families(s):
    common=s.value_counts().index[0]
    return pd.get_dummies(s,dtype=float).drop(columns=common).to_numpy(),str(common)


def fixture():
    f,common=families(pd.Series(['03','05','05','10']))
    assert common=='05' and f.shape==(4,2) and not f[1].any()
    return dict(indicators=True,common_family_omitted=True)


def run(u,d,mode):
    bound=read(ROOT/BIND/'execute_SUMMARY.json')['cells']['ATUS']
    if u=='T31-cal':
        counts=bound['episodes_per_person']
        eligible=[int(n) for n,people in counts.items() if int(n)>=2 for _ in range(people)]
        settings=dict(PF_P=bound['people_two_or_more'],PF_E=int(np.median(eligible)))
        worlds.summary(d,u,**worlds.run_world('held',d,settings));return
    f=survey.episodes(); op=worlds.operator('held')
    m=read(ROOT/'T31-cal/execute_SUMMARY.json')['margins']
    settings=dict(within=True,B=1000,n_shuffle=200,seed=0)
    def fit(y,x,covars=None):
        return op.run(f[y],f[x].to_numpy(dtype=float),f.person,covars=covars,**settings)
    def care(name):
        r=fit('WUMEANING',name,f.WUHAPPY);h=fit('WUHAPPY',name)
        full=fit('WUMEANING',name,[f[c] for c in ['WUHAPPY','WUSAD','WUPAIN','WUTIRED','WUSTRESS']])
        lift=op.verdict(r,'above',m=m['m_lift'],which='held')['verdict']
        happy=op.verdict(h,'above',which='plain')['verdict'];less=op.verdict(h,'below',which='plain')['verdict']
        word='met' if lift=='met' and happy!='met' and happy!='void' else 'could not say'
        if lift=='missed' and all(v not in ('met','void') for v in (happy,less)):word='missed'
        return dict(meaning=r,happiness=h,full_controls=full,reading=word)
    if u=='T31-stress':
        c,reference=families(f.family)
        r=fit('WUMEANING','WUSTRESS',c)
        panels=dict(family=r,omitted_family=reference,with_happy=fit('WUMEANING','WUSTRESS',f.WUHAPPY),
                    reading=op.verdict(r,'above',m=m['m_family'],which='held'),
                    opposite=op.verdict(r,'below',m=m['m_family'],which='held'))
    elif u=='T31-v2':panels={'v2':fit('WUHAPPY','WUMEANING',[f.WUTIRED,f.WUSTRESS])}
    elif u=='T31-who':panels={c:care(c) for c in ('child_present','partner_present')}
    else:panels={u:care(u.split('-')[-1])}
    worlds.summary(d,u,margins=m,panels=panels,limit='Unweighted episodes are observational. Activity family and the people present cannot identify why an episode felt meaningful.')


check=worlds.check
