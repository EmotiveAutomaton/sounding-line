"""W20 local speaker-held assessment
DESIGN CHECK (2026-12-29)
Lessons read: LESSONS §§2–5 and CONTROLS §6.
Gates, null/alternative/direction:
Under the null noise should not yield a reproducible gain. Leakage could
raise it. Under the alternative a resolvable corner gives positive gain
and excess depletion. Missing labels inflate depletion, increasing false
positives. Double-counted actors can give false support in either direction.
Verdict bands per arm, exhaustive:
A qualified source can generate a private candidate only. Without complete
controls, safe contributions, or independent verification no human figure
can be released. Ineligible semantic pairs are unavailable. Even positive
geometric evidence cannot substitute for a semantic comparison.
"""

import csv
import numpy as np
from scipy.stats import t as student
from .week20_gate import (DEF, LOCAL, STAGE, need, sha, read, history, admissible,
                          controls, tick, freeze, completed)
from .week20_source import entries, meta, pin, path
from . import week20_geometry as g
from . import week20_readback as proof

FILES = DEF + proof.FILES + ['week20_readback.py','week20_features.py','week20_bursts.py',
    '../../../docs/design/stage-15/week20/VOICE_READOUT.md',
    '../../../results/phase_2_4_stage_15/WEEK20/FRAME_CHECKS.json']
HUMAN = True
PEAK = 4
PARITY = '_handoffs/repo-requests/DC-20261226-R48/W18-CURATOR-CORRECTIONS/EMOGATOR_PARITY.bin'
SIDE_HASH = '1438c6e7a5d28e30293a913e8c8dfed28da4e857933707f87085f211b787a294'
NAMES = {'01':'Adoration','02':'Amusement','08':'Desire','10':'Disgust','15':'Fear',
         '20':'Pride','24':'Sadness','26':'Shame','30':'Triumph'}
PAIRS = (('02','15'),('02','26'),('01','10'),('08','10'),
         ('30','26'),('30','24'),('20','26'),('20','24'))


def authorize():
    return controls() and completed('readback-fixture')['scope']=='local fixtures only'


def review(args):
    k, = args
    need(k in g.SIZES,'Acoustic source only')
    tag = 'readback-'+k
    check = completed(tag)
    need(check['eligible'] and check['source']==k and
         check==proof.recount_source('geometry02',k),'Unqualified control')
    out = dict(bind=admissible(k), calibration=sha(LOCAL/tag/'BLOCK_DONE.json'),
               sources=[e['sha256'] for e in entries(k)])
    if k=='a2':
        need(sha(path(PARITY))==SIDE_HASH,'Projection ordering')
        out['assignment']=SIDE_HASH
    else:
        p = LOCAL/('frame-'+k)
        v = completed(p.name)
        need(sha(p/'BLOCK_DONE.json')==read(STAGE/'FRAME_CHECKS.json')[k]['terminal']
             and v['frame']==sha(p/'work/frame.npz') and v['source']==k
             and not v['labels'] and not v['human_fold'],'Unverified acoustic input')
        out['frame']=v['frame']
    return out


def projection():
    # The code list is frozen before scoring. Parity is assigned before exclusions.
    t = meta('a2','SCHEMA.json')['schema']
    key = next(e for e in meta('a2')['local_files'] if e['path'].endswith('/raw/CATEGORIES.json'))
    labels = read(pin(key))['map']
    need(len(labels)==30 and all(labels.get(k)==v for k,v in NAMES.items()),'Unbound labels')
    item, = entries('a2')
    side = np.fromfile(path(PARITY),dtype=np.uint8)
    need(len(side)==32090 and set(side)=={0,1},'Parity size')
    data=[];a=[];codes=[];seen={};count=[0,0]
    with pin(item).open(encoding='utf-8-sig',newline='') as f:
        rows=csv.reader(f)
        need(next(rows)==t['fields'],'Fields')
        for i,row in enumerate(rows):
            who,cat=row[:2]
            cat=cat.zfill(2)
            need(who and cat in labels and len(row)==19,'Projection identity')
            parity=int(side[i])
            if who not in seen:
                seen[who]=2*count[parity]+parity
                count[parity]+=1
            need(seen[who]%2==parity,'Speaker collision')
            if any(v.strip().lower() in ('','nan','na') for v in row[3:]):continue
            data.append([float(v) for v in row[3:]])
            a.append(seen[who]); codes.append(cat)
    need(i+1==len(side) and count==[178,179] and len(data)==31832 and
         set(a)==set(seen.values()),'Projection support')
    # No invented formants or burst timestamps on this route.
    return (np.asarray(data),np.ones((len(a),1)),np.asarray(a),
            np.zeros(len(a),int),np.arange(len(a)),np.asarray(codes))


def frame(k):
    if k=='a2':return projection()
    with np.load(LOCAL/('frame-'+k)/'work/frame.npz',allow_pickle=False) as f:
        x,z,a,s,c=[f[name] for name in ('features','formants','actor','script','clip')]
    need(z.shape==(len(a),4),'Missing formants')
    return x,np.c_[z,np.eye(g.SIZES[k][1])[s]],a,s,c,None


def crossed(k,x,z,a,s,c):
    n,ns,m,total=g.SIZES[k]
    need(x.shape==(total,16) and len(a)==len(s)==len(c)==len(z)==total and
         np.isfinite(x).all() and np.isfinite(z).all() and len(set(a))==n and
         len(set(s))==ns and len(set(c))==m and (np.diff(c)>=0).all(),'Frame')
    people=set(a);mask=a%2==1 if k=='a2' else np.ones(len(a),bool)
    prior=([people,set(a[mask]),set(a[~mask])] if k=='a2' else
           [people] if k in ('crema','ravdess') else [])
    need(history(people,prior,[set(a[mask])]),'Whole-source history')
    parts=list(g.split(k,a,s))
    coverage=np.zeros(len(a),int)
    for tr,te in parts:
        need(not set(a[tr])&set(a[te]) and not set(c[tr])&set(c[te]) and
             (ns==1 or not set(s[tr])&set(s[te])),'Leakage')
        left,right=g.internal(a[tr],s[tr])
        need(min(len(set(c[tr][t])) for t in (left,right))>=max(g.RANKS)
             and min(len(set(a[tr][t])) for t in (left,right))>=2,'Stability support')
        coverage+=te
    need(np.array_equal(coverage,mask.astype(int)),'External coverage')
    return parts,mask


def semantic(x,y,a,codes,r):
    # Fit prototypes only on the even side. No held labels are consulted.
    centers={}
    for key in NAMES:
        sel=codes==key
        actors=np.unique(a[sel])
        if len(actors)<11:return None
        centers[key]=g.unit(np.atleast_2d(np.mean([
            g.unit(x[sel & (a==i)]).mean(0) for i in actors],axis=0)))[0]
    co=np.array([centers[i]@centers[j] for i,j in PAIRS])
    if np.any(abs(co)>=1-1e-7):return None
    mids=g.unit(np.array([centers[i]+centers[j]for i,j in PAIRS]))
    _,_,null=g.controls(x,y,mids,r)
    return float(np.mean(null-g.angular(y,mids))/np.log(2.))


def interval(x,r):
    a=np.asarray(x,dtype=float)
    need(a.ndim==1 and len(a)>=11 and np.isfinite(a).all() and a.std(ddof=1)>0,'Dispersion')
    means=a[r.integers(len(a),size=(2000,len(a)))].mean(1)
    lo,hi=np.quantile(means,[.025,.975])
    stat=a.mean()*np.sqrt(len(a))/a.std(ddof=1)
    return dict(n=len(a),estimate=float(a.mean()),lower=float(lo),upper=float(hi),
                directional=float(student.sf(stat,len(a)-1)))


def fixture():
    p=np.arange(12)-5.5
    a=interval(p,g.stream('symmetry'))
    need(a['lower']<0<a['upper'] and a['directional']==.5,'Two-sided symmetry')
    need(interval(10.+p,g.stream('direction'))['lower']>0,'Signed increase')
    x=np.eye(16)
    need(semantic(x,x,np.arange(16),np.array(['01']*16),g.stream('no')) is None,'Missing class')
    return controls() and proof.fixture()


def execute(d,rec):
    k,=rec['args']
    x,z,a,s,c,labels=frame(k)
    parts,mask=crossed(k,x,z,a,s,c)
    scores=np.full(len(a),np.nan); void={}; diagnostics=[]; named=None
    for i,(tr,te) in enumerate(parts):
        def step(method):
            tick(d,'held actor and script %d/%d'%(i+1,len(parts)),method)
        fold=g.runfold(k,x,z,a,s,c,tr,te,g.stream('W20-human',k,i),step)
        scores[te]=fold.pop('loggain')
        for j,v in zip(fold.pop('actors'),fold.pop('actor_void')):
            void.setdefault(int(j),[]).append(float(v))
        if k=='a2':
            xx,yy=g.erase(x[tr],z[tr],x[te],z[te])
            named=semantic(xx,yy,a[tr],labels[tr],g.stream('named',k))
            fold['change']=None
        diagnostics.append(fold)
        np.save(d/'work'/('held-%03d.npy'%i),scores[te])
        freeze(d/'work'/('details-%03d.json'%i),fold)
    need(np.isfinite(scores[mask]).all() and set(void)==set(a[mask]),'Contributor frame')
    paired=g.burden(scores[mask],0.,a[mask])
    gaps=[np.mean(void[who])for who in sorted(void)]
    release_group=set(a[mask])
    prior=([set(a),release_group,set(a[~mask])] if k=='a2' else
           [set(a)] if k in ('crema','ravdess') else [])
    need(history(set(a),prior,[release_group]),'Final contributors')
    g0=interval(paired,g.stream('cluster',k));v0=interval(gaps,g.stream('cluster',k))
    np.save(d/'work/paired.npy',np.column_stack([paired,gaps]))
    candidate=dict(gain=g0,geometric_void=v0,structural_p=max(g0['directional'],v0['directional']),
                   named_clip_only=named,full_semantic_comparison=False,
                   burst_minus_clip=None if k=='a2' else float(np.mean([j['change'] for j in diagnostics])),
                   stable=float(np.mean([j['stable'] for j in diagnostics])),folds=diagnostics)
    freeze(d/'CANDIDATE.json',candidate)
    return dict(source=k,release=False,human_fold=True,draws=2000,checked_folds=len(parts),
                candidate=sha(d/'CANDIDATE.json'),verified=False)
