"""Independent keyed diary joins, stimulus construction and participant folds.
DESIGN CHECK (2026-12-22)
Lessons read: LESSONS sections 3 to 5 and CONTROLS section 1.
Gates, null/alternative/direction: under the null and under the alternative
require complete records and intact clusters. Failure in either direction
can create a false positive by leakage or a false negative by mispairing.
Verdict bands per arm, exhaustive: withhold unsupported or ambiguous fields,
quarantine failed checks, otherwise retain audited structure only.
"""
from collections import defaultdict
from datetime import datetime
import csv,hashlib,math
import numpy as np
from .week15 import require


def read_table(p):
    with p.open(encoding='utf-8-sig',newline='') as f:
        yield from csv.DictReader(f,delimiter='\t')


def rating(x):
    if x is None or str(x).strip() in ('','NA','N/A','NaN','nan','<NA>'):
        return math.nan
    return float(x)


def index(rows):
    out={}
    seen=set()
    reverse={1,3,7,8,10,14,17,19,20,21,24,26,27,28,30}
    for row in rows:
        who=str(row['id'])
        require(who and who not in seen,'Repeated short inventory')
        seen.add(who)
        values=[rating(row['bfi2s_'+str(i)]) for i in range(1,31)]
        if any(math.isnan(x) for x in values):
            continue
        by=defaultdict(float)
        for i,v in enumerate(values,1):
            require(v in (1,2,3,4,5),'Out of scale')
            by[i%5]+=6-v if i in reverse else v
        out[who]=[by[k]/6 for k in (0,1,2,3,4)]
    return out


def sort_id(r):
    n=rating(r['beep'])
    require(math.isfinite(n) and n>0 and n.is_integer(),'Invalid scheduled prompt')
    return (*key(r),int(n))


def key(row):
    who,wave=str(row['id']),str(row['wave'])
    day=rating(row['day'])
    require(who and wave and math.isfinite(day) and day.is_integer() and day>0,'Missing day or membership')
    return who,wave,int(day)


def chronology(records):
    """Independently reconstruct the adjacent answered pairs with UTC parsing."""
    history=defaultdict(list)
    for r in records:
        k=key(r)
        def stamp(v):
            return datetime.strptime(v,'%Y-%m-%dT%H:%M:%SZ')
        begin=stamp(r['created_esm'])
        end=r['ended_esm']
        finish=None if str(end) in ('','NA','nan','NaN','None','N/A','<NA>') else stamp(end)
        history[k[0]].append((begin,finish,k,r))
    for who in sorted(history):
        seq=history[who]
        require(len({s for s,_,_,_ in seq})==len(seq),'Duplicate creation')
        start=min(s.date() for s,_,_,_ in seq)
        valid=all(e is not None and s<=e and (s.date()-start).days+1==k[2]
                  for s,e,k,_ in seq) and len({e for _,e,_,_ in seq})==len(seq)
        prev=None
        for s,e,k,r in sorted(seq,key=lambda item:(item[1] or datetime.max,item[0])):
            linked=valid and prev is not None and prev[0]==k and prev[1]<s
            yield (*k,s),r,linked
            prev=(k,e)


def ordered(prompts):
    records=list(prompts)
    missing=sum(math.isnan(rating(r['beep'])) for r in records)
    require(missing in (0,len(records)),'Partial scheduled clock')
    if missing:
        yield from chronology(records)
        return
    prev=None
    for idx,r in sorted(((sort_id(r),r) for r in records),key=lambda item:item[0]):
        yield idx,r,prev is not None and prev[:-1]==idx[:-1] and prev[-1]+1==idx[-1]
        prev=idx


def extract(trait_rows,prompts):
    trait=index(trait_rows)
    seen=set()
    rows=[]
    for i,r,linked in ordered(prompts):
        require(i not in seen and rating(r['interaction']) in (1,2),'Duplicate or invalid branch')
        seen.add(i)
        if i[0] in trait:
            rows.append((i,r,linked))
    ids=sorted({k[0] for k,_,_ in rows})
    m={key:i for i,key in enumerate(ids)}
    owners=np.array([int.from_bytes(hashlib.sha256(('W16|0057|'+k).encode()).digest(),'big')%5 for k in ids])
    cov=np.array([trait[key] for key in ids])
    events=[[],[],[]]
    targets=['occup_success','occup_proud','int_success','int_proud','int_lonely','motivated','int_anxious','overwhelmed']
    blocks=[[] for _ in targets]
    last=None
    for idx,r,linked in rows:
        p=m[idx[0]]
        route=rating(r['interaction'])
        events[0].append((p,route))
        def scale(k):
            v=rating(r[k])
            require(math.isnan(v) or 1<=v<=6,'Unexpected six-level measurement')
            return (v-3.5)/2.5
        def add(j,*terms):
            v=rating(r[targets[j]])
            if all(math.isfinite(n) for n in (v,*terms)):
                require(1<=v<=6,'Diary answer scale')
                blocks[j].append((p,v-1,*terms))
        if route==1:
            last=None
            for j in range(1,6):
                v=rating(r['interaction_partner'+str(j)])
                if math.isfinite(v):
                    events[1].append((p,v))
                    break
            safety=scale('comfort')
            plus=(scale('status_admired')+scale('status_respected')+safety)/3
            risk=(scale('status_ignored')+scale('status_criticised'))*.5
            add(2,plus,risk)
            add(3,plus,risk)
            add(4,.5*(safety-risk),plus)
            add(6,risk,safety)
        else:
            task=scale('intellectual')
            focus=scale('concentrated')
            done=scale('done')
            if math.isfinite(task):
                events[2].append((p,task))
            add(0,task,focus,done)
            add(1,task,focus,done)
            add(7,(task-focus)*.5,done)
            if last is not None:
                t,low,effort=last
                if linked and idx[:-1]==t[:-1]:
                    add(5,low*effort,low,effort)
            pleasure=rating(r['occup_pleasure'])
            require(math.isnan(pleasure) or 0<=pleasure<=100,'Pleasure scale')
            last=idx,1-pleasure/100,.5*(done+scale('motivated'))
    contrasts=[]
    for j,b in enumerate(blocks):
        a=np.array(b)
        require(len(b) and len(set(a[:,0]))>=11,'No independent equation support')
        contrasts.append(([0,0,1,1,2,3,4,4][j],targets[j],a[:,0].astype(int),a[:,1],a[:,2:]))
    visits=[]
    for name,pattern in zip(['room','role','challenge'],events):
        whom,labels=zip(*pattern)
        levels=sorted(set(labels))
        visits.append((name,np.array(whom),np.array([levels.index(k) for k in labels])))
    return cov,owners,visits,contrasts
