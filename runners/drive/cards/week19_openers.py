"""Week 19, MB–MG. Design check dated 28 December 2026.
Lessons 2, 3 and 5 and Controls 6. Leakage inflates null calls and noise hides
plants. Test constructed rivals and recoveries independently. Fail closed on
source drift, a missing condition or disagreement. No partial release.
"""

"""W-only. Answer columns and waveforms are never loaded by these banks."""
from .week19_run import read,sha,STAGE,LOCAL,now,atomic,freeze,need,R,F
from . import week19_membership as members,week19_arrival as arrival,week19_bind as b
from .week19_reconcile import local
from .week19_kernel import rng,test,summarize
import pandas as pd
import numpy as np
HUMAN=False
PEAK=2
FILES=members.FILES+['week19_membership.py','../../../docs/design/stage-15/week19/OPENERS.md']
META='_handoffs/repo-requests/DC-20261228-R49/W19-FEEDBACK-KEYS/'
SIZES={'daunay':(49,382,8),'dices':(172,72103,986),'multi':(506,94342,16447)}
SPEC=dict(doses=[.15,.25,.4],gate_dose=.25,recovery=170)
def source(k):
    need(k in SIZES,'Unregistered')
    key='W19-OPT-'+('daunay-8context-laughs'if k=='daunay'else 'dices990-multipico')
    form=F['forms'][key]
    need(form['target']=='universe' and k in form['sources'] and not form['publish_subgroups'],'Scope')
    meta=b.path(META+'READY.json')
    need(sha(meta)=='b6710d630ad68996e00f4d5dba302e24128e3258775525069f56f40bf9e5c94f' and
         sha(b.path(META+'EVIDENCE.json'))==read(meta)['evidence']['sha256'],'Contributor receipt')
    frame=LOCAL/'r49-history-census'
    proof=local(frame.name)
    need(sha(frame/'STRUCTURE.json')==read(frame/'RESULT.json')['structure'],'Census')
    sr=read(frame/'STRUCTURE.json')[k]
    need(sr['history']['history_resolved'] and not sr['history']['prior_mentions'] and all(sr['whole_floor'].values()),'History')
    return dict(source=k,release=False,answer_access=False,census=proof['terminal'],scope=members.review([k]),
                bank=SPEC,evidence=sha(meta),archive=arrival.review([k]))
def review(args):
    k,=args
    p=STAGE/'REPLIES.json'
    need(p.is_file() and read(p)['verified'] and read(p)['prior']==sha(STAGE/'CLOCK_GRIDS.json'),'Tier 3 pending')
    return dict(**source(k),previous=sha(p))
def ids(col):
    a,_=pd.factorize(col,sort=True)
    need((a>=0).all(),'Missing key')
    return a
def link(a,b0):
    off=a.max()+1
    parents=list(range(off+b0.max()+1))
    def root(x):
        while parents[x]!=x:
            parents[x]=parents[parents[x]];x=parents[x]
        return x
    for i,j in set(zip(a,b0)):parents[root(i)]=root(j+off)
    return np.unique([root(i)for i in a],return_inverse=True)[1]
def layout(k):
    people,rows,h=SIZES[k]
    if k=='daunay':
        f=pd.read_csv(b.one(k,'wav_manifest'),usecols=['clip_token','speaker_token','context_8','is_highpass_75hz'],dtype=str)
        f=f[f.is_highpass_75hz.str.lower().isin(['false','0'])]
        who=ids(f.speaker_token);context=ids(f.context_8)
        need(len(f)==rows and f.clip_token.is_unique and who.max()+1==people and context.max()+1==h,'Voice layout')
        return sounds(who,context)
    columns=('rater_token item_token stem_token'if k=='dices'else 'annotator_token pair_token conversation_token').split()
    f=pd.read_csv(b.one(k,'ratings'),usecols=columns,dtype=str)
    who,item,group=[ids(f[x])for x in columns]
    components=link(item,group)
    need(who.max()+1==people and len(f)==rows and components.max()+1==h and
         not f[columns[:2]].duplicated().any(),'Panel geometry')
    return ratings(who,item,components,k)
def ratings(who,item,component,k):
    n=who.max()+1
    counts=np.bincount(item)[item]
    need(counts.min()>1,'No comparison')
    sides=rng('r49',k,'content').permutation(component.max()+1)[component]%2
    index=who*2+sides
    total=np.bincount(index,minlength=2*n)
    need(((total.reshape(n,2)>0).all(axis=1)).sum()>=11,'Insufficient paired keys')
    def evaluate(y):
        z=(y*counts-np.bincount(item,weights=y)[item])/(counts-1)
        m=(np.bincount(index,z,minlength=2*n)/np.maximum(total,1)).reshape(n,2)
        return np.sign(m[:,0])*m[:,1]
    def simulate(i):
        r=rng('r49',k,i)
        base=r.normal(size=len(item))+.6*r.normal(size=item.max()+1)[item]
        rival=base+.8*r.normal(size=component.max()+1)[component]
        signal=r.normal(size=n)[who]
        def z(x):
            y=(x>0).astype(float) if k=='multi' else np.where(abs(x)<.3,.5,(x>0).astype(float))
            return test(evaluate(y))
        return [abs(z(base)),abs(z(rival)),*(z(rival+d*signal)for d in SPEC['doses'])]
    return simulate,evaluate
def sounds(who,context):
    n=who.max()+1
    idx=who*8+context
    counts=np.bincount(idx,minlength=n*8)
    available=(counts>0).reshape(n,8)
    train=rng('r49','daunay','training').permutation(n)%2==0
    need(min(sum(train),sum(~train))>=11 and available[train].all(axis=0).size==8
         and available[train].any(axis=0).all() and available[~train].any(axis=0).all(),'Training contexts')
    def evaluate(y):
        z=(np.bincount(idx,y,minlength=n*8)/np.maximum(1,counts)).reshape(n,8)
        z-=available*(z.sum(axis=1)/available.sum(axis=1))[:,None]
        z/=np.maximum(1e-12,np.linalg.norm(z,axis=1))[:,None]
        ref=z[train].sum(axis=0)
        score=z@(ref/max(1.e-12,np.linalg.norm(ref)))
        score[train]=0.
        return score
    def simulate(i):
        r=rng('r49','daunay',i)
        raw=r.normal(size=len(who))
        rival=r.normal(size=n)[who]+raw*r.uniform(.65,1.35,n)[who]
        v=r.normal(size=8);v=(v-v.mean())/v.std()
        def z(y):return test(evaluate(y)[~train])
        return [abs(z(raw)),abs(z(rival)),*(z(rival+d*v[context])for d in SPEC['doses'])]
    return simulate,evaluate
def fixture():
    need(link(np.array([0,1,2,3]),np.array([1,1,0,2])).tolist()[0]==
         link(np.array([0,1,2,3]),np.array([1,1,0,2])).tolist()[1],'Linked items')
    people=np.repeat(np.arange(48),8);item=np.tile(np.arange(8),48)
    for name in ['multi','dices']:
        sim,score=ratings(people,item,item,name)
        need(np.all(score(people%2)>0) and not np.any(score(item)) and len(sim(2))==5,'Rater effect')
    sim,score=sounds(people,item)
    need((score(item)>.99).sum()==24 and np.allclose(score(people),0.) and len(sim(1))==5,'Acoustic source')
    return True
def execute(d,rec):
    k=rec['parameters']['source']
    sim,_=layout(k)
    rows={}
    for i in range(200):
        rows[i]=list(map(float,sim(i)))
        if i%10==9:atomic(d/'STEP.json',dict(at=now(),source=k,completed=i+1))
    decision=summarize(rows,SPEC)
    freeze(d/'STRUCTURE.json',dict(statistics=list(rows.values()),decision=decision))
    return dict(source=k,eligible=decision['pass_gate'],release=False,structure=sha(d/'STRUCTURE.json'),human_fold=False)
