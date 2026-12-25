"""Cross-check surviving DERIVE-2 comparisons on original held units only.

DESIGN CHECK (2026-12-25)
Lessons read: LESSONS sections 2 to 5 and CONTROLS sections 1 and 6.
Gates, null/alternative/direction: under the null, treating phases as independent
drives precision up falsely. Under the alternative, unequal row weights can reverse
the direction of a paired difference. Match both rivals, resample whole units in
the same draws and collapse phases before resampling. Do not rank missing terms.
Verdict bands per arm, exhaustive: hold malformed or partial inputs. Suppress
unsupported or constant columns. Otherwise descriptive only, with no new lead.
"""
from pathlib import Path
import numpy as np
from runners.stage14.common import REPO,read,freeze,atomic,filehash,now
from .week15 import digest,require
from . import week17 as w, week17_joint_records as auth, week17_gate as gate
from . import week17_burst as actor, week17_dialog_temporal as film, week17_diffusion as transfer
from . import week17_annomi as turn, week17_vocal as culture

DOC=w.DESIGN/'COMPARISONS.md'
PARENTS=[w.HOLM,'DERIVE-2-cal','DERIVE-bind']
MEMORY,FORECAST=2,120
ARMS={'actor':(actor,'cell-burst.json'),'film':(film,'cell-held.json'),
      'transfer':(transfer,'cell-transfer.json'),'dialogue':(turn,'cell-dialogue.json'),
      'culture':(culture,'cell-vocal.json')}
GRID={'W17-DERIVE-2-contrast-'+k:k for k in ARMS}
UNITS=list(GRID)


def inputs(u):
    op,name=ARMS[GRID[u]]
    paths=[Path(x.__file__) for x in (op,auth,gate)]+[
        REPO/'tools/week17_comparison_slots.py',REPO/'tests/test_week17_comparisons.py',DOC]
    for v in op.UNITS:
        d=auth.engineering(v)
        paths.extend(d/f for f in (name,'RESULT.json','COMPLETE.json','CHECKS.json','COST.json'))
    return paths


def ready():
    for parent in PARENTS:
        gate.authenticated(parent)
    for u in UNITS:
        require(all(p.is_file() for p in inputs(u)),'Missing source component')


def original(k):
    op,cell=ARMS[k]
    result=[]
    for v in op.UNITS:
        d=auth.engineering(v)
        record=read(d/cell)
        require(record['unit']==v and record.get('review',record.get('token'))==read(d/'COMPLETE.json')['review'],
                'Source identity')
        payload=record['rows' if k=='actor' else 'data']
        require(record['sha']==digest(payload),'Invalid source digest')
        result.append(payload)
    return result


def paired(x):
    require(x.ndim==2 and x.shape[1]>1 and np.isfinite(x).all(),'Shape')
    return np.column_stack([x[:,1:],x[:,1:]-x[:,[0]]])


def comparison(methods,v,low,high):
    n=len(methods)
    require(0<n==len(set(methods)) and all(1<=j<=15 for j in methods),'Methods')
    v,low,high=map(np.asarray,(v,low,high))
    require(v.shape==low.shape==high.shape==(2*n,) and np.isfinite([v,low,high]).all()
            and np.all(low<=high),'Paired intervals')
    ans={}
    for i,j in enumerate(methods):
        indices=[i,n+i]
        ans[str(j)]=(dict(mean=v[indices].tolist(),low=low[indices].tolist(),high=high[indices].tolist())
                     if (high[indices]>low[indices]).all() else dict(hold='Flat interval'))
    keep=[j for j in methods if 'mean' in ans[str(j)]]
    by_gain=sorted({ans[str(j)]['mean'][0] for j in keep},reverse=True)
    return dict(order=['drift','axes'],methods=ans,descriptive_ties=[
        [j for j in keep if ans[str(j)]['mean'][0]==gain] for gain in by_gain])


def aggregate(keys,mass,totals,methods,seed,cross=False,equal=False):
    n=np.asarray(mass,float)
    x=np.asarray(totals,float)
    require(len(keys)==len(set(keys))==len(n) and len(n)>=11 and x.shape==(len(n),len(methods)+1)
            and (n>0).all() and np.all(n==np.floor(n)),'Missing or duplicate sampling block')
    y=paired(x/n[:,None])
    if equal:
        n=np.ones_like(n)
    rng=np.random.default_rng(seed)
    a,b=np.unique([k[0] for k in keys],return_inverse=True)
    require(len(a)>=11,'Too few groups')
    if cross:
        c,r=np.unique([k[1] for k in keys],return_inverse=True)
        require(len(c)>=3,'Missing second axis')
    values=[]
    for _ in range(20):
        w1=rng.multinomial(len(a),np.full(len(a),1/len(a)),size=100)[:,b]
        if cross:
            w1*=rng.multinomial(len(c),np.full(len(c),1/len(c)),size=100)[:,r]
        require(np.all(w1@n>0),'Empty cross')
        z=(w1@(n[:,None]*y))/(w1@n)[:,None]
        direct=np.average(y,weights=w1[0]*n,axis=0)
        require(np.allclose(z[0],direct,rtol=1.e-11,atol=1.e-13),'Weights')
        values.append(z)
    lo,hi=np.quantile(np.vstack(values),[.025,.975],axis=0)
    return dict(seed=seed,draws=2000,blocks=len(n),equal=equal,table=comparison(
        methods,np.average(y,weights=n,axis=0),lo,hi))


def crossed(records,phases):
    require(len(records)==9*phases,'Partial cross')
    merged={}
    for i,part in enumerate(records):
        if phases>1:
            require((part['phase'],part['fold'])==divmod(i,9),'Phase order')
        for row in part['rows']:
            key=tuple(row['panel'])
            block=merged.setdefault(key,{})
            phase=i//9
            require(phase not in block and row['n']>0,'Repeated crossing')
            block[phase]=row
    keys=sorted(merged)
    require(len(keys)>0 and all(len(merged[k])==phases for k in keys),'Incomplete phase support')
    return keys,[sum(t['n'] for t in merged[k].values()) for k in keys],[
        np.sum([t['totals'] for t in merged[k].values()],axis=0) for k in keys]


def compute(k):
    records=original(k)
    out={}
    if k=='actor':
        require(len(records)==4,'Actor folds')
        for q,edition in enumerate(('Speech','Song')):
            cells=[r[q] for r in records]
            require(all(t['edition']==edition for t in cells),'Edition')
            weight=[m for t in cells for m in t['weights']]
            scores=[v for t in cells for v in t['totals']]
            require(len(weight)==24 and sum(weight)==actor.KINDS[edition],'Missing actors')
            out[edition]=aggregate([(i,) for i in range(24)],weight,scores,list(range(1,8)),
                                   17182501+q,equal=True)
    elif k=='culture':
        rec,=records
        require(rec['sites']==21 and rec['draws']==2000,'Culture support')
        v=np.asarray(rec['mean'])
        z=np.asarray(rec['interval'])
        require(np.allclose(v[2],v[1]-v[0]),'Unpaired registers')
        for j in range(3):
            out[str(j)]=dict(draws=2000,table=comparison(list(range(1,8)),v[j],z[0,j],z[1,j]))
        out['2']['table'].pop('descriptive_ties')
    elif k=='dialogue':
        require(len(records)==8,'Role coverage')
        for i,role in enumerate(['client','therapist']):
            parts=records[4*i:4*i+4]
            require(all((t['fold'],t['role'],t['methods'])==(q,role,list(turn.METHODS))
                        for q,t in enumerate(parts)),'Role order')
            rows=[r for t in parts for r in t['rows']]
            out[role]=aggregate([(r['group'],) for r in rows],[r['n'] for r in rows],
                [r['totals'] for r in rows],list(turn.METHODS),17182510+i)
    else:
        if k=='film':
            require(len({t['groups'] for t in records})==1,'Raters changed')
        keys,n,x=crossed(records,1 if k=='film' else 5)
        out[k]=aggregate(keys,n,x,list(range(1,11)),17182520+int(k=='transfer'),cross=True)
    return out


def fixture(u):
    a=np.array([[.1,.2,.05],[0.,.5,-.2]])
    require(np.allclose(paired(a),[[.2,.05,.1,-.05],[.5,-.2,.5,-.2]]),'Rival sign')
    return dict(arm=GRID[u],order=['drift','axes'],draws=2000,release=False)


def assemble(u,d,token,replay=False):
    path=d/'cell-compare.json'
    if not replay:
        atomic(d/'WORK.json',dict(at=now(),phase='Paired reaggregation'))
        a=compute(GRID[u])
        require(compute(GRID[u])==a,'Replay differs')
        freeze(path,dict(unit=u,review=token,data=a,sha=digest(a),release=False))
    rec=read(path)
    require(rec['unit']==u and rec['review']==token and not rec['release'] and
            rec['sha']==digest(rec['data']) and rec['data'],'Integrity')
    return dict(unit=u,sample=len(rec['data']),rows=[dict(checked=True,release=False)],
        limit='Local descriptive comparison. Each archive and horizon keeps its own estimable methods.')
