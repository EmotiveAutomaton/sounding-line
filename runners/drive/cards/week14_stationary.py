"""Separate fitted-policy, matched-history and shared-risk rivals for the player screen."""
from pathlib import Path
import numpy as np
from scipy.special import expit
from sklearn.linear_model import LogisticRegression
from runners.stage14.common import freeze,atomic,read,filehash,now
from . import week14_game as g
from .week14 import rng,require,report,DESIGN,RAW,digest,result
from .week14_common import interval

def inputs(u):
    return {**g.inputs(u),Path(g.__file__):None,DESIGN/'RIVALS.md':None}

def draw(z,policy,gen,shift):
    adverse=np.zeros(len(z),bool)
    for j in range(z.shape[1]):
        a=z[:,j]
        gambled=gen.random(len(a))<expit(policy[:,j]-shift*adverse)
        high=gen.random(len(a))<.5
        a[:,6]=gambled
        a[:,7]=np.where(gambled,np.where(high,a[:,3],a[:,4]),a[:,2])
        adverse=gambled&~high&(a[:,3]>a[:,4])

def fixture(u):
    a=np.zeros((1000,3,10))
    a[:,:,3]=2
    b=a.copy()
    draw(a,np.zeros(a.shape[:2]),rng(1),0)
    draw(b,np.zeros(a.shape[:2]),rng(1),.6)
    require(np.array_equal(a[:,0],b[:,0]) and b[:,1,6].sum()<a[:,1,6].sum(),'Direction of shared shock')
    require(np.all(a[:,:,7][a[:,:,6]==0]==0),'Counterfactual leaked')
    return dict(**g.fixture(u),paired=True)

def policy(x,start,count):
    hist=x[start[:,None]+np.arange(3)]
    y=hist[:,:,:,6].reshape(len(start),90)
    v=g.offers(hist.reshape(len(start),90,-1))
    arr=v.reshape(-1,v.shape[-1])
    sd=np.maximum(arr.std(0),1e-5)
    f=LogisticRegression(max_iter=500).fit(arr/sd,y.ravel())
    require(f.n_iter_[0]<500,'Generator convergence')
    b=f.coef_[0]/sd
    pr=expit(v@b+f.intercept_[0])
    dev=(y-pr).sum(1)/((pr*(1-pr)).sum(1)+5)
    return g.offers(x)@b+f.intercept_[0]+np.repeat(dev,count)[:,None]

def exchange(z,x,s,bins,gen):
    moved=0
    for ids in bins:
        if len(ids)<2:continue
        q=gen.permutation(ids)
        z[s[q]]=x[s[np.roll(q,1)]]
        moved+=len(ids)
    return moved

def run(u,d):
    x,start,count,_=g.data()
    # Compact only after reconstructing the full returning census.
    ix=np.concatenate([np.arange(i,i+n) for i,n in zip(start,count)])
    x=x[ix]
    s=np.cumsum(count)-count
    kind=u.split('-')[1]
    if kind=='exchange':
        recent=(x[s+1,:,6]+x[s+2,:,6]).mean(1)/2
        risk=np.minimum(4,(recent*5).astype(int))
        exposure=(x[s,:,4]>=0).sum(1)//4
        keys=100*risk+exposure
        bins=[np.flatnonzero(keys==k) for k in np.unique(keys)]
    else:logits=policy(x,s,count)
    parent=result('OVERLAY-game')
    original={k:v for k,v,_ in parent['rows']}['Own gain']
    review=read(d/'RESERVATION.json')['review']
    from .week14 import STATE
    pin=digest(read(STATE/'reviews'/review['review'])['pins'])
    stats=[]
    for j in range(200):
        path=d/f'panel-{j:03}.json'
        old=RAW/u/path.name
        if old.is_file():
            rec=read(old)
            require(rec['id']==j and rec['pin']==pin and rec['digest']==digest(rec['values']),'Changed saved shard')
        else:
            z=x.copy()
            gen=rng(u,j)
            moved=0
            if kind=='exchange':moved=exchange(z,x,s,bins,gen)
            else:draw(z,logits,gen,.6 if kind=='common' else 0.)
            rows,e=g.analysis(z,s,count)
            v=e['Own gain']
            lo,hi=interval(v,(u,j))
            vals=[float(v.mean()),lo,hi,float(e['Own advantage over donor'].mean()),moved]
            rec=dict(id=j,pin=pin,values=vals,digest=digest(vals))
        freeze(path,rec)
        stats.append(rec['values'])
        atomic(d/'progress-panels.json',dict(at=now(),finished=j+1,total=200))
    values=np.asarray(stats)
    passes=int(((values[:,0]>.005)&(values[:,1]>0)).sum())
    rows=[['Positive screens',passes,'panels'],['At least observed gain',int(sum(values[:,0]>=original)),'panels'],
          ['Mean gain',float(values[:,0].mean()),'nats per choice'],['Mean donor advantage of own term',float(values[:,3].mean()),'nats per choice'],
          ['Players',len(s),'players'],['Complete refits',len(values),'panels']]
    if kind=='exchange':rows.append(['Exchanged players',int(values[0,4]),'players'])
    return report('Can the '+kind+' rival mimic a lag-one gain?', 'Rutledge returners with four or more plays. Refit 200 full panels on the original offer schedules.',
        'Preserve the offer schedule and fit both logistic history models and the donor comparator anew. A screen needs more than .005 nats and a positive lower fitted-person bound. See the registered rival design.',
        rows,'A constructed rival is a calibration test. Matched histories are not randomized. Hold interpretation at 21 positive screens or more.',sizes={'Positive screens':200})
