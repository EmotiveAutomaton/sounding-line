"""W20 CHECK20, conditional transfer checks.
DESIGN CHECK (2026-12-29)
Lessons read: LESSONS §§2–5, CONTROLS §6.
Gates, null/alternative/direction:
Under the null of equivalent implementations differences vanish. Under
the alternative a scale, lag, coding or identity error yields a mismatch,
in either direction. Reversing coding can create false support. A misplaced
trial or incomplete sample can erase support or leak an adjacent choice.
Verdict bands per arm, exhaustive:
Require source, prior membership, bootstrap count and score dimensions to
agree exactly, and absolute numeric discrepancies strictly below 1e-8.
Any disagreement holds the row. Non-finite or partial draws are invalid.
"""
import numpy as np
from . import week20_commonclip as bridge
from . import week20_geometry as g
from . import week20_acoustic as voice
from .week20_gate import LOCAL,need,completed,tick,read,sha,freeze,history
FILES=bridge.FILES+voice.FILES+['week20_commonclip.py','week20_acoustic.py']
HUMAN=True
PEAK=5
authorize=bridge.authorize


def review(args):
    k,t=args
    result={key:bridge.parent(key) for key in (k,t)}
    if 'a2' in args:
        for key in set(args)-{'a2'}:
            v=completed('utterance-'+key)
            need(v['eligible'] and v['source']==key and
                 sha(LOCAL/('utterance-'+key)/'work/utterance.npz')==v['frame'],'Clip support')
            result['common']=v['frame']
    return result


def data(k,clip):
    if k=='a2' or not clip:
        x,z,a,s,c,_=voice.frame(k)
        voice.crossed(k,x,z,a,s,c)
        if not clip:z=z[:,:4]
    else:
        with np.load(LOCAL/('utterance-'+k)/'work/utterance.npz',allow_pickle=False) as f:
            x,a,s=f['data'],f['actors'],f['scripts']
        c=np.arange(len(a));z=np.ones((len(a),1))
    need(len(set(a))==g.SIZES[k][0] and x.shape==(len(a),16) and np.isfinite(x).all(),'Coverage')
    return x,z,a,s,c


def plan(k,t,source,target):
    x,z,a,s,c=source
    y,q,b,u,m=target
    if k==t:
        for j,(tr,te) in enumerate(g.split(k,a,s)):
            need(not set(a[tr])&set(b[te]) and (len(set(s))==1 or not set(s[tr])&set(u[te])),'Diagonal leakage')
            yield j,tr,te
    else:
        yield 0,(a%2==0 if k=='a2' else np.ones(len(a),bool)),(b%2==1 if t=='a2' else np.ones(len(b),bool))


def one(src,dst,train,test,diagonal,method,rank,r,n=500):
    x,z,a,s,c=src
    y,h,b,u,m=dst
    # Train-only nuisance columns. No cross-corpus carrier equivalences.
    ids=np.unique(s[train])
    ztrain=np.c_[z[train],s[train,None]==ids]
    ztest=np.c_[h[test],u[test,None]==ids if diagonal else np.zeros((test.sum(),len(ids)))]
    f,v=g.erase(x[train],ztrain,y[test],ztest)
    mean,peak=g.features(f,c[train])
    view=mean if method=='vMF-clip' else peak if method=='vMF-peak' else (
        g.pieces(f,c[train]) if method=='PELT-simplex' else f)
    rays=g.directions(view,c[train],a[train],s[train],method,rank,r,starts=16,steps=150)
    i,mid=g.midpoints(rays)
    usable=np.flatnonzero((rays[i[:,0]]*rays[i[:,1]]).sum(1)>-.95)
    need(len(usable)>0,'Degenerate dictionary')
    edge=g.angular(f,mid)
    which=usable[np.argsort(edge[usable])[:6]]
    gap=mid[which]
    _,_,null=g.controls(f,v,gap,r,n=n)
    gain=g.score(g.choose_mix(f,rays),v)-g.density0(f,v,4)
    value=[np.mean(null-g.angular(v[b[test]==who],gap))/np.log(2.) for who in np.unique(b[test])]
    need(np.isfinite(value).all()and np.isfinite(gain).all(),'Nonfinite transfer')
    return gain,np.unique(b[test]),value


def fixture():
    r=g.stream('R2-known')
    x=r.normal(size=(270,16));a=np.arange(270)%15;c=np.arange(270)
    z=r.normal(size=(270,4));s=(c//15)%6
    src=(x,z,a,s,c)
    # Identical dimensions never license a common archive assignment.
    f=list(plan('crema','crema',src,src))
    need(len(f)==10 and np.all(np.sum([p[2]for p in f],0)==1),'Frame crossing')
    _,tr,te=f[0]
    fit,people,gaps=one(src,src,tr,te,True,'SPA',6,r,n=4)
    need(len(fit)==te.sum() and len(people)==len(gaps)==3,'Fit')
    return bridge.fixture()


def execute(d,rec):
    k,t=rec['args']
    clip='a2' in (k,t)
    source=data(k,clip)
    target=source if k==t else data(t,clip)
    crossing=list(plan(k,t,source,target))
    actors=target[2]
    aggregate=actors%2==1 if t=='a2' else np.ones(len(actors),bool)
    need(np.array_equal(np.sum([v[2]for v in crossing],0),aggregate),'Reused target')
    u=set(actors)
    prev=([u,set(actors[aggregate]),set(actors[~aggregate])] if t=='a2'
          else [u] if t in ('crema','ravdess')else [])
    need(history(u,prev,[set(actors[aggregate])]),'Target clearance')
    modes=[f['method']for f in read(LOCAL/('acoustic-'+k)/'CANDIDATE.json')['folds']]
    need(set(modes)<=set(g.METHODS) and (k!=t or len(modes)==len(crossing)),'Method nominations')
    principal=max(g.METHODS,key=modes.count)
    outputs={}
    for rank in range(6,21):
        gains=np.full(len(actors),np.nan)
        void={}
        for j,tr,te in crossing:
            method=modes[j] if k==t else principal
            gains[te],people,gaps=one(source,target,tr,te,k==t,method,rank,
                                     g.stream('R2',k,t,rank,j))
            for who,v in zip(people,gaps):
                void.setdefault(int(who),[]).append(float(v))
            tick(d,'transfer rank '+str(rank),j+1)
        need(set(void)==set(actors[aggregate])and np.isfinite(gains[aggregate]).all(),'Rank support')
        values=np.c_[g.burden(gains[aggregate],0.,actors[aggregate]),
                     [np.mean(void[x])for x in sorted(void)]]
        dest=d/'work'/('rank%02d.npy'%rank)
        np.save(dest,values)
        outputs[str(rank)]=sha(dest)
    freeze(d/'RANKS.json',outputs)
    return dict(source=k,target=t,utterance=clip,ranks=15,starts=16,references=500,
                hashes=sha(d/'RANKS.json'),human_fold=True,release=False,verified=False)
