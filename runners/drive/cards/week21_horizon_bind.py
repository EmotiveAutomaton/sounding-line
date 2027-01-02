"""Recount E2 first responses and audit both timing definitions on W.
DESIGN CHECK (2026-12-30)
Lessons read: LESSONS §§2–5 and CONTROLS §6.
Gates, null/alternative/direction:
The failure direction is false support from repeated responses or a reversed switch.
A missing first response can erase real signal under the alternative.
Under the null a repeated key or selecting by accuracy inflates support.
Under the alternative a wrong zero ordinal or raw RT can erase real signal.
Require exact roster, past target keys, session order and raw-band agreement.
Verdict bands per arm, exhaustive:
Any failure holds that binding. Success establishes timing support only.
No evaluation is authorized by this receipt.
"""
import csv
from collections import Counter,defaultdict
from decimal import Decimal
from . import week18_forced_response as prev, week21_bank as bank, week21_bind as bind
from .week21_run import LOCAL, DESIGN, sha, need, read
HUMAN=False
PEAK=2
FILES=bank.FILES+['week21_bind.py','week18_forced_response.py','week18_promotion_queue.py','week16_wash_habit_prune.py']
REF='_handoffs/repo-requests/DC-20261230-R51/W21-SUPPORT-02/READY.json'
DIGEST='5e6ffcbf5601c76b90b6aecaed6db157bc09f4616f0c391b4c433e0fb46f608c'
def review(args):
    need(args==['hardwick'],'Source')
    p=bind.prior.path(REF)
    need(sha(p)==DIGEST,'Receipt')
    for k in ('notes','evidence'):
        bind.prior.pin(read(p)[k])
    parent=bank.receipt('bind-hardwick-trials')['checks']['hardwick']
    need(parent['trials']==14841 and parent['rows']==17076,'Original trial inventory')
    return dict(prior=sha(LOCAL/'bind-hardwick-trials/BLOCK_DONE.json'),reference=DIGEST,
                registration=sha(DESIGN/'HORIZON_BIND.md'))
def timing(rt,onset):
    delta=rt-onset
    return prev.band(rt)>=0,delta.is_finite() and Decimal('.05')<=delta<=Decimal('1')
def require_zero(seen,groups):
    need(len(seen)==len(groups) and all(seen[g]==1 for g in groups),'Zero-based first response')
def fixture():
    need(timing(Decimal('.300'),Decimal('.25'))==(True,True),'Inclusive boundary')
    need(timing(Decimal('.299'),Decimal('.2'))==(False,True),'Different clocks')
    need(timing(Decimal('1.1'),Decimal('.1'))==(True,True) and timing(Decimal('1.101'),Decimal('.1'))==(True,False),'Upper bound')
    for c in [Counter(),Counter({1:2})]:
        try:require_zero(c,{1})
        except ValueError:continue
        return False
    require_zero(Counter({1:1}),{1})
    return True
def execute(d,rec):
    routes,tables,_=prev.source()
    ex='Experiment2'
    lookup=routes[ex]
    mapping=defaultdict(set)
    train=defaultdict(set)
    responses=set()
    trials=set()
    starts=Counter()
    timed=[]
    rows=0
    seen=set()
    with bind.prior.pin(tables[ex]).open(encoding='utf-8-sig',newline='') as f:
        data=csv.DictReader(f,delimiter='\t')
        need(data.fieldnames==prev.HEADER,'Column contract')
        for r in data:
            i,visit,t,j=(prev.integer(r[k]) for k in ('source_file','Session','Trial','ResponseNum'))
            person,arm,scheduled=lookup[i]
            need(arm==7 and visit==scheduled and j>=0,'Visit or ordinal')
            mapping[person].add(r['Subject'])
            seen.add(i)
            need((i,t,j) not in responses,'Repeated response')
            responses.add((i,t,j))
            trials.add((i,t))
            rows+=int(visit>=25)
            if j!=0:continue
            starts[i,t]+=1
            key=person,prev.integer(r['Stimulus'])
            if visit<=24:
                train[key].add(prev.integer(r['TargetButton']))
            else:
                raw,prepared=timing(Decimal(r['RT']),Decimal(r['DesOnset']))
                timed.append((key,visit,raw,prepared))
    prev.ensure_identity(mapping,14)
    need(len(seen)==364 and seen==set(lookup) and len(responses)==353771 and len(trials)==301048,'Complete source')
    require_zero(starts,trials)
    need(all(len(v)==1 for v in train.values()) and all(k in train for k,_,_,_ in timed),'Original keys')
    need(rows==17076 and len(timed)==14841 and {v for _,v,_,_ in timed}=={25,26},'Coverage')
    historical=sum(x for _,_,x,_ in timed)
    need(historical==14731,'Historical raw RT band')
    return dict(people=len(mapping),files=len(seen),rows=rows,first=len(timed),historical=historical,
                preparation=sum(p for _,_,_,p in timed),both=sum(x and p for _,_,x,p in timed),
                identical=all(x==p for _,_,x,p in timed),all_represented=len({k[0]for k,_,_,p in timed if p})==14,
                products={},admission=False,human_fold=False,release=False)
