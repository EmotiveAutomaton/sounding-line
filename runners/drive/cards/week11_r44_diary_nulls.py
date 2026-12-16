"""
DESIGN CHECK (2026-12-16) · Round 44 historical controls.
Lessons read: sections 2–5, L73 and L132. Compare each frozen interval
with the absolute 95th percentile under broken alignment. A stable effect
can clear either boundary. Full inclusion is gone, overlap is inconclusive.
Changing the eligible roster or splitting a response vector can narrow the
reference and favour retention. Check exact support and replay before use.
"""

import numpy as np
from runners.stage14.common import atomic, now, read


def draw(parent, d):
    key = parent.split('-')[3].lower()
    operator = {'ld3': solitary, 'ld1': paired, 'lb1': weekly,
                'lb3': parent_diary, 'lb2': interactions, 'lb4': other, 'lb6': other}[key]
    panels, bank = operator(parent, d)
    return panels, np.asarray(bank).reshape(200, len(panels))


def solitary(unit, d):
    from .week11_topup_audit_ld3 import OLD, runtime, source, ld3, exchange_groups, moved_indices, panel_record
    plan=read(OLD/'PLAN.json'); cfg,path=runtime.validate('LD3',plan['inputs'],plan['config'])
    projection=source.source_projection('0057',path,cfg['source_pin'],cfg['missing_tokens'],lambda:None,'LD3')
    feelings=ld3.feeling_names('0057')
    y=np.column_stack([projection.values[name] for name in feelings])
    groups=exchange_groups(projection.units,y)
    slices=[np.flatnonzero(projection.units==i) for i in range(projection.people)]
    def fit(idx):
        people=[]
        for rows in slices:
            ratings={name:projection.values[name][rows] for name in ld3.ACTIVITY}
            ratings.update({name:y[idx[rows],j] for j,name in enumerate(feelings)})
            people.append(dict(source_ordinals=projection.ordinals[rows],ratings=ratings))
        prepared=ld3.prepare_from_people('0057',people,projection.counts,lambda:None)
        return ld3.evaluate(prepared,None,lambda:None)
    prior=read(OLD/'output/execute/ENGINE_RESULT.json')['metrics']
    keys=sorted(prior)
    panels=[panel_record(k,prior[k]) for k in keys]
    observed=fit(np.arange(len(y)))
    if set(observed)!=set(keys) or not np.allclose([observed[k] for k in keys],[prior[k]['estimate'] for k in keys],atol=1e-9,rtol=0):
        raise ValueError('A frozen LD3 contrast or table entry did not replay')
    bank=[]
    for i in range(200):
        moved=moved_indices(len(y),groups,np.random.default_rng([0,i+1]))
        result=fit(moved)
        bank.append([result[k] for k in keys])
        atomic(d/'AUDIT_PROGRESS.json',dict(at=now(),completed_deals=i+1,target=200))
    if not np.isfinite(bank).all():raise ValueError('Undefined permutation fit')
    return panels, bank


def paired(unit, d):
    from .week11_topup_audit_ld1 import OLD, KEY, runtime, ld1, estimate, deal
    p=read(OLD/'PLAN.json')
    cfg,path=runtime.validate('LD1',p['inputs'],p['config'])
    data=ld1.prepare('0056',path,cfg['source_pin'],cfg['missing_tokens'],lambda:None)
    target=data.panels['outputs'][KEY]
    i=target[0][0]
    if target!=((i,'O','ashamed','delta'),(i,'O','sad','delta')):raise ValueError('Changed LD1 contrast')
    model=data.panels['models'][i];n=len(model.units)
    groups=[np.flatnonzero(model.units==k) for k in np.unique(model.units)]
    prior=read(OLD/'output/execute/ENGINE_RESULT.json')['metrics'][KEY]
    counts=np.ones(data.people);obs=estimate(model,np.arange(n),counts)
    if (n,len(groups))!=(prior['eligible_prompts'],prior['eligible_people']) or not np.isclose(obs,prior['estimate'],atol=1e-9,rtol=0):
        raise ValueError('Frozen LD1 roster or primary estimate failed replay')
    bank=[]
    for j in range(200):
        bank.append(estimate(model,deal(groups,n,np.random.default_rng([0,j+1])),counts))
        atomic(d/'AUDIT_PROGRESS.json',dict(at=now(),completed_deals=j+1,target=200))
    if not np.isfinite(bank).all():raise ValueError('Undefined LD1 control')
    panels=[dict(panel='0056',contrast=KEY,estimate=obs,interval=prior['interval'], people=len(groups),occasions=n)]
    return panels, bank


def weekly(unit, d):
    from .week11_topup_audit_lb1 import OLD, operator, runtime, layout, permutations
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
        idx=permutations.moved_indices(len(y),groups,np.random.default_rng([0,j+1]))
        for name,(rows,cols) in rc.items():data.panels[name].y=y[np.ix_(idx[rows],cols)]
        result=operator.evaluate(data,None,lambda:None)
        bank.append([result[k] for k in keys])
        atomic(d/'AUDIT_PROGRESS.json',dict(at=now(),completed_deals=j+1,target=200))
    return panels, bank


def parent_diary(unit, d):
    from .week11_topup_audit_lb3 import OLD, operator, runtime, shared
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
        idx=shared.permutations.moved_indices(len(y),groups,np.random.default_rng([0,j+1]))
        for name,(rows,cols) in rc.items():data.panels[name].y=y[np.ix_(idx[rows],cols)]
        values=operator.evaluate(data,None,lambda:None);bank.append([values[k] for k in keys])
        atomic(d/'AUDIT_PROGRESS.json',dict(at=now(),completed_deals=j+1,target=200))
    return panels, bank


def interactions(unit, d):
    from .week11_topup_audit_lb2 import MEMBERS, predecessor, runtime, operator, control
    m=MEMBERS[unit];old=predecessor(m);p=read(old/'PLAN.json');ins=p['inputs']
    cfg=runtime.validate(ins,p['config'])
    data=operator.prepare(m,ins['source_path'],cfg['source_pin'],cfg['missing_tokens'],lambda:None)
    panel=data.panels['interactions'];paired=panel.y.copy()
    groups=control.permutations.exchange_groups(panel.units,paired)
    row=operator.source.MEMBERS[m].row;keys=['row/'+row,'linear_sensitivity/'+row]
    prior=read(old/'output/execute/ENGINE_RESULT.json')['metrics'];obs=operator.evaluate(data,None,lambda:None)
    panels=[]
    for k in keys:
        orig=prior[k]
        if not np.isclose(obs[k],orig['estimate'],atol=1e-9,rtol=0) or (len(np.unique(panel.units)),len(paired))!=(orig['people'],orig['rows']):
            raise ValueError('Original point or eligible roster differs: '+k)
        panels.append(dict(panel=m,contrast=k,estimate=obs[k],interval=orig['interval'],people=orig['people'],occasions=orig['rows']))
    bank=[]
    for j in range(200):
        idx=control.permutations.moved_indices(len(paired),groups,np.random.default_rng([0,j+1]))
        panel.y=paired[idx]
        vals=operator.evaluate(data,None,lambda:None);bank.append([vals[k] for k in keys])
        atomic(d/'AUDIT_PROGRESS.json',dict(at=now(),completed_deals=j+1,target=200))
    return panels, bank


def other(unit, d):
    from .week11_topup_audit_lb46 import UNITS, audit, runtime, operator, layout, moved
    card,m=UNITS[unit];old=audit.ROOT.parent/f'drive-week6-20261115/{card}-rows-{m}-full-20261120'
    p=read(old/'PLAN.json');ins=p['inputs'];cfg=runtime.validate(ins,p['config'])
    src=operator.source.load(m,ins['source_path'],cfg['source_pin'],cfg['missing_tokens'],lambda:None)
    rows,groups=layout(m,src);keys=['row/'+k for k in operator.ROWS[m]]
    base=operator.build(m,src);obs=operator.evaluate(base,None,lambda:None)
    verify=operator.evaluate(base,None,lambda:None,verify=True)
    prior=read(old/'output/execute/ENGINE_RESULT.json')['metrics'];panels=[]
    for k in keys:
        orig=prior[k]
        if (not np.allclose([obs[k],verify[k]],orig['estimate'],atol=1e-9,rtol=0)
                or (len(groups),len(rows))!=(orig['people'],orig['rows'])):raise ValueError('Frozen point, replay or support differs: '+k)
        panels.append(dict(panel=m,contrast=k+' '+orig['label'],estimate=obs[k],interval=orig['interval'],
                           people=orig['people'],occasions=orig['rows'],direction=orig['direction']))
    bank=[]
    for j in range(200):
        changed=moved(m,src,rows,groups,np.random.default_rng([0,j+1]))
        values=operator.evaluate(operator.build(m,changed),None,lambda:None)
        bank.append([values[k] for k in keys])
        atomic(d/'AUDIT_PROGRESS.json',dict(at=now(),completed_deals=j+1,target=200))
    return panels, bank
