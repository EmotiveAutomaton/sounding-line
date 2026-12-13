"""Audit the registered within-person interaction contrast in two independent diaries.

Keep unpleasantness and self-rated dominance fixed. Move anger and nervousness
together within each respondent's eligible interactions. Preserve the original
slider floor, product, occurrence fit and linear sensitivity. Each shuffled
quantity needs 200 defined fits for a reference band. No pooled estimate.
"""
from pathlib import Path
import numpy as np
from runners.stage14.common import atomic, filehash, now, read
from . import week6_lb2_panel_v1 as operator, week6_lb2_run_v1 as runtime
from . import week11_topup_audit_lb1 as control, week11_topup_taud as audit
from . import week11_topup_worlds as worlds

MEMBERS={f'TAUD-S15-W6-LB2-{m}-20261120':m for m in ('0042','0043')}


def predecessor(m):
    return audit.ROOT.parent/f'drive-week6-20261115/LB2-rows-{m}-full-20261120'


def fixture():
    rng=np.random.default_rng(432)
    ids=np.repeat(np.arange(22),24)
    x=rng.normal(size=(len(ids),2)); y=rng.integers(0,13,size=len(ids)).astype(float)
    pairs=np.column_stack([y,y])
    groups=control.permutations.exchange_groups(ids,pairs)
    idx=control.permutations.moved_indices(len(ids),groups,np.random.default_rng([43,1]))
    if not np.array_equal(ids[idx],ids) or sorted(idx)!=list(range(len(ids))) or np.array_equal(idx,np.arange(len(ids))):
        raise ValueError('Constructed LB2 within-person permutation failed')
    for m in MEMBERS.values():
        key='row/'+operator.source.MEMBERS[m].row
        src=operator.source.Source(22,ids,x,pairs[idx],dict(people=22,rows=len(ids)))
        out=operator.evaluate(operator.build(m,src),None,lambda:None)
        if out[key] is None or abs(out[key])>1e-12:raise ValueError('Constructed symmetric outcomes differ')
        independent=rng.uniform(size=(len(ids),2))
        for col,sign in enumerate((1.,-1.)):
            prob=1/(1+np.exp(-sign*x[:,0]*x[:,1]))
            src.y[:,col]=np.where(independent[:,col]<prob,9.,1.)
        planted=operator.evaluate(operator.build(m,src),None,lambda:None)[key]
        if planted is None or planted<=0:raise ValueError('Planted interaction changes direction')


def design(unit):
    m=MEMBERS[unit];old=predecessor(m);fixture()
    t=read(old/'COMPLETE.json');p=read(old/'PLAN.json');cfg=p['config']['panel_config'];ins=p['inputs']
    if t['status']!='COMPLETE' or not t['fresh_process_verified'] or cfg['member']!=m:
        raise ValueError('Prior interaction-diary proof or roster differs')
    pins={old/'COMPLETE.json':filehash(old/'COMPLETE.json'),old/'PLAN.json':t['outputs']['PLAN.json'],
          old/'output/execute/ENGINE_RESULT.json':t['outputs']['output/execute/ENGINE_RESULT.json'],
          Path(ins['source_admission_path']):ins['source_admission_sha256'],Path(ins['source_path']):cfg['source_pin']['sha256']}
    pins.update({Path(k):v for k,v in p['pins'].items() if k.endswith('.py') and Path(k).name.startswith(('week6_lb','week6_ld','week6_lattice'))})
    return dict(source='OpenESM '+m+' frozen paired anger and nervousness interaction scores',peak=2.5,cap=7200,
                operations=['execute'],requires=['TAUD-class'],inputs=[*pins,Path(__file__),Path(control.__file__),
                Path(control.permutations.__file__),Path(worlds.__file__),Path(audit.__file__).with_name('week11_topup_audit_fit.py')],expected=pins)


def run(unit,d):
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
        idx=control.permutations.moved_indices(len(paired),groups,np.random.default_rng([43,j+1]))
        panel.y=paired[idx]
        vals=operator.evaluate(data,None,lambda:None);bank.append([vals[k] for k in keys])
        atomic(d/'AUDIT_PROGRESS.json',dict(at=now(),completed_deals=j+1,target=200))
    control.bands(bank,panels,200)
    worlds.summary(d,unit,panels=panels,deals=200,reading='could not say',
                   limit='Respondents rated their own behaviour and feelings during the same interaction. Their order is unknown. No matching source-sized null simulation was identified, so the audit supplies no calibrated exclusion margin.')
