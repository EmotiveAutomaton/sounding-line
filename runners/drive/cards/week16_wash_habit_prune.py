"""Rapid responses, devaluation and planning
DESIGN CHECK (2026-12-23)
Lessons read: LESSONS sections 2 through 5 and CONTROLS section 1.
Gates, null/alternative/direction: a broken join under the null can cause a false positive.
Reversed key order under the alternative risks a false negative.
The failure direction for a lower bound that is too high is false retention.
Check source pins, timing, labels and invented positive cases.
Verdict bands per arm, exhaustive: reject bad keys, withhold thin or
undocumented contrasts, otherwise report descriptions with no decision.
"""
import numpy as np
import pandas as pd

from . import week16_r46 as core
from .week15 import require

UNIT='WASH-habit-prune'
LIMIT='Preparation time is observed, pleasantness does not establish choice and a win by transition interaction alone cannot distinguish aversive pruning from other forms of planning.'


def inputs(u):
    require(u=='W16-'+UNIT,'Wrong operator')
    return core.inputs(u)


from pathlib import Path

H='hardwick-forced-rt-2019'
NODE='nodeap-006693-behavior'
TWO='twostep-planning-ctfzd'
LABELS=('Experiment 2 · old button · short minus long',
        'Experiment 2 · switched Correct · short minus long',
        'Experiment 2 · unchanged Correct · short minus long',
        'Experiment 2 · switched minus unchanged accuracy gap',
        'Devaluation · DevtrialOnTime · short minus long',
        'Remapping · DevtrialOnTime · short minus long',
        'NODEAP · Pleasant · change in IfDevalue gap',
        'NODEAP · Pleasant · change at IfDevalue 1',
        'NODEAP · Pleasant · change at IfDevalue 0',
        'Two-step · isStay · common minus rare win effect',
        'Two-step · isStay · average win effect')


def select(data,key,name):
    p,=[p for p in data[key] if p.name==name]
    return p


def bands(x):
    return np.select([(x>=.3)&(x<=.6),x>.6],[1,0],default=-1)


def difference(x):
    return np.array([x[0]-x[1]-x[2]+x[3],(x[0]-x[1]+x[2]-x[3])/2])


def fixture(u):
    require(bands(np.array([.299,.3,.6,.601])).tolist()==[-1,1,1,0],'Boundary')
    require(np.allclose(difference([1.,0.,1.,0.]),[0,1])
            and np.allclose(difference([1.,0.,0.,1.]),[2,0]),'Interaction')
    for a,b in [(1,2),(3,4)]:
        require(int(a==a)-int(b==a)==1 and int(a==b)-int(b==b)==-1,'Switch direction')
    return dict(first=True,band=True,transition=True)


def forced(data):
    t=pd.read_csv(select(data,H,'Experiment2.tsv'),sep='\t')
    require(len(t)==353771 and t.Subject.nunique()==14 and t.source_file.nunique()==364
            and t.groupby(['Subject','Session']).source_file.nunique().eq(1).all()
            and t.groupby('Subject').Session.nunique().eq(26).all()
            and not t.duplicated(['source_file','Trial','ResponseNum']).any(),'Clock or identity')
    x=t.loc[t.ResponseNum.eq(0)].copy()
    require(len(x)==t.groupby(['source_file','Trial']).ngroups and
            x.Correct.eq(x.ResponseButton.eq(x.TargetButton)).all(),'First response')
    keys=['Subject','Stimulus']
    old=x.loc[x.Session<25].groupby(keys).TargetButton
    require(old.nunique().eq(1).all(),'Ambiguous original key')
    x=x.loc[x.Session.isin([25,26])].merge(old.first().rename('orig'),on=keys,how='left',validate='m:1')
    require(x.orig.notna().all(),'No old target')
    x['switched']=x.orig.ne(x.TargetButton)
    x['old_key']=x.ResponseButton.eq(x.orig)
    x['fast']=bands(x.RT)
    x=x[x.fast>=0]
    g=x.groupby(['Subject','switched','fast'])[['old_key','Correct']].mean().unstack(['switched','fast'])
    def gap(k,sw):
        return g[k,sw,1]-g[k,sw,0]
    a,b=gap('Correct',True),gap('Correct',False)
    require(len(g)==14 and g.notna().all().all(),'Missing paired target bands')
    return core.averages('E2',np.column_stack([gap('old_key',True),a,b,a-b]),LABELS[:4],len(x))


def companion(data,j):
    name=['devaluation','remapping'][j]
    t=pd.read_csv(select(data,H,name+'.csv'),usecols=['worker_hash','PreptimeDev','DevtrialOnTime'])
    require(len(t)==[10800,10080][j] and t.worker_hash.nunique()==30
            and set(t.DevtrialOnTime)=={0,1},'Companion structure')
    t['fast']=bands(t.PreptimeDev)
    t=t[t.fast>=0]
    g=t.groupby(['worker_hash','fast']).DevtrialOnTime.mean().unstack()
    require(len(g)==30 and g.notna().all().all(),'Preparation support')
    return core.averages(name,(g[1]-g[0]).to_numpy()[:,None],[LABELS[4+j]],len(t))


def pleasant(data):
    x=pd.read_excel(select(data,NODE,'Pleasant_all.xlsx'))
    keys=['SubID','Sess','PrePost','IfDevalue']
    require(len(x)==572 and x.SubID.nunique()==48 and not x.duplicated(keys).any(),'Odor linkage')
    z=x.set_index(keys).Pleasant.unstack(['PrePost','IfDevalue'])
    require(z.shape[1]==4 and z.notna().all().all(),'Odor levels')
    changes=(z[2]-z[1]).groupby(level=0).mean()
    require(len(changes)==48,'Odor support')
    return core.averages('NODEAP',np.column_stack([changes[1]-changes[0],changes[1],changes[0]]),LABELS[6:9],len(x))


def twostep(data):
    root,m=core.metadata(UNIT)
    clocks=core.read(root/m[TWO]['path']/'CLOCK_CHECKS.json')
    require(clocks['unique_subID']==len(data[TWO])==189 and clocks['distinct_filename_bases']==189,'Session support')
    rows=[]
    count=0
    total=0
    for p in sorted(data[TWO]):
        cols=['isPrevRare','isPrevWin','isStay']
        x=pd.read_csv(p,usecols=['runID','trialID',*cols])
        total+=len(x)
        delta=x.groupby('runID').trialID.diff()
        require(x.runID.nunique()==3 and delta.dropna().eq(1).all(),'Trial sequence')
        y=x.loc[delta.eq(1),cols].dropna()
        require(y.isin([0,1]).all().all(),'Stay coding')
        t=y.groupby(cols[:2]).isStay.mean()
        if len(t)==4:
            rows.append(difference([t[0,1],t[0,0],t[1,1],t[1,0]]))
            count+=len(y)
    require(total==48951,'Trial count')
    return core.averages('Two-step',rows,LABELS[9:],count)


def assemble(u,d,token,replay=False):
    return core.run(u,d,token,replay,{'forced':forced,'devaluation':lambda d:companion(d,0),'remapping':lambda d:companion(d,1),
                         'pleasant':pleasant,'twostep':twostep},LABELS,LIMIT)
