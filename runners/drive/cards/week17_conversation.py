"""Two whole-dialogue components of SOCIAL-4. No text leaves the native job.
DESIGN CHECK (2026-12-24)
Lessons read: LESSONS sections 2 to 5 and CONTROLS sections 1 and 6.
Gates, null/alternative/direction: aliases and duplicated annotators can
inflate or reverse a dialogue association. Collapse only identical turn keys.
Verdict bands per arm, exhaustive: refuse wrong bytes, changing speakers or
invalid controls. Hold insufficient groups and degenerate intervals. Otherwise
store local descriptions with no causal or individual reading.
"""
from pathlib import Path
import re
import numpy as np
from runners.stage14.common import REPO,now,read,filehash,freeze,atomic
from .week15 import digest,require
from . import week17 as w,week17_bind as bind,week17_gate as gate,week17_coef as coef

PARENTS=[w.HOLM,'SOCIAL-4-cal','SOCIAL-bind']
UNITS=['W17-SOCIAL-4-conversation-'+s for s in ('esconv','annomi')]
MEMORY,FORECAST=3,150
SHA=['aa0556c5b330562ba009c1cd5137486bfa2a7255f33225a6524cd58f7efdd9af',
     'd21bad5409d88ecbca18abfee26a8c188d09c34b03962cb53a4c30d8de95b279',
     '3b60fec5e9d83cbb18ade0e412fb9afaef3b81724748a5d715f844bdd7432c9f']
SAD=re.compile(r'\b(?:sad(?:ness)?|depress(?:ed|ing|ion)|hopeless(?:ness)?|helpless(?:ness)?|heartbroken|miserable|despair|powerless|not sure (?:how|what)|cannot help|can.t help|don.t know (?:how|what))\b',re.I)
CARE={'Question','Questions','Providing Suggestions','Direct Guidance',
      'Affirmation and Reassurance','Approval and Reassurance'}
ADVISE={'Providing Suggestions','Direct Guidance'}
OTHER={'Others','Other','Self-disclosure','Reflection of feelings','Information',
       'Restatement or Paraphrasing','Restatement'}


def ready():
    require(gate.audit('SOCIAL-4')['passed'],'Calibration')
    gate.authenticated(w.HOLM)


def paths():
    return [bind.one('esconv',x+'.json') for x in ('ESConv','FailedESConv')]+[
        bind.one('annomi-full-transcripts','AnnoMI-full.csv')]


def inputs(u):
    i=UNITS.index(u)
    group='esconv' if not i else 'annomi-full-transcripts'
    root=bind.folder(group)
    parent=gate.authenticated('SOCIAL-bind')[0]
    item=read(parent/'RESERVATION.json')['review']
    pins=read(w.STATE/'reviews'/item['review'])['pins']
    files=[root/'SOURCE.json',root/'REPORTING_R48.md']
    for p in files:
        require(filehash(p)==pins[str(p.resolve())],'Metadata')
    for j in ([2] if i else [0,1]):
        f=paths()[j]
        require(f.resolve().is_relative_to(root.resolve()) and filehash(f)==SHA[j],'Source')
        files.append(f)
    return files+[Path(m.__file__) for m in (coef,bind,gate)]+[
        w.DESIGN/'CONVERSATION.md',REPO/'tools/week17_companion_slots.py',
        REPO/'tests/test_week17_conversation.py']


def estimate(key,y,x=None,z=(),group=None):
    y=np.asarray(y,float)
    if group is None:
        group=np.arange(len(y))
    n=len(np.unique(group))
    withheld=dict(term=key,withheld=True)
    if n<11:
        return withheld
    if x is None:
        ix=np.unique(group,return_inverse=True)[1]
        a,b=np.bincount(ix,y),np.bincount(ix)
    else:
        x=np.asarray(x,float)
        if min(len(np.unique(group[x==level])) for level in (0,1))<11:
            return withheld
        a,b=coef.partial(x,y,z,group)
    if np.sum(b>1e-12)<11:
        return withheld
    val,reps=coef.draws(np.random.default_rng(171604),a,b)
    lo,hi=np.quantile(reps,[.025,.975])
    if hi-lo<1.e-10:
        return withheld
    return dict(term=key,n=n,estimate=val,low=float(lo),high=float(hi))


def marker(t):
    label=t['annotation']['strategy']
    require(label in CARE|OTHER,'Changed strategy')
    return [int(label in CARE),int(bool(SAD.search(t['content']))),int(label in ADVISE)]


def phases(turns,role):
    n=len(turns)
    first=[marker(t) for t in turns[:4] if t['speaker']==role]
    last=[marker(t) for t in turns[n*2//3:] if t['speaker']==role]
    if not first or not last or n*2//3<4:
        return None
    return np.mean(first,axis=0),np.mean(last,axis=0)


def support():
    v=[]
    for failed,(role,n,path) in enumerate(zip(['supporter','listener'],[1300,196],paths()[:2])):
        data=read(path)
        require(len(data)==n,'ESConv size')
        for d in data:
            turns=d['dialog']
            require(all(t['speaker'] in {role,('seeker','speaker')[failed]} for t in turns),'Missing code')
            if d['emotion_type'].lower().strip() not in {'sadness','depression'}:
                continue
            q=phases(turns,role)
            if q is None:
                continue
            early,last=q
            distress=float(d['survey_score']['seeker']['initial_emotion_intensity'])
            v.append([failed,len(turns),distress,early[0]-early[1],*(last-early)])
    require(len(v)>0 and np.isfinite(v).all(),'No eligible dialogues')
    a=np.asarray(v)
    terms=[estimate('care minus sadness '+s,a[a[:,0]==i,3]) for i,s in enumerate(['original file','failed file'])]
    levels=sorted(set(a[a[:,0]==0,2])&set(a[a[:,0]==1,2]))
    matched=a[np.isin(a[:,2],levels)]
    controls=[matched[:,1]]+[(matched[:,2]==level).astype(float) for level in levels[1:]]
    for j,k in enumerate(['care','sadness words','suggestions']):
        terms.append(estimate('late minus early '+k,matched[:,j+4],matched[:,0],controls))
    return dict(total=1496,eligible=len(a),paired_support=len(matched),terms=terms)


def flatten(df):
    key=['transcript_id','utterance_id']
    require(not df[key+['interlocutor','utterance_text']].isna().any().any(),'Missing turn')
    g=df.groupby(key,sort=True)
    require(g[['interlocutor','utterance_text']].nunique().to_numpy().max()==1,'Inconsistent turns')
    y=df[key+['interlocutor']].copy()
    y['reflection']=df['main_therapist_behaviour'].eq('reflection').astype(float)
    y['distress']=df.utterance_text.str.contains(SAD).astype(float)
    for label in ['change','sustain']:
        y[label]=df['client_talk_type'].eq(label).astype(float)
    return y.groupby(key,sort=True).agg(dict(interlocutor='first',reflection='mean',distress='mean',
                                             change='mean',sustain='mean')).reset_index()


def annomi():
    import pandas as pd
    raw=pd.read_csv(paths()[2],usecols='transcript_id utterance_id interlocutor utterance_text annotator_id timestamp main_therapist_behaviour client_talk_type'.split())
    require(len(raw)==13551 and raw.transcript_id.nunique()==133,'Changed AnnoMI')
    group=raw.groupby(['transcript_id','utterance_id'])
    require(group.size().value_counts().to_dict()=={1:9271,10:428} and
            group.timestamp.nunique().max()==1 and
            not raw.duplicated(['transcript_id','utterance_id','annotator_id']).any(),'Annotation clock')
    turns=flatten(raw)
    sequences=[]
    for i,(_,df) in enumerate(turns.groupby('transcript_id')):
        stream=list(df.itertuples(index=False))
        for prev,answer,nxt in zip(stream,stream[1:],stream[2:]):
            if (prev.interlocutor,answer.interlocutor,nxt.interlocutor)!=('client','therapist','client'):
                continue
            sequences.append([i,prev.distress,prev.sustain,answer.reflection,nxt.change-nxt.sustain,
                              prev.change,len(stream)])
    g,v,s,r,y,c,n=np.array(sequences).T
    terms=[estimate('distress words to reflection',r,v,[s,c,n],g),
           estimate('majority reflection to change versus sustain',y,(r>.5).astype(float),[v,s,c,n],g)]
    return dict(total=133,eligible=len(np.unique(g)),turns=len(turns),windows=len(g),terms=terms)


def fixture(u):
    require(u in UNITS,'Unit')
    trial=[dict(speaker='listener',content='sad',annotation=dict(strategy='Questions'))]*9
    require(np.allclose(phases(trial,'listener'),[[1.,1.,0.]]*2),'Alias')
    require(estimate('suppressed',np.arange(10.))['withheld'],'Floor')
    return dict(first=4,fold='dialogue',draws=2000)


def assemble(u,d,token,replay=False):
    p=d/'cell-conversation.json'
    i=UNITS.index(u)
    if not replay:
        ready()
        atomic(d/'WORK.json',dict(at=now(),step='whole dialogues'))
        data=(support,annomi)[i]()
        freeze(p,dict(unit=u,token=token,data=data,sha=digest(data)))
    r=read(p)
    a=r['data']
    require(r['unit']==u and r['token']==token and digest(a)==r['sha'] and len(a['terms'])==(5,2)[i],'Replay')
    for row in a['terms']:
        if not row.get('withheld'):
            require(row['n']>=11 and row['low']<row['high'] and np.isfinite(row['estimate']),'Ineligible')
    return dict(unit=u,sample=a['total'],rows=[dict(verified=True)],
                limit='Descriptive annotations and word markers only. No claim of internal states or causal failure.')
