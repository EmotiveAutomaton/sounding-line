"""Week 19, MB–MG. Design check dated 28 December 2026.
Lessons 2, 3 and 5 and Controls 6. Leakage inflates null calls and noise hides
plants. Test constructed rivals and recoveries independently. Fail closed on
source drift, a missing condition or disagreement. No partial release.
"""
from .week19_run import R,REPO,need,read,freeze,now,sha,LOCAL,atomic
from . import week19_bind as b
from .week19_cal import dependency
import pandas as pd
import numpy as np

FILES=b.FILES+['week19_kernel.py','week19_cal.py']
PEAK=2
HUMAN=False
PUBLIC=REPO/'docs/exchange/r48'
STABLE=['W16-WASH-urai','W17-WASH-bind','W16-R1-PERSON-aspects']
def release_check(universe,known):
    u=frozenset(universe)
    seen=tuple(frozenset(g)for g in known)
    if not b.gate.strict(u,seen,[u]):return False
    with b.gate.support() as (_,second,forms):
        row=second.Entry(dict(n=len(u),estimate=0.,lower=0.,upper=0.),u)
        tab=[(1,'summary',[row])]
        primary=forms.choose(dict(fine=[],coarse=[],summary=tab),u,seen)
        replay,_=second.decide(tab,u,seen)
        return primary==replay and len(primary.get('summary',[]))==1

def fixture():
    u=set(range(44))
    return release_check(u,[u]) and not release_check(u,[set(range(22)),set(range(1,23))])

def publications():
    return {f:sha(PUBLIC/f) for f in ['studies.json','earlier.json','sealed_tables.json']+[f+'.md' for f in STABLE]}

def review(args):
    k,=args
    need(k in ('c1','urai','sd'),'Scope')
    return dict(source=k,reports=publications(),inventory=dependency('model-rebind' if k=='sd' else 'wash-rebind',k))

def sapa():
    keys,_=b.sd_key(b.one('sd','superKey'))
    masks=pd.read_csv(b.one('sd','sapaTemp'),usecols=keys+['RID'],encoding='latin1').set_index('RID').notna()
    need(masks.index.is_unique and len(masks)==23679,'Participant roster')
    universe=set(masks.index)
    report=(PUBLIC/(STABLE[2]+'.md')).read_text('utf8')
    hist=[]
    for j,name in enumerate(('compass','polite','indust','order','assert','enthus','intel','open','volatil','withdraw')):
        cols=sorted(keys[10*j:10*j+10])
        twin=keys[10*(j^1):10*(j^1)+10]
        present=masks[cols[::2]].any(axis=1)&masks[cols[1::2]].any(axis=1)&masks[twin].any(axis=1)
        members=set(masks.index[present])
        line,=[t for t in report.splitlines() if t.startswith('| sapa-sd7sve · '+name+' · within minus sister r |')]
        need(f'| {len(members)} people |' in line,'Historical group mismatch')
        hist.append(members)
    return dict(n=len(universe),historical=len(hist),eligible=release_check(universe,hist))

def wash(k):
    c1=k=='c1'
    fields=['subject_id','session_id','run_id','trial_id'] if c1 else ['subjnr','sessionnr','blocknr','trialnr']
    dd=['drug','sr_mapping'] if c1 else []
    p=b.one(k,'df.csv') if c1 else b.one(k)
    f=pd.read_csv(p,usecols=fields+dd)
    n=f[fields[0]].nunique()
    need(n==(19 if c1 else 27) and len(f)==(73840 if c1 else 67175),'Population')
    need(f.notna().all().all() and not f.duplicated(fields).any(),'Keys')
    blocks=f.groupby(fields[:3],sort=False)
    step=blocks[fields[-1]].diff().dropna()
    need(len(blocks)==(462 if c1 else 1350) and step.gt(0).all(),'Chronology')
    universe=set(f[fields[0]])
    old=read(PUBLIC/'studies.json')
    match=[name for name,row in old.items()
           if any(needle in str(row).lower() for needle in
                  (('degee','de gee','16779024','atomoxetine') if c1 else ('urai','2ifc_data_allsj')))]
    need(set(match)==(set() if c1 else set(STABLE[:2])),'Newly matched historical release')
    if c1:
        need(step.eq(1).all() and f.groupby('subject_id').drug.nunique().eq(2).all()
             and set(f.drug)=={0,1} and set(f.sr_mapping)=={0,1},'Crossover coding')
        phys=pd.read_csv(b.one('c1','df_physio'),usecols=['subject_id','drug'])
        need(len(phys)==38 and not phys.duplicated().any(),'Session count')
        # The physio source may encode the person key differently. Do not
        # join to trials, and do not use physiology as a covariate.
        topology=f.groupby(['subject_id','drug']).sr_mapping.nunique()
        maps=bool(topology.eq(2).all())
    else:
        need('All 27 participants contribute' in old[STABLE[0]]['sample'],'Urai prior')
        maps=None
    ok=release_check(universe,[] if c1 else [universe])
    return dict(n=n,eligible=ok,records=len(f),blocks=len(blocks),full_mapping_within_visit=maps)

def execute(d,rec):
    k,=rec['args']
    result=sapa() if k=='sd' else wash(k)
    return dict(source=k,form='summary',target='universe',release=False,human_fold=False,**result)
