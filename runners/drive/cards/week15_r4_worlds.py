"""R4 independent reconstruction from a pinned source.
DESIGN CHECK (2026-12-21)
Lessons read: LESSONS sections 2, 3, 5 and CONTROLS section 1.
Gates, null/alternative/direction: under the null, misordered records
can mimic a difference. Under the alternative, fixed masks, support,
sign and three decimals survive an independent implementation.
The failure direction of reusing predictions is false agreement.
Verdict bands per arm, exhaustive: quarantine a discrepancy, stop on
missing inputs, otherwise verify the technical comparison only.
"""

from . import week15_r4_paragon as g
from .week15_r4_common import check,gen,read,interval,compare,sources
import hashlib, json, time
from pathlib import Path
from datetime import datetime,timezone
import numpy as np
from scipy.special import ndtri

def inputs(u):
    return {**g.inputs(u),Path(__file__):None}

def latent(mode):
    directions=np.array([[1.,-.9,-.6,-.4,.7],[.3,.9,-.7,-.8,-.2]])
    # Use the declared vector products to preserve ties in region membership.
    x=g.B@directions[0]
    y=g.B@directions[1]
    angles=np.linspace(0,2*np.pi,12,endpoint=False)
    if mode=='curved':return np.sin(np.add.outer(x*2.3,angles))
    if mode in ('separated','overlap'):
        winner=np.argmax(np.stack([x,y,np.zeros_like(x)]),axis=0)
        return np.cos(np.add.outer(winner*2*np.pi/3,angles))*(.55 if mode=='overlap' else 1.8)
    check(mode in ['rank1','rank2'],'Plant')
    second=.3*x*x if mode=='rank1' else y
    return np.tanh(np.outer(x,np.cos(angles))+np.outer(second,np.sin(angles)))

def schedule(c,y,p,key,stress):
    threshold=((y[:,:,None]<np.arange(1,6)).sum(axis=0)+.5)/(len(y)+1)
    if stress:
        threshold=.35+.65*threshold
        high=(c&10)>0
        use=gen('thin',key).uniform(size=len(p))>np.where(high,.35,.05)
        use&=np.bincount(p[use],minlength=int(p.max())+1)[p]>=6
        c=c[use]
        p=np.unique(p[use],return_inverse=True)[1]
    check(len(np.unique(p))>=20,'Support')
    return c,p,ndtri(threshold)

def fixture(u):
    g.fixture(u)
    check(len(np.unique(latent('separated'),axis=0))==3 and np.allclose(latent('overlap')*1.8,latent('separated')*.55),'Geometry')
    check(not np.allclose(latent('rank1'),latent('rank2')),'Direction')
    check(set(np.unique(g.B[:,[1,3]].max(1)==((np.arange(32)&10)>0)))=={True},'Adverse cases')
    return dict(plant=True,thin=True,projection=True)

def replay(c,p,edges,key,mode,model,index):
    r=gen('world',key,mode,index)
    v=latent(mode)[c]
    v+=.42*r.normal(size=(p.max()+1,1))[p]
    v+=.32*r.normal(size=(len(c),1))
    v+=r.normal(size=v.shape)*np.linspace(.6,1.1,v.shape[1])
    simulated=(v[:,:,None]>edges).sum(axis=2)
    full,pairs,empty=g.calculate(c,simulated,p,key,model)
    delta=int(model in ('centers','mixture','simplex'))
    cutoff=1+int(mode=='rank2')+delta
    values={k:g.average(a,p) for k,a in full.items() if np.isfinite(a).all()}
    baseline=max((k for k in values if k<=cutoff),key=lambda k:values[k].mean())
    output={}
    for k,a in values.items():
        dif=a-values[baseline]
        mean=float(dif.mean())
        reliable=len(pairs[k])>=90 and np.median(pairs[k])>=.85
        flagged=k>cutoff and reliable and mean>.005 and interval(dif,('world',key,mode,index,k))[0]>0.
        output[str(k)]=[mean,bool(flagged),len(pairs[k])]
    return dict(index=index,baseline=baseline,sizes=output,empty=empty,flagged=any(q[1] for q in output.values()))

def record(destination,x,replace=False):
    tmp=destination.with_suffix('.part')
    tmp.write_text(json.dumps(x,sort_keys=True,allow_nan=False),encoding='utf8')
    if replace:tmp.replace(destination)
    else:tmp.rename(destination)

def run(u,d):
    _,family,name,model,key=u.split('-')
    c,y,p,_=g.sample(key)
    stress=name in ['stress1','stress2']
    c,p,cut=schedule(c,y,p,key,stress)
    mode={'stress1':'rank1','stress2':'rank2'}.get(name,name)
    rev=read(d/'RESERVATION.json')['review']
    pin=hashlib.sha256(json.dumps({str(k):hashlib.sha256(k.read_bytes()).hexdigest() for k in inputs(u)},sort_keys=True).encode()).hexdigest()
    worlds=[]
    start=time.process_time()
    for i in range(200):
        dest=d/f'world-{i:03}.json'
        old=d.with_name(u)/dest.name
        if d.name!=u and old.is_file():
            info=read(old)
            check(info['pin']==pin and info['unit']==u and info['world']['index']==i,'Resume pin')
            check(info['digest']==hashlib.sha256(json.dumps(info['world'],sort_keys=True).encode()).hexdigest(),'Resume checksum')
            result=info['world']
        else:
            result=replay(c,p,cut,key,mode,model,i)
        checksum=hashlib.sha256(json.dumps(result,sort_keys=True).encode()).hexdigest()
        record(dest,dict(world=result,pin=pin,unit=u,review=rev['hash'],digest=checksum))
        check(read(dest)['world']==result,'Readback')
        worlds.append(result)
        record(d/'PANELS.json',dict(at=datetime.now(timezone.utc).isoformat(),done=i+1,total=200,cpu=time.process_time()-start),True)
    counts={'Flagged searches':sum(v['flagged'] for v in worlds),'Complete searches':len(worlds)}
    estimates={}
    for k in g.SIZES:
        a=[v['sizes'][str(k)] for v in worlds if str(k) in v['sizes']]
        tag=f'Size {k} '
        counts[tag+'supported']=len(a)
        if a:
            counts[tag+'flagged']=sum(v[1] for v in a)
            values=[v[0] for v in a]
            if len(a)>=11:estimates[tag+'increment']=(np.mean(values),interval(values,('world-sample',k)),len(a))
    return compare(u,'Generated '+name+' worlds on the '+key+' schedule. '+str(len(c))+' forms, '+str(p.max()+1)+' contributors.',
        'Regenerate all 200 panels, including any registered thinning. Refit the crossed size grid and 100 participant splits per panel. Test stability and the paired lower bound where the observed increment exceeds the screen. Resample world increments 2,000 times.',
        estimates,counts,'A simulated control cannot identify the number of dimensions in a real population.')
