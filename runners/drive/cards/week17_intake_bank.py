"""R47 design checks at the promoted grouping structure. No acoustic or rating outcomes.
DESIGN CHECK (2026-12-25)
Lessons read: LESSONS sections 2 to 5 and CONTROLS sections 1 and 6.
Gates, null/alternative/direction: under the null, leakage across roles can inflate
apparent transfer in the positive direction. Under the alternative, unmatched channels bias the gain in the negative direction.
Verdict bands per arm, exhaustive: stop on changed inputs, ties in provenance or
insufficient clusters. Hold a failed bank. All remaining comparisons descriptive.
"""
from pathlib import Path
import time,os
import numpy as np
from runners.stage14.common import read,filehash,REPO,freeze,now,atomic
from .week15 import require,digest
from . import week17 as w,week17_gate as gate,week17_call_control as home

PARENTS=[w.HOLM,'DERIVE-bind','DERIVE-2-cal','DERIVE-2']
MEMORY,FORECAST=4,1800
DOC=w.DESIGN/'R47_COMPARISONS.md'
GRID={'W17-INTAKE-'+arm+'-'+mode:(arm,mode) for arm in ('A4','C1') for mode in ('null','planted')}
UNITS=list(GRID)
ROOT=Path(os.environ['SOUNDING_LINE_DATA_ROOT']).resolve()
R47=ROOT/'_handoffs/repo-requests'/w.REQUEST
SLUG=dict(A4='emogator-wav-projection',C1='crema-d-wav-multimodal')


def location(arm):
    p=(ROOT/'open'/SLUG[arm]).resolve()
    require(p.parent==ROOT/'open','Location')
    return p


def receipt(arm):
    p=location(arm)
    proof=read(w.STATE/(arm+'-projection.json'))
    handoff=read(R47/'READY.json')
    entries=[x for x in handoff['entries'] if x['slug']==SLUG[arm]]
    require(handoff['commission']==w.REQUEST and SLUG[arm] in handoff['slugs'] and len(entries)==1
            and entries[0]['r48_class']=='P' and entries[0]['ready']
            and entries[0]['manifest']['sha256']==proof['entry']==filehash(p/'MANIFEST.json')
            and proof['operator']==filehash(REPO/('tools/week17_'+arm.lower()+'.py'))
            and proof['terms']==filehash(p/'REPORTING_R48.md'),'Promoted source drift')
    for k in ('schema','source','receipt','clocks'):
        rec=entries[0][k]
        f=(ROOT/rec['path']).resolve()
        require(f.parent==p and filehash(f)==rec['sha256'],'Source receipt')
    return proof


def raw(arm,name):
    base=location(arm)
    f=(base/'raw'/name).resolve()
    matches=[r for r in read(base/'MANIFEST.json')['files'] if (ROOT/r['path']).resolve()==f]
    require(f.parent==base/'raw' and len(matches)==1 and matches[0]['bytes']==f.stat().st_size
            and matches[0]['sha256']==filehash(f),'Asset changed')
    return f


def ready():
    home.home()
    for arm in SLUG:
        receipt(arm)
    for code in PARENTS:
        gate.authenticated(code)


def inputs(u):
    arm,_=GRID[u]
    p=location(arm)
    return [DOC,Path(gate.__file__),Path(home.__file__),home.graph.CUSTODY,Path(home.graph.host.__file__),
            REPO/'tools/week17_final_slots.py',REPO/'tests/test_week17_intake_bank.py',
            REPO/('tools/week17_'+arm.lower()+'.py'),R47/'READY.json',w.STATE/(arm+'-projection.json'),
            *[p/n for n in ['READY.json','MANIFEST.json','REPORTING_R48.md','SCHEMA.json','SOURCE.json']]]


def labels(values):
    return np.unique(np.asarray(values),return_inverse=True)[1].reshape(-1)


def layout(arm):
    import pandas as pd
    home.home()
    proof=receipt(arm)
    if arm=='A4':
        cols=['speaker_token','category_code','repetition']
        q=pd.read_csv(raw(arm,'features.csv'),usecols=cols,dtype=str)
        require(len(q)==proof['records']==32090 and q.speaker_token.nunique()==357 and
                q.category_code.nunique()==30 and not q[cols].isna().any().any()
                and not q.duplicated(cols).any(),'A4 keys')
        return labels(q.speaker_token),labels(q.category_code)
    cols=['localid','clipName','queryType']
    q=pd.read_csv(raw(arm,'finishedResponses.csv'),usecols=cols,dtype=str)
    name,clip=np.unique(q.clipName.to_numpy(),return_inverse=True)
    clip=clip.reshape(-1)
    sid=labels([k.split('_')[0] for k in name])
    cls=labels([k.split('_')[2] for k in name])
    mode=q.queryType.to_numpy(int)-1
    who=labels(q.localid)
    require(len(q)==218565 and len(name)==7404 and len(np.unique(sid))==91 and
            len(np.unique(who))==2443 and set(mode)==set(range(3)) and len(np.unique(cls))==6
            and not q.isna().any().any(),'C1 keys')
    return sid,cls,clip,mode,who


def groupmean(values,g,n):
    x=np.asarray(values)
    count=np.bincount(g,minlength=n)
    require(len(count)==n and count.min()>0,'Empty cluster')
    if x.ndim==1:
        return np.bincount(g,weights=x,minlength=n)/count
    return np.column_stack([np.bincount(g,weights=a,minlength=n)/count for a in x.T])


def align(signal,speaker,category):
    """Positive if a held observation lies closer to its own prompt than to the mean rival."""
    require(len(signal)==len(speaker)==len(category) and np.isfinite(signal).all(),'Cues')
    n=int(category.max())+1
    require(n>1 and len(np.unique(speaker))>=11,'No source groups')
    out=np.zeros(len(signal))
    for i in range(5):
        test=(speaker%5)==i
        require(test.any(),'Empty held group')
        mu=groupmean(signal[~test],category[~test],n)
        a=signal[test]
        loss=(a*a).sum(1)[:,None]+(mu*mu).sum(1)[None,:]-2*(a@mu.T)
        own=loss[np.arange(len(a)),category[test]]
        out[test]=(loss.sum(axis=1)-n*own)/(n-1)
    return out


def interval(weighted,seed):
    n=len(weighted)
    require(n>=11 and np.isfinite(weighted).all(),'Insufficient independent clusters')
    g=np.random.default_rng(seed)
    qs=np.concatenate([weighted[g.integers(n,size=(100,n))].mean(1) for _ in range(20)])
    lo,hi=np.quantile(qs,[.025,.975])
    return dict(n=n,mean=float(np.mean(weighted)),lo=float(lo),hi=float(hi),draws=2000)


def split(layout):
    actor,kind,clip,mode,who=layout
    # Independent rater panels with the same clips in every modality.
    side=who%2
    slot=3*clip+mode
    n=3*len(actor)
    counts=np.bincount(2*slot+side,minlength=2*n).reshape(-1,3,2)
    keep=(counts>0).all(axis=(1,2))
    require(keep.sum()>=11 and len(np.unique(actor[keep]))>=11,'Channel support')
    return keep,slot,side,counts.reshape(n,2)


def agreement(layout,parts,answers):
    keep,slot,side,counts=parts
    actor,kind,clip,mode,who=layout
    # Reference half supplies a vote distribution. Score the disjoint half.
    require(len(answers)==len(clip) and answers.min()>=0 and answers.max()<6,'Category coding')
    z=slot*6+answers
    ref=np.bincount(z[side==0],minlength=len(counts)*6)
    take=(side==1)&keep[clip]
    return take,ref[z[take]]/counts[slot[take],0]


def compare(arm,keys,signal,seed,parts=None,answers=None,companions=True):
    actor,kind=keys[:2]
    x=align(signal,actor,kind)
    if arm=='A4':
        return [interval(groupmean(x,actor,int(actor.max())+1),seed)]
    keep,slot,side,counts=parts
    clip,mode,who=keys[2:]
    take,y=agreement(keys,parts,answers)
    c=clip[take]
    group=actor[c]
    n=int(actor.max())+1
    xa=x[keep]-groupmean(x[keep],actor[keep],n)[actor[keep]]
    dx=np.zeros_like(x)
    dx[keep]=xa
    a=dx[c]*y/counts[slot[take],1]
    modes=mode[take]
    scale=np.bincount(actor[keep])[group]
    ids=who[take]
    result=[]
    for weights in ([1.,-1.,0.],[1.,0.,0.],[0.,1.,0.],[0.,0.,1.]):
        v=a*np.take(weights,modes)/scale
        scores=np.bincount(group,weights=v,minlength=n)
        r=interval(scores,seed)
        ok=np.take(weights,modes)!=0.
        t=labels(ids[ok])
        total=np.bincount(t,weights=v[ok])
        r['judges']=interval(total*(len(total)/n),seed+1)
        require(abs(r['mean']-r['judges']['mean'])<1.e-10,'Axis mismatch')
        result.append(r)
        if not companions:
            break
    return result


def panel(u,index,keys,parts):
    arm,mode=GRID[u]
    seed=4137000+10000*UNITS.index(u)+index
    rng=np.random.default_rng(seed)
    speaker,k=keys[:2]
    group=rng.normal(size=(int(speaker.max())+1,4))
    center=rng.normal(size=(int(k.max())+1,4))
    eps=rng.normal(size=(len(k),4))
    if arm=='A4':
        signal=eps+.7*group[speaker]+(.55 if mode=='planted' else 0.)*center[k]
        result=compare(arm,keys,signal,seed+5000)[0]
    else:
        c,channel,judge=keys[2:]
        strength=rng.uniform(-1,1,len(k))
        signal=eps+.6*group[speaker]+(1+.65*strength[:,None])*center[k]
        p=.48+.07*rng.normal(size=len(k))[c]+.07*rng.normal(size=judge.max()+1)[judge]
        if mode=='planted':p+=.31*strength[c]*(channel==0)
        answers=np.where(rng.random(len(c))<np.clip(p,0,1),k[c],rng.integers(6,size=len(c)))
        result=compare(arm,keys,signal,seed+5000,parts,answers,companions=False)[0]
    return bool(result['hi']>result['lo']>0 and ('judges' not in result or
                result['judges']['hi']>result['judges']['lo']>0))


def fixture(u):
    a=np.repeat(np.arange(15),6)
    k=np.tile(np.arange(6),15)
    y=np.eye(6)[k]
    require(np.allclose(align(y,a,k),2.) and np.allclose(align(y*0,a,k),0.),'Geometry')
    return dict(folds=5,panels=200,arm=GRID[u][0],human_outcomes=False)


def assemble(u,d,token,replay=False):
    parts=None
    if not replay:
        keys=layout(GRID[u][0])
        if GRID[u][0]=='C1':parts=split(keys)
    rows=[]
    for start in [0,1,*range(10,200,10)]:
        p=d/f'cell-bank-{start:03d}.json'
        n=1 if start==0 else 9 if start==1 else 10
        if not replay:
            atomic(d/'WORK.json',dict(at=now(),completed=start,total=200))
            t=time.process_time()
            batch=[panel(u,i,keys,parts) for i in range(start,start+n)]
            freeze(p,dict(unit=u,review=token,start=start,batch=batch,sha=digest(batch),cpu=time.process_time()-t))
        r=read(p)
        require(r['unit']==u and r['review']==token and r['start']==len(rows) and
                r['sha']==digest(r['batch']) and len(r['batch'])==n and all(type(b) is bool for b in r['batch']),'Bank checkpoint')
        rows+=r['batch']
    require(len(rows)==200,'Bank length')
    return dict(unit=u,sample=200,rows=[dict(panel_count=200,calls=sum(rows),first_cpu=read(d/'cell-bank-000.json')['cpu'])],
                limit='Synthetic only. Actual observations require all companions and both source controls.')
