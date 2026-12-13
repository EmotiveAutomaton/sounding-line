"""Round 43 audit of the five frozen parent-diary contrasts on 0072.

Apply one within-parent permutation to the joint daily outcome vector while
holding panel predictors, their day alignment and each set of eligible rows
fixed. The original estimates and counts must reproduce before shuffling.
References are pointwise and require 200 defined fits. No child or parent
record is written to the return.
"""
from pathlib import Path
import numpy as np
from runners.stage14.common import atomic,filehash,now,read
from . import week6_lb3_panel_v1 as operator,week6_lb3_run_v1 as runtime
from . import week11_topup_audit_lb1 as shared,week11_topup_worlds as worlds
from . import week11_topup_taud as audit

UNIT='TAUD-S15-W6-LB3-0072-20261120'
OLD=audit.ROOT.parent/'drive-week6-20261115/LB3-rows-0072-full-20261120'


def fixture():
    shared.fixture()
    from types import SimpleNamespace as NS
    units=np.repeat([0,1],6);x=np.arange(12,dtype=float);y=x*2;z=x*3
    y[2]=np.nan;z[4]=np.nan
    source=NS(units=units,values=dict(x=x,y=y,z=z))
    panels={}
    for name,cols in [('pair',('y','z')),('single',('y',))]:
        a=np.column_stack([source.values[c] for c in cols]);mask=np.isfinite(a).all(axis=1)
        panels[name]=NS(outcomes=cols,predictors=('x',),x=x[mask,None],y=a[mask],units=units[mask])
    _,rc,_=shared.layout(source,NS(panels=panels))
    if len(rc['pair'][0])!=10 or len(rc['single'][0])!=11:raise ValueError('Lost panel-specific eligibility')


def design(unit):
    if unit!=UNIT:raise ValueError(unit)
    fixture();t=read(OLD/'COMPLETE.json');p=read(OLD/'PLAN.json')
    if t['status']!='COMPLETE' or not t['fresh_process_verified']:raise ValueError('Original LB3 proof')
    cfg=p['config']['panel_config'];ins=p['inputs']
    pins={OLD/'COMPLETE.json':filehash(OLD/'COMPLETE.json'),OLD/'PLAN.json':t['outputs']['PLAN.json'],
          OLD/'output/execute/ENGINE_RESULT.json':t['outputs']['output/execute/ENGINE_RESULT.json'],
          Path(ins['source_admission_path']):ins['source_admission_sha256'],Path(ins['source_path']):cfg['source_pin']['sha256']}
    pins.update({Path(k):v for k,v in p['pins'].items() if k.endswith('.py') and Path(k).name.startswith(('week6_lb','week6_ld','week6_lattice'))})
    return dict(source='OpenESM 0072, five frozen parent-diary comparisons',peak=2.5,cap=7200,
                operations=['execute'],requires=['TAUD-class'],inputs=[*pins,Path(__file__),Path(shared.__file__),Path(shared.permutations.__file__),Path(audit.__file__).with_name('week11_topup_audit_fit.py')],expected=pins)


def run(unit,d):
    p=read(OLD/'PLAN.json');ins=p['inputs'];cfg=runtime.validate(ins,p['config'])
    source=operator.source.load(ins['source_path'],cfg['source_pin'],cfg['missing_tokens'],lambda:None)
    data=operator.build(source);y,rc,groups=shared.layout(source,data)
    prior=read(OLD/'output/execute/ENGINE_RESULT.json')['metrics'];obs=operator.evaluate(data,None,lambda:None)
    keys=['row/'+k for k in operator.COMPARE];panels=[]
    for k in keys:
        row=prior[k];panel=data.panels[operator.COMPARE[k[4:]][0]]
        if not np.isclose(obs[k],row['estimate'],atol=1e-9,rtol=0) or (len(np.unique(panel.units)),len(panel.units))!=(row['people'],row['rows']):
            raise ValueError('Frozen parent-diary point or support differs: '+k)
        panels.append(dict(panel='0072',contrast=k+' '+row['label'],estimate=obs[k],interval=row['interval'],people=row['people'],occasions=row['rows']))
    bank=[]
    for j in range(200):
        idx=shared.permutations.moved_indices(len(y),groups,np.random.default_rng([43,j+1]))
        for name,(rows,cols) in rc.items():data.panels[name].y=y[np.ix_(idx[rows],cols)]
        values=operator.evaluate(data,None,lambda:None);bank.append([values[k] for k in keys])
        atomic(d/'AUDIT_PROGRESS.json',dict(at=now(),completed_deals=j+1,target=200))
    shared.bands(bank,panels,200)
    worlds.summary(d,unit,panels=panels,deals=200,reading='could not say',
                   limit='The events and feelings share a day and reporter. The conditional shuffle keeps the recorded predictors fixed. No matched source-sized null simulation was identified.')
