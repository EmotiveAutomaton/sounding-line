"""W16-REPAIR-1. Early public replies on matched, thread and dialogue supports.
DESIGN CHECK (2026-12-23)
Lessons read: LESSONS sections 2 through 5 and CONTROLS section 1.
The failure direction under the null is a false positive from looking at
an award or attack. Under the alternative role reversal risks a false negative.
Gates, null/alternative/direction: keep both sides together, restrict to the
opening exchange and test all role, direction and exclusion rules.
Verdict bands per arm, exhaustive: quarantine changed inputs, suppress failed
or unsupported comparisons, otherwise return group descriptions only.
"""
from collections import defaultdict
from pathlib import Path
import json
import re
import time
from zipfile import ZipFile

import numpy as np
import pandas as pd
from scipy.special import expit

from . import (week16 as w, week16_bank as bank, week16_audit as audit,
               week16_bind_awry as counterpart, week16_bind_repair as bind)
from .week15 import require,digest
from runners.stage14.common import read,now,atomic,freeze

PLAN=w.DESIGN/'REPAIR_1.md'
CORPORA=('Awry','ChangeMyView','Persuasion')
ARMS=('paired discussions','original posts','donation dialogues')
FOUNDATIONS='care.x fairness.x loyalty.x authority.x purity.x rational.x'.split()
MARKERS=('offer','warmth','norm')
BASE=6


def inputs(u):
    a,c,d,i=bind.files()
    book=bind.s.raw(bind.KEYS[2],'data/FullData/readme.md')
    control=w.completed('REPAIR-1-cal')
    return [PLAN,book,Path(bind.__file__),Path(bind.cc.__file__),Path(counterpart.__file__),
            Path(bank.__file__),*audit.registered('REPAIR-bind',[a,c,d,i]),
            *audit.registered('REPAIR-bind-pairs',[a]),*bind.s.pinned(bind.KEYS,[]),
            control/'COMPLETE.json',control/'RESULT.json',control/'CHECKS.json']


# Lexical indicators. They do not label a person's motive.
OBJECT=set(('edit edits article entry page citation source references text wording sentence paragraph section link '
            'claim rule policy evidence proposal option options tradeoff cost price money amount donation dollars '
            'dollar cents contribution bonus payment budget share fee charge percentage percent time').split())
MODIFY=set(('remove change add replace correct revise fix move rewrite delete rephrase cite clarify revert restore '
            'split reduce donate give pay contribute lower increase keep choose adjust limit save offer').split())
CHOICE=set('either instead alternatively otherwise choose prefer rather'.split())
AGENT=set("i we you can could will would shall should let please lets".split())
NEG=set("not never cannot wont cant wouldnt dont shouldnt refuse".split())
WARM=set('sorry apologies apologize apologise apologized forgive sympathy appreciate grateful thank thanks understand understandable'.split())
NORM=set(('moral morally immoral ethical unethical wrong duty obligation ought shame guilt guilty selfish cruel '
          'compassion compassionate harm harmful care caring fairness fair unfair injustice justice cheating honest '
          'loyal loyalty betrayal betray respect disrespect authority obey disobey sacred purity impure disgusting '
          'sin sinful indecent').split())
PLEASANT=set(('great good nice wonderful helpful kind agree appreciate thank thanks grateful please welcome '
              'perhaps maybe possibly could would interesting excellent useful reasonable').split())
HARSH=set('ridiculous idiot stupid nonsense wrong absurd obvious obviously ignorant'.split())


def indicators(text):
    text=re.sub(r'(?m)^\s*>.*$|https?://\S+|`[^`]*`',' ',text.lower()).replace('’',"'")
    text=re.sub(r"\b(i|we|you)'ll\b",r"\1 will",text).replace("'","")
    pieces=[re.findall('[a-z]+',p) for p in re.split(r'[.!?;\n]+',text)]
    words=[w for p in pieces for w in p]
    known=set(words)
    offer=False
    for part in pieces:
        if not OBJECT.intersection(part):
            continue
        for i,verb in enumerate(part):
            if verb not in MODIFY or NEG.intersection(part[max(0,i-4):i]):
                continue
            block=set(part[max(0,i-12):i+13])
            if OBJECT&block and (AGENT.intersection(part[max(0,i-6):i]) or
                                 (CHOICE&block and 'or' in block)):
                offer=True
    moral=bool(known&NORM)
    warm=bool(known&WARM) and not offer
    polite=len(known&PLEASANT)-len(known&HARSH)
    polite+=int('would you' in text or 'could you' in text)
    polite-=int(bool(words) and words[0] in ('you','please'))
    # Fixed scales avoid learning ranges from held groups.
    length=np.log1p(len(words))/5
    politeness=polite/4
    return np.array([length,length**2,length**3,politeness,politeness**2,politeness**3,
                     offer and not moral,warm,moral],float)


def valid(author,text):
    return bool(author and str(author).strip().lower() not in ('[deleted]','[removed]','deleted','unknown')
                and isinstance(text,str) and text.strip().lower() not in ('','[deleted]','[removed]'))


def awry(path):
    rows=bind.cc.archive(path)
    meta=next(rows)
    pairs=counterpart.reciprocal(meta)
    initial=defaultdict(list)
    for x in rows:
        k=x['conversation_id']
        if x['meta'].get('is_section_header') or len(initial[k])>=2:
            continue
        initial[k].append(x)
    require(len(meta)==4188 and len(initial)==len(meta),'Lost conversations')
    data=[]
    for k in sorted(meta):
        if k!=pairs[k]:
            continue
        j=meta[k]['pair_id']
        require(meta[k]['conversation_has_personal_attack']!=meta[j]['conversation_has_personal_attack'],
                'Discordance required')
        members=[]
        for key in (k,j):
            first,second=initial[key]
            if (first['timestamp']>=second['timestamp'] or first['speaker']==second['speaker']
                    or any(r['meta']['comment_has_personal_attack'] or
                           not valid(r['speaker'],r['text']) for r in (first,second))):
                break
            members.append((second['speaker'],indicators(second['text'])))
        if len(members)==2:
            data.append((k,int(not meta[k]['conversation_has_personal_attack']),members,[]))
    return data


def change(path):
    with ZipFile(path) as z:
        roots=json.loads(z.read(bind.cc.member(z,'conversations.json')))
        out=[]
        seen=set()
        with z.open(bind.cc.member(z,'utterances.jsonl')) as f:
            for line in f:
                row=json.loads(line)
                y=row['meta'].get('success')
                if y is None or row['reply-to']!=row['root']:
                    continue
                require(y in (0,1) and row['id'] not in seen and row['root'] in roots,'Unexpected thread')
                seen.add(row['id'])
                if (not valid(row['user'],row['text']) or row['meta'].get('edited')
                        or row['user']==roots[row['root']]['op-userID']):
                    continue
                out.append((row['root'],y,[(row['user'],indicators(row['text']))],[]))
        require(len(seen)==8106,'Changed award layout')
    return out


def persuade(dialog,info):
    book=bind.s.raw(bind.KEYS[2],'data/FullData/readme.md').read_text('utf-8-sig')
    require('B6: Actual donation' in book and 'B7: number of Turns' in book
            and '0 means persuader, 1 means persuadee' in book,'Outcome keys changed')
    survey=pd.read_csv(info,usecols=['B2','B3','B4','B6',*FOUNDATIONS],dtype={'B2':str,'B3':str})
    require(len(survey)==2034 and not survey.duplicated(['B2','B4']).any(),'Role linkage')
    people=[survey[survey.B4==k].set_index('B2') for k in (0,1)]
    require(len(people[0])==1017 and set(people[0].index)==set(people[1].index),'Incomplete roles')
    turns=pd.read_csv(dialog,usecols=['B2','B4','Turn','Unit'],dtype={'B2':str})
    require(len(turns)==20932 and not turns.duplicated(['B2','B4','Turn']).any(),'Invalid turn key')
    out=[]
    for key,t in turns[(turns.B4==0)&(turns.Turn<3)].groupby('B2'):
        t=t.sort_values('Turn')
        target=people[1].loc[key]
        speaker=people[0].at[key,'B3']
        if (t.Turn.tolist()!=[0,1,2] or target[FOUNDATIONS+['B3','B6']].isna().any()
                or pd.isna(speaker) or target.B3==speaker or not all(valid(speaker,s) for s in t.Unit)):
            continue
        require(np.isfinite(target.B6) and target.B6>=0,'Unknown donation value')
        features=indicators('\n'.join(t.Unit))
        out.append((key,int(target.B6>0),[((speaker,target.B3),features)],target[FOUNDATIONS].to_numpy(float)))
    return out


def membership(name,keys):
    return np.array([int(digest(['W16',name,str(k)])[:16],16)%5 for k in keys])


def fit(x,y,paired):
    penalty=np.eye(x.shape[1])
    if not paired:
        penalty[0,0]=0
    coef=np.zeros(x.shape[1])
    for _ in range(80):
        p=expit(x@coef)
        score=x.T@(y-p)-penalty@coef
        h=(x.T*(p*(1-p)))@x+penalty
        if np.max(np.abs(score))<1.e-7:
            return coef,p,h
        step=np.linalg.solve(h,score)
        def loss(b):
            return np.logaddexp(0,(1-2*y)*(x@b)).sum()+.5*b@penalty@b
        base=loss(coef)
        for j in range(24):
            trial=coef+step/2**j
            if loss(trial)<=base+1.e-10:
                coef=trial
                break
        else:
            raise ValueError('Nondecreasing score fit')
    raise ValueError('Unverified logit optimum')


def build(x,train,paired,chosen,moderate=False):
    # The last six columns, where present, are the recipient's pre-task scales.
    s=x[:,BASE+3:]
    nuisance=x[:,:BASE]
    if s.shape[1]:
        s=s-s[train].mean(axis=0)
        nuisance=np.column_stack([nuisance,s])
    if not paired:
        nuisance=np.column_stack([np.ones(len(x)),nuisance])
    z=np.column_stack([nuisance,x[:,[BASE+j for j in chosen]]])
    if moderate:
        require(2 in chosen and s.shape[1]==6,'Missing moderation inputs')
        z=np.column_stack([z,s*x[:,[BASE+2]]])
    scale=z[train].std(axis=0)
    scale[scale<1e-8]=1
    if not paired:
        z[:,1:]-=z[train,1:].mean(0)
    return z/scale,scale,nuisance.shape[1]


def score(x,y,f,paired,chosen,moderate=False):
    ll=np.full(len(y),np.nan)
    for k in range(5):
        train=f!=k
        require(train.any() and (~train).any() and np.unique(y[train]).size==2,'Missing fold')
        a,_,_=build(x,train,paired,chosen,moderate)
        beta,_,_=fit(a[train],y[train],paired)
        ll[~train]=-np.logaddexp(0,(1-2*y[~train])*(a[~train]@beta))
    require(np.isfinite(ll).all(),'Incomplete predictions')
    return ll

def support(data,paired):
    # A marked passage needs independent speaker support on each side.
    active=[]
    for j in range(3):
        roles=[(a if isinstance(a,tuple) else (a,),int(row[BASE+j]))
               for _,_,items,_ in data for a,row in items]
        ok=all(len({a[k] for a,v in roles if v==state})>=11
               for k in range(len(roles[0][0])) for state in (0,1))
        if paired:
            ok=ok and sum(v[0][1][BASE+j]!=v[1][1][BASE+j] for _,_,v,_ in data)>=11
        if ok:
            active.append(j)
    return active


def summarize(name,data):
    paired=name=='Awry'
    for key,y0,items,extra in data:
        require(len(items)==1+int(paired) and y0 in (0,1),'Malformed cluster')
    groups=np.asarray([key for key,*_ in data])
    y=np.array([v for _,v,_,_ in data],float)
    x=np.array([np.r_[v[0][1]-v[1][1] if paired else v[0][1],s] for _,_,v,s in data])
    require(np.isfinite(x).all(),'Nonfinite predictors')
    f=membership(name,groups)
    _,idx=np.unique(groups,return_inverse=True)
    n=int(idx.max()+1)
    active=support(data,paired)
    subjects={a[-1] if isinstance(a,tuple) else a for _,_,items,_ in data for a,r in items}
    require(len(subjects)>=11 and n>=11,'Insufficient corpus support')
    names=[MARKERS[j] for j in active]
    rows=[]
    reference=score(x,y,f,paired,[])
    rng=bank.stream('REPAIR-1',name,0)
    # One frozen cluster sample bank across all contrasts within a source.
    draws=rng.integers(n,size=(2000,n),dtype=np.int32)
    den=np.bincount(idx)[draws].sum(axis=1)
    def add(label,a,b):
        delta=a-b
        sims=np.bincount(idx,weights=delta)[draws].sum(1)/den
        rows.append([label,float(delta.mean()),*np.quantile(sims,[.025,.975]).tolist()])
    single={}
    for j in active:
        single[j]=score(x,y,f,paired,[j])
        add(MARKERS[j]+' vs nuisance',single[j],reference)
    if active:
        full=score(x,y,f,paired,active)
        add('all vs nuisance',full,reference)
        moderate=name=='Persuasion' and 2 in active
        if moderate:
            add('norm by recipient scales vs all',score(x,y,f,False,active,True),full)
        if 0 in active:
            z,scale,first=build(x,np.ones(len(x),bool),paired,active,moderate)
            beta,p,h=fit(z,y,paired)
            for j in active[1:]:
                alt=MARKERS[j]
                add('offer vs '+alt,single[0],single[j])
                contrast=np.zeros(len(beta))
                contrast[first],contrast[first+active.index(j)]=1.,-1.
                contrast/=scale
                u=(z@np.linalg.solve(h,contrast))*(y-p)
                influences=np.bincount(idx,weights=u)
                pt=float(contrast@beta)
                draws_beta=pt+influences[draws].sum(1)-influences.sum()
                rows.append(['offer minus '+alt+' log odds',pt,*np.quantile(draws_beta,[.025,.975]).tolist()])
    return dict(source=name,people=len(subjects),groups=n,observations=len(y),active=names,rows=rows)


def fixture(u):
    for text,want in [
        ('I could remove the disputed sentence.',[1,0,0]),
        ('I will not remove your edit.',[0,0,0]),
        ('> I will remove that sentence.\nSorry.',[0,1,0]),
        ('I am sorry. I can revise the rule.',[1,0,0]),
        ('That would be unfair.',[0,0,1]),
        ('I could change the fee. It is immoral.',[0,0,1]),
        ('The source requires discussion.',[0,0,0])]:
        require(indicators(text)[BASE:].tolist()==want,'Marker fixture')
    ids=np.repeat(np.arange(60),2)
    f=membership('fixture',ids)
    require(np.array_equal(f[::2],f[1::2]) and len(set(f))==5,'Crossed thread')
    x=np.zeros((120,BASE+3))
    x[1::2,BASE]=1
    y=x[:,BASE].copy()
    require((score(x,y,f,False,[0])-score(x,y,f,False,[])).mean()>.4,'Planted logistic gain')
    z=x.copy()
    z[::2,BASE]=-1
    require(np.allclose(score(z,y,f,True,[0]),score(-z,1-y,f,True,[0])),'Pair orientation')
    return dict(oracle=True,markers=3,clusters=2000,folds=5,private=False)


def assemble(u,d,token,replay=False):
    control=read(w.completed('REPAIR-1-cal')/'RESULT.json')
    gates={r['arm']:r for r in control['rows']}
    a,c,dialog,info=bind.files()
    results=[]
    for i,(name,arm,load) in enumerate(zip(CORPORA,ARMS,
            [lambda:awry(a),lambda:change(c),lambda:persuade(dialog,info)],strict=True)):
        gate=gates[arm]
        require(gate['limit']==10 and gate['panels']==200,'Control identity')
        f=d/('cell-'+name+'.json')
        if not replay:
            atomic(d/'STAGE.json',dict(stage=name,completed=i,at=now(),cpu=time.process_time()))
            if gate['calls']>10:
                v=dict(source=name,held='calibration')
            else:
                data=load()
                v=summarize(name,data)
                del data
            freeze(f,dict(token=token,value=v,sha=digest(v)))
        record=read(f)
        require(record['token']==token and record['value']['source']==name and
                record['sha']==digest(record['value']),'Invalid checkpoint')
        results.append(record['value'])
    return dict(sample=2000,rows=results,retain=False,
                limit='Lexical indicators do not establish intent, anger or causation.')
