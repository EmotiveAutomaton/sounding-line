"""Round 43 control for the seven frozen LB1 student-diary contrasts.

Move one joint outcome vector within person and availability pattern. Use the
same permutation for every overlapping panel. Keep the registered predictors,
including their observed lags, fixed. This conditional reference does not
simulate a time series. Replay all seven unpermuted estimates before shuffling.
"""
from pathlib import Path
import numpy as np
from runners.stage14.common import atomic,filehash,now,read
from . import week6_lb1_panel_v1 as operator, week6_lb1_run_v1 as runtime
from . import week11_topup_audit_ld3 as permutations
from . import week11_topup_worlds as worlds, week11_topup_taud as audit

UNIT='TAUD-S15-W6-LB1-0060-20261120'
OLD=audit.ROOT.parent/'drive-week6-20261115/LB1-rows-0060-full-20261120'


def layout(source,data):
    names=sorted({name for panel in data.panels.values() for name in panel.outcomes})
    y=np.column_stack([source.values[k] for k in names])
    selections={}
    for name,panel in data.panels.items():
        raw=source.later if name=='opportunity_lag' else np.arange(len(source.units))
        x=np.column_stack([source.values[k[6:]][source.earlier] if k.startswith('prior_')
                           else source.values[k][raw] for k in panel.predictors])
        columns=[names.index(k) for k in panel.outcomes]
        ok=np.isfinite(x).all(axis=1)&np.isfinite(y[raw][:,columns]).all(axis=1)
        rows=raw[ok]
        if not (np.array_equal(panel.units,source.units[rows]) and np.array_equal(panel.x,x[ok])
                and np.array_equal(panel.y,y[np.ix_(rows,columns)])):
            raise ValueError('Original LB1 row alignment differs: '+name)
        selections[name]=(rows,columns)
    return y,selections,permutations.exchange_groups(source.units,y)


def bands(bank,panels,target):
    values=np.asarray(bank,dtype=float)
    if values.shape!=(target,len(panels)):raise ValueError('Incomplete LB1 bank')
    for panel,column in zip(panels,values.T,strict=True):
        n=int(np.isfinite(column).sum())
        panel.update(defined_deals=n,undefined_deals=target-n,null95=np.quantile(column,[.025,.975]) if n==target else [])


def fixture():
    examples=[{},{}];bands([[0.,None],[1.,1.]],examples,2)
    if examples[0]['defined_deals']!=2 or len(examples[0]['null95'])!=2 or examples[1]!={'defined_deals':1,'undefined_deals':1,'null95':[]}:
        raise ValueError('Incomplete control must retain counts and withhold its band')
    from types import SimpleNamespace as NS
    u=np.repeat([0,1],6); val=np.arange(12,dtype=float)
    x=val*2; y=val+10; z=val+20;z[3]=np.nan
    source=NS(units=u,values=dict(x=x,y=y,z=z),earlier=np.array([0,1,6,7]),later=np.array([1,2,7,8]))
    a=np.flatnonzero(np.isfinite(z));b=source.later
    panels={'now':NS(outcomes=('y','z'),predictors=('x',),x=x[a,None],y=np.column_stack((y[a],z[a])),units=u[a]),
            'opportunity_lag':NS(outcomes=('y',),predictors=('prior_x',),x=x[source.earlier,None],y=y[b,None],units=u[b])}
    arr,rc,g=layout(source,NS(panels=panels))
    idx=permutations.moved_indices(len(u),g,np.random.default_rng(43))
    if not (np.array_equal(u,u[idx]) and np.array_equal(np.isnan(arr),np.isnan(arr[idx]))
            and np.array_equal(rc['opportunity_lag'][0],b) and not np.array_equal(idx,np.arange(len(u)))):
        raise ValueError('Constructed cross-panel or lag alignment failed')


def design(unit):
    if unit!=UNIT+'-repair1':raise ValueError(unit)
    fixture(); t=read(OLD/'COMPLETE.json');p=read(OLD/'PLAN.json')
    if t['status']!='COMPLETE' or not t['fresh_process_verified']:raise ValueError('Original LB1 proof')
    cfg=p['config']['panel_config'];ins=p['inputs']
    pins={OLD/'COMPLETE.json':filehash(OLD/'COMPLETE.json'),OLD/'PLAN.json':t['outputs']['PLAN.json'],
          OLD/'output/execute/ENGINE_RESULT.json':t['outputs']['output/execute/ENGINE_RESULT.json'],
          Path(ins['source_admission_path']):ins['source_admission_sha256'],Path(ins['source_path']):cfg['source_pin']['sha256']}
    pins.update({Path(k):v for k,v in p['pins'].items() if k.endswith('.py') and Path(k).name.startswith(('week6_lb','week6_ld','week6_lattice'))})
    old=audit.ROOT/UNIT
    cost=read(old/'COST.json');used=cost['charged_cpu_seconds']
    if not (read(old/'FAILED.json')['unit']==UNIT and read(old/'AUDIT_PROGRESS.json')['completed_deals']==200
            and 0<used<7200 and read(old/'EXECUTE_JOB_USAGE.json')['cpu_seconds']==used
            and cost['reservation_sha256']==filehash(old/'RESERVATION.json')):raise ValueError('Prior LB1 cost or terminal')
    for n in ('FAILED.json','COST.json','RESERVATION.json','EXECUTE_JOB_USAGE.json','LOCAL_REVIEW.json','AUDIT_PROGRESS.json'):
        pins[old/n]=filehash(old/n)
    return dict(source='OpenESM 0060 frozen student-diary contrasts 11 through 17',peak=2.5,cap=int(7200-used),
                operations=['execute'],requires=['TAUD-class'],inputs=[*pins,Path(__file__),Path(permutations.__file__),Path(audit.__file__).with_name('week11_topup_audit_fit.py')],expected=pins)


def run(unit,d):
    p=read(OLD/'PLAN.json');ins=p['inputs'];cfg=runtime.validate(ins,p['config'])
    source=operator.source.load(ins['source_path'],cfg['source_pin'],cfg['missing_tokens'],lambda:None)
    data=operator.build(source);y,rc,groups=layout(source,data)
    keys=['row/'+k for k in operator.REGISTRY]
    prior=read(OLD/'output/execute/ENGINE_RESULT.json')['metrics']
    obs=operator.evaluate(data,None,lambda:None)
    panels=[]
    for k in keys:
        row=prior[k];panel=data.panels[operator.REGISTRY[k[4:]][0]]
        if not np.isclose(obs[k],row['estimate'],atol=1e-9,rtol=0) or (len(np.unique(panel.units)),len(panel.units))!=(row['people'],row['rows']):
            raise ValueError('Frozen point or support differs: '+k)
        panels.append(dict(panel='0060',contrast=k+' '+row['label'],estimate=obs[k],interval=row['interval'],people=row['people'],occasions=row['rows']))
    bank=[]
    for j in range(200):
        idx=permutations.moved_indices(len(y),groups,np.random.default_rng([43,j+1]))
        for name,(rows,cols) in rc.items():data.panels[name].y=y[np.ix_(idx[rows],cols)]
        result=operator.evaluate(data,None,lambda:None)
        bank.append([result[k] for k in keys])
        atomic(d/'AUDIT_PROGRESS.json',dict(at=now(),completed_deals=j+1,target=200))
    bands(bank,panels,200)
    worlds.summary(d,unit,panels=panels,deals=200,reading='could not say',
                   limit='These pointwise references keep the observed lagged predictors fixed. They do not reproduce serial dependence. No matching source-sized null simulation was identified.')
