"""Whole-person diary audit of registered LB4 and LB6 within-person slopes.

Move only the registered outcome within the person's matched prompts. Keep
the joint predictors, their missingness, the participant roster and the
original native standardization. Execute each member separately. A pointwise
reference requires 200 defined fits. The partner-frequency table on 0076 is
outside the registered stress contrast.
"""
from pathlib import Path
import numpy as np
from runners.stage14.common import atomic,filehash,now,read
from . import week6_lb456_panel_v1 as operator,week6_lb456_run_v1 as runtime
from . import week11_topup_audit_lb1 as control,week11_topup_worlds as worlds
from . import week11_topup_taud as audit

UNITS={f'TAUD-S15-W6-{c}-{m}-20261120':(c,m) for c,m in
       [('LB4','0070'),('LB4','0076'),('LB6','0063')]}
LIMIT={'0070':'The student rated both the occasion and their feelings. Sampling included sensor-triggered prompts.',
       '0076':'Stress and playfulness are self-reports. The choice of partner and which encounters were reported may matter.',
       '0063':'Appreciation was rated in company. The same worker appraised the task, their feelings and their surroundings.'}


def layout(member, projection):
    ids,n,values,counts=projection
    cols=operator.FIELDS[member]
    rows=np.flatnonzero(np.isfinite(np.column_stack([values[k] for k in cols])).all(axis=1))
    groups=[np.flatnonzero(ids[rows]==p) for p in np.unique(ids[rows])]
    return rows,groups


def moved(member,projection,rows,groups,rng):
    ids,n,values,counts=projection
    idx=control.permutations.moved_indices(len(rows),groups,rng)
    target=operator.FIELDS[member][0]
    y=values[target].copy();y[rows]=values[target][rows[idx]]
    return ids,n,{**values,target:y},counts


def fixture():
    rng=np.random.default_rng(731)
    for card,m in UNITS.values():
        ids=np.repeat(np.arange(22),20);cols=operator.FIELDS[m]
        values={k:rng.normal(size=len(ids)) for k in cols}
        first,term=cols[:2];values[first]=values[term]+rng.normal(0,.05,len(ids))
        values[term][1]=np.nan;values[first][2]=np.nan
        if m=='0076':
            values.update(interaction_frequency=np.arange(len(ids))%5,interaction_meaningful=rng.normal(size=len(ids)))
        src=(ids,22,values,{});rows,groups=layout(m,src)
        alt=moved(m,src,rows,groups,np.random.default_rng(43))
        if len(rows)!=len(ids)-2 or not np.array_equal(np.isnan(values[first]),np.isnan(alt[2][first])):raise ValueError('Changed panel eligibility')
        if not np.array_equal(values[first][[1,2]],alt[2][first][[1,2]],equal_nan=True):raise ValueError('Changed excluded occasions')
        if any(alt[2][k] is not values[k] for k in cols[1:]):raise ValueError('Moved a predictor')
        for group in groups:
            use=rows[group]
            if not np.array_equal(np.sort(values[first][use]),np.sort(alt[2][first][use])):raise ValueError('Cross-person movement')
        key='row/'+next(iter(operator.ROWS[m]))
        before=operator.evaluate(operator.build(m,src),None,lambda:None)[key]
        after=operator.evaluate(operator.build(m,alt),None,lambda:None)[key]
        if not (before>.9 and abs(after)<.3):raise ValueError('Constructed positive slope or its shuffled control failed')


def design(unit):
    card,m=UNITS[unit];fixture();old=audit.ROOT.parent/f'drive-week6-20261115/{card}-rows-{m}-full-20261120'
    t=read(old/'COMPLETE.json');p=read(old/'PLAN.json');cfg=p['config']['panel_config'];ins=p['inputs']
    if (t['status']!='COMPLETE' or not t['fresh_process_verified'] or cfg['member']!=m or cfg['card']!=card):
        raise ValueError('Original study or member differs')
    pins={old/'COMPLETE.json':filehash(old/'COMPLETE.json'),old/'PLAN.json':t['outputs']['PLAN.json'],
          old/'output/execute/ENGINE_RESULT.json':t['outputs']['output/execute/ENGINE_RESULT.json'],
          Path(ins['source_admission_path']):ins['source_admission_sha256'],Path(ins['source_path']):cfg['source_pin']['sha256']}
    pins.update({Path(k):v for k,v in p['pins'].items() if k.endswith('.py') and Path(k).name.startswith(('week6_lb','week6_ld','week6_lattice'))})
    return dict(source=f'OpenESM {m}, original complete-case {card} diary panel',peak=2.5,cap=7200,
                operations=['execute'],requires=['TAUD-class'],inputs=[*pins,Path(__file__),Path(control.__file__),
                Path(control.permutations.__file__),Path(worlds.__file__),Path(audit.__file__).with_name('week11_topup_audit_fit.py')],expected=pins)


def run(unit,d):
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
        changed=moved(m,src,rows,groups,np.random.default_rng([43,j+1]))
        values=operator.evaluate(operator.build(m,changed),None,lambda:None)
        bank.append([values[k] for k in keys])
        atomic(d/'AUDIT_PROGRESS.json',dict(at=now(),completed_deals=j+1,target=200))
    control.bands(bank,panels,200)
    worlds.summary(d,unit,panels=panels,deals=200,reading='could not say',
                   limit=LIMIT[m]+' No matched source-sized null simulation was identified. The reference is pointwise and supplies no calibrated exclusion margin.')
