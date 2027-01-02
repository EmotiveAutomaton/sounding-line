"""Independent QR and cluster reconstruction for the five closed W17 companions.
DESIGN CHECK (2026-12-28)
Lessons read: LESSONS sections 2 to 5 and CONTROLS sections 1 and 6.
Gates, null/alternative/direction: under the null a row bootstrap can spuriously reject.
Under the alternative omitting a cluster can erase a real slope. Reproduce all 200 calls per world and both limits before gate comparison.
The failure direction is false support through leakage or loss of real support
through omission. Preserve all holds, failures, costs and original assignments.
Verdict bands per arm, exhaustive: reject missing or altered support and hold
disagreement. A complete match qualifies for review only. No release here.
"""
from functools import lru_cache
from importlib import import_module
from pathlib import Path
import numpy as np
from scipy.linalg import qr
from scipy.optimize import minimize_scalar
from runners.stage14.common import read
from .week15 import require, digest
from . import week17_gate as gate, week17_bind as bind

WORLDS = {'PERSON-2': ('round-robin',), 'PERSON-5': ('habit','gaps'),
          'PERSON-6': ('random-priority',), 'NONFUNG-2': ('preceding',),
          'WASH-2': ('simon','pst','amphetamine','chakroun','face','disgust')}


def source(code):
    return import_module('runners.drive.cards.week17_cal_'+code.lower().replace('-','_'))


def inputs(code):
    original = source(code)
    root = gate.authenticated(code+'-cal')[0]
    require(not gate.audit(code)['passed'] and list(original.WORLDS)==[(n,0) for n in WORLDS[code]],
            'Unexpected control status or enumeration')
    return [Path(original.__file__), *original.inputs(None), root/'CHECKS.json',
            root/'COMPLETE.json', root/'RESULT.json', *sorted(root.glob('cell-*.json'))]


def slope(r,x,y,controls,cluster,effect=None):
    """Column-pivoted orthogonal projection and cluster frequency draws."""
    z=np.column_stack([x,y,*controls]).astype(float)
    if effect is None:
        z=np.column_stack([z,np.ones(len(z))])
    else:
        _,group,size=np.unique(effect,return_inverse=True,return_counts=True)
        means=np.array([np.bincount(group,c)/size for c in z.T]).T
        z-=means[group]
    q,t,_=qr(z[:,2:],mode='economic',pivoting=True)
    diag=np.abs(t.diagonal())
    q=q[:,diag>diag.max()*1e-10]
    a,b=(z[:,:2]-q@(q.T@z[:,:2])).T
    _,idx=np.unique(cluster,return_inverse=True)
    xy=np.bincount(idx,a*b)
    xx=np.bincount(idx,a*a)
    n=len(xx)
    require(n>=11 and xx.sum()>1.e-10,'No cluster support')
    point=xy.sum()/xx.sum()
    boot=[]
    for _ in range(20):
        ix=r.integers(n,size=(100,n))
        freq=np.bincount((ix+n*np.arange(100)[:,None]).ravel(),minlength=100*n).reshape(100,n)
        den=freq@xx
        require(den.min()>0,'Empty cluster sample')
        boot.extend((freq@xy)/den)
    require(len(boot)==2000 and np.isfinite(boot).all(),'Incomplete reconstruction')
    lo,hi=np.percentile(boot,[2.5,97.5])
    return dict(effect=float(point),lower=float(lo),upper=float(hi),
                call=bool((point>0 and lo>0) or (point<0 and hi<0)))


@lru_cache(None)
def intervals():
    import pandas as pd
    frame=pd.read_csv(bind.one('openesm-0057','*_ts.tsv'),sep='\t',
                      usecols=['id','day','created_esm','interaction'])
    frame=frame[frame.interaction.isin((1,2))].copy()
    frame['instant']=pd.to_datetime(frame.created_esm,format='mixed',utc=True,errors='coerce')
    gaps,who=[],[]
    for (author,_),rows in frame.groupby(['id','day'],sort=True):
        times=rows.instant.dropna().sort_values()
        same=times.duplicated(keep=False).to_numpy()
        delta=times.diff().dt.total_seconds().to_numpy()[1:]/3600
        good=delta[(delta>0)&~same[1:]&~same[:-1]]
        gaps.extend(good)
        who.extend([author]*len(good))
    require(len(gaps)>0,'No clock support')
    return np.array(gaps),np.asarray(who)


@lru_cache(None)
def visits(label):
    if label in ('face','disgust'):
        import pandas as pd
        file=bind.one(bind.F['WASH'].split()[-2 if label=='face' else -1],'*.csv')
        dates=pd.read_csv(file,usecols=['oc_id','date']).dropna()
        counts=dates.groupby('oc_id').date.nunique().to_numpy()
        require((len(counts),sum(counts))==((598,3842) if label=='face' else (375,2276)),
                'Visit inventory')
        return counts
    n={'simon':27,'pst':27,'amphetamine':23,'chakroun':31}[label]
    return np.full(n,2 if n==27 else 3)


def generate(label,r):
    if label=='round-robin':
        i,j=np.triu_indices(4,1)
        left,right=[(np.arange(160)[:,None]*4+a).ravel() for a in (i,j)]
        who,peer=np.r_[left,right],np.r_[right,left]
        trait,voice,offset,target=r.standard_normal((4,640))
        cue=voice[peer]
        def rate(v,n):
            return np.round(np.clip(.57+.14*v,0,1)*n)/n
        def diff(n):
            a=.5*offset[who]+.7*target[who]+.25*cue+r.standard_normal(len(who))
            b=.6*offset[peer]+target[who]+.2*cue+r.standard_normal(len(who))
            return rate(a,n)-rate(b,n)
        return trait[who]*cue,diff(9)-diff(6),[trait[who],cue,voice[who],trait[peer]],who//4
    if label=='random-priority':
        order=r.random((1030,2,3)).argsort(2)
        a,b=(2*order+1).transpose(1,0,2)
        div=np.abs(a-b).sum(1)
        p=r.integers(4,size=a.shape)
        y=(p*a+(3-p)*b).sum(1)/(3*np.maximum(a,b).sum(1))
        z=r.standard_normal((len(y),2)).mean(1)
        return z*div,y,[z,div,div**2],np.arange(len(y))
    if label=='habit':
        who=np.repeat(np.arange(189),21*10)
        lag=np.tile(np.arange(-5,16),189*10)
        post=np.exp(-lag/3)*(lag>=0)
        win=r.choice([-1.,1.],size=len(who))
        common=r.choice([-1.,1.],size=len(who),p=[.25,.75])
        pair=win*common
        eta=.4*win+.36*pair+.1*common+.3*r.standard_normal(189)[who]
        stay=r.random(len(who))<1/(1+np.exp(-eta))
        return pair*post,stay,[post,win,common,pair],who,who
    if label=='gaps':
        dt,who=intervals()
        switch=(r.random(len(dt))<1-np.exp(-.5*dt)).astype(float)
        a=r.standard_normal(len(dt))
        rho=np.exp(-.4*dt)
        b=rho*a+r.standard_normal(len(dt))*np.sqrt(1-rho**2)
        fit=minimize_scalar(lambda k:np.mean(np.square(b-a*np.exp(-k*dt))),
                            bounds=(.001,5),method='bounded')
        require(fit.success,'Decay')
        fitted=np.exp(-fit.x*dt)*a
        return switch*a,b,[fitted,fitted*dt,a,switch,dt],who,who
    if label=='preceding':
        g,t=np.indices((800,12)).reshape(2,-1)
        angle=r.uniform(-np.pi,np.pi,800)[g]+.15*t
        speed=r.integers(3,size=800)[g]
        skill=r.standard_normal(800)[g]
        tired=.4*np.cos(angle)+.11*t+.1*speed
        gap=r.standard_normal(len(g))
        loss=r.integers(2,8,len(g))
        upset=(r.standard_normal(len(g))+.35*gap+.15*loss+.2*skill+tired>1).astype(float)
        # Exact historical synthetic negative control only. Never use this mask on 2b.
        ok=(r.random(len(g))<1/(1+np.exp(.22*t+.4*upset-2.4)))&(t>0)
        y=skill+tired+.3*gap+.1*loss+r.standard_normal(len(g))
        return upset[ok],y[ok],[v[ok] for v in (np.sin(angle),np.cos(angle),gap,t)],g[ok],(10*g+loss)[ok]
    n=visits(label)
    g=np.repeat(np.arange(len(n)),n)
    t=np.concatenate([np.arange(k) for k in n])
    y=r.standard_normal(len(n))[g]+.55*np.log1p(t)+r.standard_normal(len(t))
    if label in ('face','disgust'):
        y+=r.standard_normal(len(t))/np.sqrt(3 if label=='disgust' else 120)
        level=.2*t+r.standard_normal(len(t))
        key=r.random(len(t))
        order=np.concatenate([part[np.argsort(key[part])] for part in
                              np.split(np.arange(len(g)),np.cumsum(n)[:-1])])
        return level[order],y,[np.log1p(t)],g,g
    dose=r.random((len(n),n[0])).argsort(1).ravel()
    return dose,y,[t,t*t],g,g


def reconstruct(code,label,tick):
    require(label in WORLDS[code] and not gate.audit(code)['passed'],'Refusal changed')
    d,term,_=gate.authenticated(code+'-cal')
    parent='W17-'+code+'-cal'
    expected=[]
    for f in sorted(d.glob('cell-'+label+'-*.json')):
        a=read(f)
        require(a['start']==len(expected) and a['unit']==parent and a['label']==label
                and a['dose']==0 and a['token']==term['review']
                and a['simulation_sha256']==digest(a['tests']),'Control checkpoint')
        expected.extend(a['tests'])
    require(len(expected)==200,'Control panel count')
    bits=[]
    for i,row in enumerate(expected):
        if i%10==0:
            tick('independent panels',i)
        r=np.random.default_rng(int(digest([20261223,parent,label,i])[:16],16))
        actual=slope(r,*generate(label,r))
        require(row['call'] is actual['call'] and all(np.isclose(row[k],actual[k],rtol=1.e-6,atol=1.e-8)
                for k in ('effect','lower','upper')),'Second-solver discrepancy')
        bits.append(actual['call'])
    return dict(code=code,world=label,panels=len(bits),refused=sum(bits)>10,
                decisions=digest(bits),human_outcomes=False,release=False)
