"""PERSON-3 local exact-roster comparison with one disclosure decision.
DESIGN CHECK (2026-12-24)
Lessons read: LESSONS sections 2 to 5 and CONTROLS sections 1 and 6.
Gates, null/alternative/direction: endogenous community statistics and
comment volumes can inflate apparent expression. Sparse communities can
dilute it. Delete full writers from room statistics, retain all writers.
Verdict bands per arm, exhaustive: refuse changed identities, freeze the
entire sealed arm on failed disclosure, otherwise return aggregate descriptions.
"""
import csv
import re
import tempfile
from pathlib import Path
from collections import defaultdict
import numpy as np
from runners.stage14.common import REPO,read,filehash,freeze,atomic,now
from .week15 import require,digest
from . import week17 as w,week17_gate as gate,week17_bind as bind
from . import week17_language as text,week17_joint_records as auth
from runners.drive.sealed import week8_dp_source as dp,week8_tmp4 as census

PARENTS=[w.HOLM,'PERSON-3-cal','PERSON-bind']
UNITS=['W17-PERSON-3']
MEMORY,FORECAST=6,7200
ASSERT=re.compile(r'\b(?:must|clearly|certainly|obviously|definitely|in fact|no doubt|wrong|correct)\b',re.I)
STRESS=re.compile(r'\b(?:worr(?:y|ied)|anxious|stressed|stress|afraid|upset|frustrated|angry)\b',re.I)
MARKERS=(*text.TOKENS,ASSERT,STRESS)
TERMS=('predictive','exploration','interpersonal','hedging')


def ready():
    meta=read(auth.readers.ROOT/'custody.json')
    require(auth.host.machine()==meta['machine'],'Workstation required')
    require(gate.audit('PERSON-3')['passed'],'Simulation hold')
    gate.authenticated(w.HOLM)
    item=gate.authenticated('PERSON-bind')[0]
    row,=[r for r in read(item/'RESULT.json')['rows'] if r['source']=='PANDORA']
    require(row.get('people')==868,'Exact prior roster required')


def inputs(u):
    require(u in UNITS,'Assignment')
    q=gate.authenticated('PERSON-bind')[0]
    pins=read(w.STATE/'reviews'/read(q/'RESERVATION.json')['review']['review'])['pins']
    root=bind.folder('private/pandora')
    checked=[bind.TMP,bind.COUNT,root/'SOURCE.json',root/'REPORTING_R48.md',
             Path(dp.__file__),Path(dp.dj.__file__),Path(census.__file__),
             bind.SEAL/'week6-sm-science/independent_release.py',bind.SEAL/'r48_forms.py']
    for f in checked:
        require(pins.get(str(f.resolve()))==filehash(f),'Source metadata')
    entries=[auth.readers.ROOT/'custody.json',REPO/'tools/week17_companion_slots.py',
             REPO/'tests/test_week17_private_review.py',w.DESIGN/'WRITER_ROOMS.md']
    for k in text.UNITS:
        d=auth.engineering(k)
        entries.extend([d/'COMPLETE.json',d/'cell-language.json'])
    return checked+entries+[Path(m.__file__) for m in (text,text.src,auth,auth.host,auth.readers,bind,gate)]


def others(x,room):
    """Exactly one row per author and room. A singleton has no empirical reference."""
    size=np.bincount(room)[room]-1
    remain=np.zeros((room.max()+1,x.shape[1]))
    np.add.at(remain,room,x)
    v=(remain[room]-x)/np.maximum(size,1)[:,None]
    return v,size


def context(rate,room):
    p,n=others(rate,room)
    second,_=others(rate**2,room)
    dispersion=np.sqrt(np.maximum(second-p**2,0))
    p=np.clip(p,1e-10,1-1e-10)
    h=-(p*np.log2(p)+(1-p)*np.log2(1-p))
    strength=(h+2*dispersion).mean(1)*.5
    # No writer's data enter their own score. Sparse rooms are assigned the fixed midpoint.
    return np.where(n>=2,strength,.5)


def style_projection(clean,idx):
    rooms={}
    sums=defaultdict(lambda:np.zeros(12))
    csv.field_size_limit(max(csv.field_size_limit(),8*1024*1024))
    with (clean/'comments.csv').open('r',encoding='utf8',newline='') as handle:
        for row in csv.DictReader(handle):
            author=idx[row['author']]
            label=row['community'].strip().casefold()
            j=rooms.setdefault(label,len(rooms))
            value=row['text']
            length=sum(1 for _ in dp.dj.WORDS.finditer(value))
            require(length>0,'Tokenization')
            stats=sums[author,j]
            stats[0]+=1
            stats[1]+=np.log1p(length)
            for k,pat in enumerate(MARKERS):
                z=len(pat.findall(value))
                stats[2+k]+=int(z>0)
                stats[7+k]+=z/length**.5
    keys=np.array(list(sums))
    data=np.stack(list(sums.values()))
    who,room=keys.T
    require(np.array_equal(np.unique(who),np.arange(len(idx))),'Incomplete author exposure')
    return who,room,data


def z(x):
    return (x-x.mean(0))/np.maximum(x.std(0),1e-9)


def writer_views(who,room,data,n):
    require(np.array_equal(np.unique(who),np.arange(n)),'Every writer required')
    count=data[:,0]
    value=data[:,1:]/count[:,None]
    norm=context(value[:,1:6],room)
    raw=np.c_[value[:,0],value[:,6],value[:,9]-value[:,8],value[:,7]-value[:,10]]
    ref,num=others(raw,room)
    # The within-room offset comes only from other authors. Sparse rooms are neutral.
    residual=np.where((num>=2)[:,None],raw-ref,0.)
    y=residual[:,1:]
    # Fixed opportunity adjustment is per comment. No pooled outcome-trained nuisance model.
    def sum_by_author(x):
        out=np.zeros((n,x.shape[1]))
        np.add.at(out,who,x)
        return out
    weights=count/np.bincount(who,count)[who]
    centered=norm-np.bincount(who,norm*weights)[who]
    slopes=sum_by_author(y*(weights*centered)[:,None])
    denom=np.bincount(who,weights*centered**2)
    split=np.where(centered>1e-10,1.,np.where(centered< -1e-10,0.,.5))
    views=[]
    for mask in (1-split,split):
        mass=weights*mask
        totals=np.bincount(who,mass)
        require(np.all(totals>0),'Unpaired writer')
        views.append(sum_by_author(mass[:,None]*y)/totals[:,None])
    return views,slopes,denom


def reductions(views,slopes,denom,traits):
    n=len(traits)
    gains=[]
    for y in views:
        err=np.zeros(n)
        base=np.zeros(n)
        for k in range(5):
            test=np.arange(n)%5==k
            train=~test
            x=(traits-traits[train].mean(0))/np.maximum(traits[train].std(0),1e-9)
            obs=(y-y[train].mean(0))/np.maximum(y[train].std(0),1e-9)
            beta=np.linalg.solve(x[train].T@x[train]+10*np.eye(5),x[train].T@obs[train])
            err[test]=np.sum((obs[test]-x[test]@beta)**2,1)
            base[test]=np.sum(obs[test]**2,1)
        gains.append((base-err,base))
    t=z(traits)
    mod=z(np.c_[t[:,0],t[:,1]+t[:,2],t[:,3]-t[:,4]])
    def project(weight):
        result=[weight@a/(weight@b) for a,b in gains]
        # Frisch-Waugh projection of the ambiguity main effect in each draw.
        mass=weight@denom
        center=(weight@(mod*denom[:,None]))/mass[:,None]
        xy=weight@(slopes*mod)-center*(weight@slopes)
        xx=weight@(mod**2*denom[:,None])-mass[:,None]*center**2
        return np.c_[result[1]-result[0],xy/xx]
    point=project(np.ones((1,n)))[0]
    weights=np.random.default_rng(171603).multinomial(n,[1/n]*n,size=2000)
    sample=project(weights)
    require(np.isfinite(point).all() and np.isfinite(sample).all(),'Unidentified comparison')
    return point,sample


def publishable(point,samples,roster,universe,history):
    require(len(roster)==868 and samples.shape==(2000,4),'Exact roster')
    def record(v,draws):
        a,b=np.quantile(draws,[.025,.975])
        require(np.isfinite([v,a,b]).all() and a<b,'Undefined interval')
        return bind.Entry(dict(n=868,estimate=float(v),lower=float(a),upper=float(b)),roster)
    forms=dict(fine=[(1,'four',[record(v,samples[:,i]) for i,v in enumerate(point)])],
               coarse=[(2,'two',[record(point[0],samples[:,0]),record(point[1:].mean(),samples[:,1:].mean(1))])],
               summary=[(3,'pooled',[record(point[1:].mean(),samples[:,1:].mean(1))])])
    safe=bind.choose(forms,universe,history)
    require(len(safe)==1 and list(map(len,safe.values()))[0] in (1,2,4),'Form')
    return safe


def sealed(d):
    ready()
    root=bind.folder('private/pandora')/'raw'
    pins=read(bind.TMP)['archives']
    for r in pins.values():
        p=root/r['name']
        require(p.resolve().is_relative_to(root.resolve()) and p.stat().st_size==r['bytes']
                and filehash(p)==r['sha256'],'Archive changed')
    with tempfile.TemporaryDirectory(dir=d) as tmp:
        target=Path(tmp)/'work'
        universe,groups=dp.repair(root,pins,Path(tmp),target)
        roster=frozenset(groups['kept'])
        with bind.COUNT.open(encoding='utf-8-sig',newline='') as f:
            known=[{k:int(v) for k,v in row.items()} for row in csv.DictReader(f)]
        require(len(roster)==868 and census.forms(universe,groups).get('counts')==known,'Roster changed')
        history=[frozenset(groups['profiles']),roster]
        history.extend(frozenset(groups[dp.MEASURES[v['measure']-1]]) for v in known)
        idx={k:i for i,k in enumerate(sorted(roster))}
        with (target/'traits.csv').open(newline='',encoding='utf8') as f:
            info={v['author']:[float(v[t]) for t in dp.dj.TRAITS] for v in csv.DictReader(f)}
        require(set(info)==roster,'Roster')
        traits=np.array([info[k] for k in idx])
        atomic(d/'WORK.json',dict(at=now(),stage='protected projection'))
        view=writer_views(*style_projection(target,idx),len(idx))
        atomic(d/'WORK.json',dict(at=now(),stage='whole writer draws'))
        value,draws=reductions(*view,traits)
        return publishable(value,draws,roster,universe,history)


def fixture(u):
    require(u in UNITS,'Writer unit')
    room=np.repeat(np.arange(4),20)
    x=np.random.default_rng(17).random((80,5))
    before=context(x,room)
    x[0]=0
    require(abs(before[0]-context(x,room)[0])<1e-10,'Own comment contamination')
    return dict(arms=4,draws=2000,delete_writer=True)


def assemble(u,d,token,replay=False):
    path=d/'cell-private.json'
    if not replay:
        atomic(d/'WORK.json',dict(at=now(),stage='protected census'))
        try:
            record=sealed(d)
        except Exception as exc:
            if getattr(exc,'code',None)==12:
                record={'withheld':[]}
            else:
                raise ValueError('Private review required. No new release.') from None
        freeze(path,dict(unit=u,token=token,form=record,sha=digest(record)))
    record=read(path)
    require(record['unit']==u and record['token']==token and record['sha']==digest(record['form']),'Replay')
    name,=record['form']
    require(len(record['form'][name])==dict(four=4,two=2,pooled=1,withheld=0)[name],'Length')
    rows=[]
    for k in text.UNITS:
        f=read(auth.engineering(k)/'cell-language.json')
        require(f['sha']==digest(f['data']),'Open check')
        rows.append(dict(part=k,sha=f['sha']))
    return dict(unit=u,sample=5,rows=rows,form=name,
                limit='Open sites separate. No person-specific result or comparison outside the selected form.')
