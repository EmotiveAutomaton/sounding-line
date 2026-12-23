"""Diary 0057 structural reader. Bind complete cases within each equation and preserve participant clusters.
DESIGN CHECK (2026-12-22)
Lessons read: LESSONS sections 3 to 5 and CONTROLS section 1.
Gates, null/alternative/direction: under the null and under the alternative
require complete records and intact clusters. Failure in either direction
can create a false positive by leakage or a false negative by mispairing.
Verdict bands per arm, exhaustive: withhold unsupported or ambiguous fields,
quarantine failed checks, otherwise retain audited structure only.
"""
import hashlib
import numpy as np
import pandas as pd
from .week15 import require

TRAITS=((5,-10,15,-20,25,-30),(-1,6,11,16,-21,-26),(2,-7,12,-17,22,-27),
        (-3,-8,13,18,23,-28),(4,9,-14,-19,-24,29))
BASE=['bfi2s_'+str(i) for i in range(1,31)]
ROLE=['interaction_partner'+str(i) for i in range(1,6)]
SOCIAL=('status_admired status_respected status_criticised status_ignored comfort int_success '
        'int_proud int_lonely int_anxious').split()
TASK='done intellectual motivated concentrated overwhelmed occup_success occup_proud'.split()
INDEX=['id','wave','day','beep']
COLUMNS=INDEX+['interaction','occup_pleasure']+ROLE+SOCIAL+TASK
CLOCK=['created_esm','ended_esm']


def inventory(frame):
    require(frame.id.notna().all() and frame.id.is_unique,'Trait identifier')
    t=frame.set_index('id')[BASE].dropna().astype(float)
    require(t.isin(range(1,6)).all().all(),'Baseline range')
    items=t.to_numpy().T
    scores=np.column_stack([np.mean([items[i-1] if i>0 else 6-items[-i-1] for i in domain],axis=0)
                          for domain in TRAITS])
    return pd.DataFrame(scores,index=t.index)


def route(f):
    labels=f['interaction']
    require(set(labels.dropna())=={1,2} and not labels.isna().any(),'Unknown route')
    require(f[INDEX[:3]].notna().all().all(),'Missing participant, wave or day')
    if not f.beep.isna().all():
        require(f.beep.notna().all() and (f.beep>0).all() and
                (f.beep%1==0).all() and not f.duplicated(INDEX).any(),'Ambiguous timing')
    return labels.eq(1),labels.eq(2)


def answered_clock(prompts):
    """Pair before item/branch filtering. A missing scheduled key is never imputed."""
    require(set(CLOCK)<=set(prompts) and prompts.beep.isna().all(),'Answered clock only')
    f=prompts.copy()
    for k in CLOCK:
        f[k]=pd.to_datetime(f[k],format='%Y-%m-%dT%H:%M:%SZ',utc=True,errors='raise')
    start,end=f.created_esm,f.ended_esm
    require(start.notna().all() and not f.duplicated(['id','created_esm']).any(),'Creation timestamp')
    day=start.dt.floor('D')
    wrong=f.day.ne((day-day.groupby(f.id).transform('min')).dt.days+1)
    bad=wrong|end.isna()|end.lt(start)|f.duplicated(['id','ended_esm'],keep=False)
    f['_valid']=~bad.groupby(f.id).transform('any')
    f=f.sort_values(['id','ended_esm','created_esm']).reset_index(drop=True)
    same=f[INDEX[:3]].eq(f[INDEX[:3]].shift()).all(axis=1)
    f['_adjacent']=same&f._valid&f.ended_esm.shift().lt(f.created_esm)
    return f


def extract(base,prompts):
    route(prompts)
    x=inventory(base)
    answered=prompts.beep.isna().all()
    ordered=answered_clock(prompts) if answered else prompts.sort_values(INDEX)
    f=ordered[ordered.id.isin(x.index)].reset_index(drop=True)
    idx=pd.Index(f.id.unique()).sort_values()
    who=idx.get_indexer(f.id)
    require((who>=0).all() and len(idx)>=11,'Diary participants')
    traits=x.loc[idx].to_numpy()
    groups=np.array([int(hashlib.sha256(f'W16|0057|{i}'.encode()).hexdigest(),16)%5
                     for i in idx])
    social,task=route(f)
    first=f[ROLE].bfill(axis=1).iloc[:,0]
    entries=[]
    for label,mask,categories in [('room',social|task,f.interaction),
           ('role',social&first.notna(),first),
           ('challenge',task&f.intellectual.notna(),f.intellectual)]:
        entries.append((label,who[mask],np.unique(categories[mask],return_inverse=True)[1]))
    def z(k):
        a=f[k].where(social if k in SOCIAL else task)
        require(a.dropna().between(1,6).all(),'Item range '+k)
        return (a-3.5)/2.5
    recognition=(z('status_admired')+z('status_respected')+z('comfort'))/3
    negative=(z('status_criticised')+z('status_ignored'))/2
    relation=(z('comfort')-negative)/2
    pleasure=f.occup_pleasure.where(task)
    require(pleasure.dropna().between(0,100).all(),'Task pleasure scale')
    adjacent=(f._adjacent if answered else
              f[INDEX[:3]].eq(f[INDEX[:3]].shift()).all(axis=1)&(f.beep.diff()==1))
    lag=adjacent&task&task.shift(fill_value=False)
    low=(1-pleasure/100).shift().where(lag)
    effort=((z('motivated')+z('done'))/2).shift().where(lag)
    conditions=[(0,'occup_success',z('intellectual'),[z('concentrated'),z('done')]),
                (0,'occup_proud',z('intellectual'),[z('concentrated'),z('done')]),
                (1,'int_success',recognition,[negative]),(1,'int_proud',recognition,[negative]),
                (2,'int_lonely',relation,[recognition]),
                (3,'motivated',low*effort,[low,effort]),
                (4,'int_anxious',negative,[z('comfort')]),
                (4,'overwhelmed',(z('intellectual')-z('concentrated'))/2,[z('done')])]
    equations=[]
    for axis,k,cue,other in conditions:
        rows=pd.concat([2.5*z(k)+2.5,cue,*other],axis=1)
        use=rows.notna().all(axis=1)
        a=rows[use].to_numpy(dtype=float)
        person=who[use]
        require(len(np.unique(person))>=11 and np.all(person[1:]>=person[:-1]),'Incomplete equation')
        equations.append((axis,k,person,a[:,0],a[:,1:]))
    return traits,groups,entries,equations


def fixture():
    q=20
    base=pd.DataFrame({'id':range(q)})
    for j in range(1,31):
        base['bfi2s_'+str(j)]=5 if any(j in d for d in TRAITS) else 1
    require((inventory(base).to_numpy()==5).all(),'Reversal')
    records=[]
    for i in range(q):
        for day in [1,2]:
            for beep,activity in [(1,1),(2,2),(3,2),(5,2)]:
                r=dict.fromkeys(COLUMNS,3)
                r.update(id=i,wave=1,day=day,beep=beep,interaction=activity,occup_pleasure=30)
                records.append(r)
    frame=pd.DataFrame(records)
    a,g,entry,eq=extract(base,frame.sample(frac=1,random_state=9))
    require(len(eq[5][2])==2*q and len(eq[0][2])==6*q and len(eq[2][2])==2*q,
            'Route, day boundary or missed beep')
    return frame,base
