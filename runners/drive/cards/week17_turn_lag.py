"""Overlap-preserving checks at the registered five-turn AnnoMI horizon.
DESIGN CHECK (2026-12-24)
Lessons read: LESSONS sections 2 to 5 and CONTROLS sections 1 and 6.
Gates, null/alternative/direction: adjacent forecast windows reuse
observations. Generating unrelated histories can understate variability.
Retain the actual order and the two roles while inventing continuous
within-session response paths with known joint structure.
Verdict bands per arm, exhaustive: refuse lost or duplicated time keys,
changed inputs and failed replays. Carry through original exclusions.
Over ten calls per null excludes the term at this horizon and role.
Only verified descriptive checks, no extra protected contrast.
"""
from pathlib import Path
import numpy as np
from runners.stage14.common import REPO,read,now,atomic,freeze
from .week15 import digest,require
from . import week17 as w,week17_annomi as one,week17_joint_records as auth

bank=one.bank
PARENTS=one.PARENTS
MEMORY,FORECAST=4,3000
WORLDS=[(name,dose) for name,dose in bank.WORLDS if name.startswith('dialog1-')]
ROLES=('client','therapist')
GRID={f'W17-DERIVE-2-delay-{role}-{label[8:]}':(role,label,dose)
      for label,dose in WORLDS for role in ROLES}
UNITS=list(GRID)
METHODS=one.METHODS


def ready():
    one.ready()
    for u in one.UNITS:
        auth.engineering(u)
    require(len(GRID)==20 and len(WORLDS)==10,'Grid')


def inputs(u):
    require(u in GRID,'Scope')
    return one.inputs(one.UNITS[0])+[Path(one.__file__),REPO/'tools/week17_dialogue_slots.py',
        w.DESIGN/'FIVE_TURNS.md',REPO/'tests/test_week17_turn_lag.py']+[
        w.RAW/v/n for v in one.UNITS for n in ('COMPLETE.json','CHECKS.json','RESULT.json')]


def windows(index,roles,sessions,role):
    a=np.arange(15,len(index)-5)
    # Each source session has strictly increasing integer utterance keys.
    a=a[(roles[a]==role)&(roles[a+5]!=role)&(sessions[a-15]==sessions[a+5])
          &(index[a+5]-index[a-15]==20)]
    hist=a[:,None]+np.arange(-15,1)
    mine=roles[hist]==role
    good=(mine.sum(1)>=2)&(mine.sum(1)<=14)
    peer=np.sort(np.where(mine,-1,hist),axis=1)[:,-2:]
    return hist[good],peer[good],a[good]+5,sessions[a[good],None]


def layout(role):
    import pandas as pd
    cols=['transcript_id','utterance_id','interlocutor','annotator_id']
    t=pd.read_csv(one.source.paths()[2],usecols=cols)
    keys=cols[:2]
    grouped=t.groupby(keys,sort=True)
    require(len(t)==13551 and len(grouped)==9699 and t.transcript_id.nunique()==133
        and grouped.size().value_counts().to_dict()=={1:9271,10:428}
        and not t[cols].isna().any().any() and not t.duplicated(keys+['annotator_id']).any()
        and grouped.interlocutor.nunique().max()==1,'Structural assignment')
    seq=t.drop_duplicates(keys).sort_values(keys)
    ids=np.unique(seq.transcript_id,return_inverse=True)[1]
    pos=seq.utterance_id.to_numpy()
    require(set(seq.interlocutor)==set(ROLES) and
         ((np.diff(ids)>0)|(np.diff(pos)>0)).all(),'Actor or sequence')
    roles=(seq.interlocutor.to_numpy()=='therapist').astype(int)
    parts=windows(pos,roles,ids,ROLES.index(role))
    require(len(np.unique(parts[-1]))>=11 and len(parts[-1])>60,'Sparse schedule')
    reset=np.r_[True,(np.diff(ids)!=0)|(np.diff(pos)!=1)]
    return ids,roles,reset,parts


def simulate(layout,label,dose,i):
    ids,roles,reset,parts=layout
    hist,peer,at,groups=parts
    tag=label.split('-')[1]
    rng=np.random.default_rng(17997000+i+1000*['smooth','axes','k4','k8','k10','k14'].index(tag))
    k=2 if tag=='axes' else 14 if tag=='smooth' else int(tag[1:])
    n=len(ids)
    angle=np.arange(14)*2*np.pi/14
    loads=np.stack([np.sin(angle),np.cos(angle)]) if k==2 else np.eye(k)[:,np.arange(14)%k]
    chi=np.sqrt(rng.chisquare(4,size=(int(ids.max())+1,1))/4.)[ids]
    def path(a):
        eps=rng.standard_normal((n,k))
        # The state resets at every gap and session boundary. No state
        # crosses a missing event. One simulated turn has one value.
        prev=np.zeros_like(eps[0])
        b=np.sqrt(1-a*a)
        for j in range(n):
            prev=eps[j] if reset[j] else a*prev+b*eps[j]
            eps[j]=prev
        return eps@loads
    x=path(.73)
    if dose:
        fast=path(.18)
        wash=path(.966)
        x=(x+dose*(fast*.45+wash))/np.sqrt(1+dose*dose*(1+.45**2))
    x=(x+.25*bank.errors((n,14),rng))/np.sqrt(1+.25**2)/chi
    x=np.maximum(x-.940964577235181,0)
    raw=x[hist]
    data=dict(history=raw,other=x[peer],future=x[at,:10],role=roles[hist[:,-1]].astype(float),
           appraisal=raw[:,-1,1:5],action=raw[:,-1,5:9],ratings=raw[:,-1,-3:])
    return data,groups


def panel(layout,label,dose,i):
    data,groups=simulate(layout,label,dose,i)
    rows=[]
    for fold in range(4):
        rows.extend(one.forecast(data,groups,fold,lambda _:None))
    require(len({r['group'] for r in rows})==len(rows)==len(np.unique(groups))
          and sum(r['n'] for r in rows)==len(groups),'Lost session')
    mean=np.array([r['totals'] for r in rows]).sum(0)/len(groups)
    return dict(index=i,mean=mean.tolist(),floor=float((data['history']==0).mean()))


def fixture(u):
    require(u in GRID,'Scope')
    index=np.arange(50)
    session=index//25
    r=index%2
    hist,peer,future,group=windows(index,r,session,0)
    require(len(hist)>0 and np.all(hist[:,-1]+5==future)
          and np.array_equal(session[hist[:,0]],session[future])
          and (peer<hist[:,-1,None]).all() and (r[peer]==1).all(),'Temporal leakage')
    ids=index.copy()
    ids[18:]+=1
    q,_,f,_=windows(ids,r,session,0)
    require(not np.any((q[:,0]<18)&(f>=18)),'Bridged gap')
    return dict(history=16,horizon=5,paired=True,methods=list(METHODS))


def assemble(u,d,token,replay=False):
    role,label,dose=GRID[u]
    if not replay:
        ready()
        design=layout(role)
        g=design[-1][-1]
        meta=dict(origins=len(g),sessions=len(np.unique(g)),
                  sha=digest([x.tolist() for x in design[-1]]))
        freeze(d/'cell-design.json',dict(unit=u,review=token,data=meta,sha=digest(meta)))
    checks=read(d/'cell-design.json')
    schedule=checks['data']
    require(checks['unit']==u and checks['review']==token and checks['sha']==digest(schedule)
            and schedule['sessions']>=11,'Assignment integrity')
    rows=[]
    for k in range(0,200,5):
        path=d/f'cell-delay-{k:03d}.json'
        if not replay:
            atomic(d/'WORK.json',dict(at=now(),panels=k,total=200))
            chunk=[panel(design,label,dose,i) for i in range(k,k+5)]
            freeze(path,dict(unit=u,review=token,rows=chunk,sha=digest(chunk)))
        row=read(path)
        require(row['unit']==u and row['review']==token and digest(row['rows'])==row['sha']
                and [z['index'] for z in row['rows']]==list(range(k,k+5)),'Checkpoint')
        rows.extend(row['rows'])
    v=np.array([p['mean'] for p in rows])
    floor=float(np.mean([p['floor'] for p in rows]))
    require(v.shape==(200,len(METHODS)+1) and np.isfinite(v).all() and .76<floor<.84,'Validity')
    return dict(unit=u,sample=200,rows=[dict(schedule=schedule,role=role,world=label,
          calls=(v[:,1:]>=.005).sum(0).tolist(),mean=v.mean(0).tolist(),floor=floor)],
          limit='Synthetic five-turn qualification only. No human labels, text or protected contrast.')
