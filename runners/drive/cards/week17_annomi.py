"""Session-level DERIVE-2 dialogue forecasts following the burst comparisons.
DESIGN CHECK (2026-12-24)
Lessons read: LESSONS sections 2 to 5 and CONTROLS sections 1 and 6.
Gates, null/alternative/direction: mixing sessions or consulting a future
role can inflate transfer. Gaps compress lags. Keep intact contiguous turns.
Verdict bands per arm, exhaustive: fail on an incomplete receipt, broken split
or calibration drift. Withhold a collapsed interval. Other terms are local
descriptions only, with no implication about individual speakers or therapy.
"""
from pathlib import Path
import re
import numpy as np
from runners.stage14.common import REPO,now,read,atomic,freeze
from . import week17 as w,week17_gate as gate,week17_conversation as source
from . import week17_cal_derive_2 as bank,week17_joint_records as auth
from .week15 import require,digest

PARENTS=[w.HOLM,'DERIVE-2-cal','DERIVE-bind','SOCIAL-bind']
MEMORY,FORECAST=3,600
UNITS=[f'W17-DERIVE-2-annomi-{s}-{k}' for s in ('client','therapist') for k in range(4)]
# Both directions condition on the speaker at the forecast origin.
WORDS=re.compile(r"[A-Za-z]+(?:['’][A-Za-z]+)?")
LEX=[re.compile(x,re.I) for x in (r"\?",r"\b(?:why|when|where|what|who|how)\b",
    r"\b(?:would|could|maybe|perhaps|might)\b",r"\b(?:can|will|plan|try|change)\b",
    r"\b(?:don['’]?t|cannot|no|not|never)\b",r"\b(?:me|mine|i|my)\b",
    r"\b(?:you|your|yours)\b",r"\b(?:understand|help|support|care)\b",
    r"\b(?:because|reason|therefore|so)\b",source.SAD.pattern)]
METHODS=(2,3,4,5,6,7,8,10,12,13)


def ready():
    gate.authenticated(w.HOLM)
    bank.bind()
    auth.engineering(source.UNITS[1])
    d=gate.authenticated('DERIVE-2-cal')[0]
    m=read(d/'RESULT.json')['decision']['methods']
    require(all(m['dialog1-M%02d'%j]['status']=='CALIBRATED_NULL' for j in METHODS),'Control')


def inputs(u):
    require(u in UNITS,'ID')
    prior=auth.engineering(source.UNITS[1])
    return source.inputs(source.UNITS[1])+[
        prior/'COMPLETE.json',prior/'CHECKS.json',w.DESIGN/'DIALOGUE_FORECAST.md',
        REPO/'tests/test_week17_dialogue_forecast.py',REPO/'tools/week17_sequence_slots.py',
        *[Path(m.__file__) for m in (bank,bank.dyn,bank.m,auth,gate,source)]]


def cases(seq,role):
    """One prediction per real turn with two ordered, source-specific histories."""
    for t in range(15,len(seq)-1):
        if seq[t][1]!=role or seq[t+1][1]==role or seq[t+1][0]-seq[t-15][0]!=16:
            continue
        past=seq[t-15:t+1]
        own=[v for _,r,v in past if r==role]
        peer=[v for _,r,v in past if r!=role]
        if len(peer)<2 or len(own)<2:
            continue
        # History is chronological. For the partner operators, the last two
        # partner events and their order are used.
        yield np.array([v for _,_,v in past]),np.array(peer),seq[t+1][2]


def streams():
    import pandas as pd
    df=pd.read_csv(source.paths()[2],usecols='transcript_id utterance_id interlocutor utterance_text annotator_id timestamp main_therapist_behaviour client_talk_type'.split())
    key=['transcript_id','utterance_id']
    group=df.groupby(key,sort=True)
    require(len(df)==13551 and df.transcript_id.nunique()==133 and
            group.size().value_counts().to_dict()=={1:9271,10:428} and
            group.timestamp.nunique().max()==1 and not df.duplicated(key+['annotator_id']).any(),'Edition')
    flat=source.flatten(df)
    text=group['utterance_text'].first()
    require(set(flat.interlocutor)=={'client','therapist'},'Speaker')
    for j,(_,part) in enumerate(flat.groupby('transcript_id',sort=True)):
        seq=[]
        for r in part.itertuples(index=False):
            u=text.loc[(r.transcript_id,r.utterance_id)]
            x=[np.log1p(len(WORDS.findall(u)))]+[int(bool(t.search(u))) for t in LEX]
            # Change/sustain and reflection are annotation fractions per dialogue act.
            seq.append((int(r.utterance_id),r.interlocutor,np.array(x+[r.change,r.sustain,r.reflection],float)))
        require(all(a[0]<b[0] for a,b in zip(seq,seq[1:])),'Turn clock')
        yield j,seq


def make(role):
    rows=[(j,*item) for j,s in streams() for item in cases(s,role)]
    keys,history,peers,target=zip(*rows)
    x=np.stack(history)
    y=np.stack(target)
    group=np.array(keys).reshape(-1,1)
    require(len(np.unique(group))>=11 and np.isfinite(x).all() and x.shape[1:]==(16,14),'Layout')
    return dict(history=x,other=np.stack([p[-2:] for p in peers]),
                future=y[:,:10],appraisal=x[:,-1,1:5],action=x[:,-1,5:9],
                role=np.full(len(x),float(role=='client')),ratings=x[:,-1,-3:]),group


def forecast(x,group,fold,tick):
    from itertools import islice
    def solve(train,test):
        y,r,t,v=bank.paths(x,train,test)
        return y,r,t,{j:z for j,z in islice(v,13) if j in METHODS}
    outer=list(bank.folds(group,np.ones(len(group),bool),True))
    train,test=outer[fold]
    require(not set(group[train,0])&set(group[test,0]),'Outer leakage')
    err=np.zeros((6,x['future'].shape[1]))
    loss=np.zeros((len(METHODS),6,6))
    alt=np.zeros(6)
    for i,(t,v) in enumerate(bank.folds(group,train,False)):
        tick(i)
        require(not set(group[t,0])&set(group[v,0]) and not (v&test).any(),'Inner leakage')
        y,r,a,z=solve(t,v)
        err+=np.square(y-r).sum(1)
        alt+=np.square(y-a).sum((1,2))
        for k,j in enumerate(METHODS):
            loss[k]+=np.square(y-r[:,None]-z[j][None,:]).sum((2,3))
    tick(3)
    base=int(err.sum(1).argmin())
    var=err[base]/train.sum()
    require(np.isfinite(loss).all() and np.isfinite(var).all() and var.min()>1.e-12,'No shared scale')
    y,r,a,z=solve(train,test)
    def cost(p):
        return 2.5*np.log1p(np.square(y-p)/(2*var)).mean(1)
    ref=cost(r[base])
    scores=[ref-cost(a[alt.argmin()])]
    for k,j in enumerate(METHODS):
        b,c=divmod(int(loss[k].T.argmin()),6)
        scores.append(ref-cost(r[c]+z[j][b]))
    gains=np.stack(scores,1)
    require(np.isfinite(gains).all(),'Nonfinite')
    return [dict(group=int(g),n=int(np.sum(group[test,0]==g)),
                 totals=gains[group[test,0]==g].sum(0).tolist()) for g in np.unique(group[test,0])]


def fixture(u):
    require(u in UNITS,'Part')
    x=[(j,('therapist','client')[j%2],np.full(14,float(j))) for j in range(18)]
    a,b,y=next(cases(x,'client'))
    require(len(a)==16 and a[-1,0]==15 and b[-1,0]==14 and y[0]==16,'Horizon')
    require(not list(cases(x[:4]+x[5:],'client')),'Missing turn')
    return dict(continuous=16,roles=2,eligible=list(METHODS))


def assemble(u,d,token,replay=False):
    role=('client','therapist')[UNITS.index(u)//4]
    fold=UNITS.index(u)%4
    p=d/'cell-dialogue.json'
    if not replay:
        ready()
        def tick(i):
            atomic(d/'WORK.json',dict(at=now(),stage=i,total=4))
        tick(-1)
        data,keys=make(role)
        rows=forecast(data,keys,fold,tick)
        payload=dict(fold=fold,role=role,rows=rows,methods=list(METHODS))
        freeze(p,dict(unit=u,review=token,data=payload,sha=digest(payload)))
    r=read(p)
    a=r['data']
    require(r['unit']==u and r['review']==token and digest(a)==r['sha'] and a['methods']==list(METHODS)
            and (a['role'],a['fold'])==(role,fold),'Replay')
    require(len(a['rows'])>=11 and len({v['group'] for v in a['rows']})==len(a['rows'])
            and all(len(v['totals'])==1+len(METHODS) and np.isfinite(v['totals']).all()
                    and v['n']>0 for v in a['rows']),'Scope')
    return dict(unit=u,sample=sum(v['n'] for v in a['rows']),rows=[dict(verified=True)],
                limit='Session-held lexical response given an observed partner turn. No individual interpretation.')
