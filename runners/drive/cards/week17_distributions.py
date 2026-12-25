"""DERIVE-2 M11 static rater check on the registered GoEmotions layout.
DESIGN CHECK (2026-12-24)
Lessons read: LESSONS sections 2 to 5 and CONTROLS sections 1 and 6.
Gates, null/alternative/direction: noisy judges of the same single concept
can mimic blends. Compare one-category and mixture predictions on new
judges, controlling the class prior and estimating agreement off-fold.
Verdict bands per arm, exhaustive: stop on clock, hash or layout changes,
withhold any gain failing its nulls, and report only aggregate descriptions
otherwise. A label distribution is not a temporal or subjective state.
"""
from pathlib import Path
import numpy as np
import pyarrow.parquet as pq
from runners.stage14.common import REPO,read,filehash,now,atomic,freeze
from .week15 import digest,require
from . import week17 as w,week17_bind as bind,week17_gate as gate

PARENTS=[w.HOLM,'DERIVE-bind','DERIVE-2-cal']
MEMORY,FORECAST=3,1200
DATA=w.RAW.parent/'theory-days-20261106/intake/output/go_emotions.parquet'
SHA='5de61486d0b557920f960cbe8b7579f51cdea2d80e74cf647b583967a3642a68'
FIELDS='admiration amusement anger annoyance approval caring confusion curiosity desire disappointment disapproval disgust embarrassment excitement fear gratitude grief joy love nervousness optimism pride realization relief remorse sadness surprise neutral'.split()
D=len(FIELDS)
SHAPE={1:70,2:592,3:37335,4:2104,5:17910}
WORLDS={'independent':(1.,0.),'noisy':(.7,0.),'single':(.4,0.),'clear':(.1,0.),
        **{f'blend-{a}-{b}':(a/10,b/10) for a in (1,4,7) for b in (2,5)}}
GRID={'W17-DERIVE-2-raters-'+label:label for label in WORLDS}
UNITS=list(GRID)


def ready():
    gate.authenticated(w.HOLM)
    m=read(gate.authenticated('DERIVE-2-cal')[0]/'RESULT.json')['decision']['methods']
    rows=[v for k,v in m.items() if k.endswith('-M11')]
    require(len(rows)==6 and all(x['status']=='CALIBRATED_NULL' for x in rows),'Original M11')
    require(filehash(DATA)==SHA,'Intake changed')
    d=gate.authenticated('DERIVE-bind')[0]
    r,=[v for v in read(d/'RESULT.json')['rows'] if v['source']=='GoEmotions']
    require(r['clusters']==82 and r['records']==211225 and r['occupied']==5,'Raters')


def inputs(u):
    require(u in GRID,'Assignment')
    root=bind.folder('repository-goemotions')
    d=gate.authenticated('DERIVE-bind')[0]
    review=read(w.STATE/'reviews'/read(d/'RESERVATION.json')['review']['review'])
    meta=[root/f for f in ('CARD.md','SOURCE.json','SCHEMA.json','REPORTING_R48.md')]
    require(all(review['pins'].get(str(x.resolve()))==filehash(x) for x in meta),'Source')
    report=w.PUB.parent/'THEORY_DAYS/SETUP_AND_SOURCE_INTAKE_20261106.md'
    prior=DATA.parents[1]/'RESULT.json'
    require(filehash(report)=='c91217e6d4b3a7a136d0f855eb4557e943391b069b8358b13551bea261cc637f'
            and SHA in prior.read_text('utf8') and '211225 / 58011 / 82' in report.read_text('utf8'),'Intake report')
    return meta+[report,prior,DATA,Path(bind.__file__),Path(gate.__file__),REPO/'tools/week17_sequence_slots.py',
                 REPO/'tests/test_week17_distributions.py',w.DESIGN/'RATER_DISTRIBUTIONS.md']


def layout():
    # No label, author or comment content enters design or synthetic panels.
    a=pq.read_table(DATA,columns=['id','rater_id','example_very_unclear'],use_threads=False).to_pandas(use_threads=False)
    require(len(a)==211225 and not a.isna().any().any() and not a.example_very_unclear.any()
            and not a.duplicated(['id','rater_id']).any(),'Invalid rater assignment')
    c=np.unique(a.id,return_inverse=True)[1]
    r=np.unique(a.rater_id,return_inverse=True)[1]
    require(np.bincount(np.bincount(c)).tolist()==[0]+list(SHAPE.values())
            and r.max()==81 and c.max()==58010,'Bound multiplicities')
    rng=np.random.default_rng(170011)
    return c,r,rng.permutation(c.max()+1)%5,rng.permutation(r.max()+1)%5


def prior(v,comments,idx):
    # Match the exact first two factorial moments of a one-topic plus
    # independent response-error model using only the training partition.
    y=v[idx]
    ref=np.bincount(y,minlength=D)+1.
    ref/=ref.sum()
    n=np.bincount(comments[idx])
    denom=n@(n-1)
    require(denom>0,'No pairs')
    key=comments[idx]*D+y
    # Sort the observed keys only. Empty pairs need no representation.
    k=np.unique(key,return_counts=True)[1]
    same=k@(k-1)/denom
    random=ref@ref
    e=1.-np.sqrt(np.clip((same-random)/(1.-random),0.,1.))
    return ref,float(np.clip(e,.005,1.))


def predictions(p,error,counts):
    # Posterior for a single latent topic corrupted by background noise.
    odds=np.log(p)+counts*np.log1p((1.-error)/(error*p))
    post=np.exp(odds-odds.max(1,keepdims=True))
    post/=post.sum(1,keepdims=True)
    one=(1-error)*post+error*p
    # Unit Dirichlet prior, one vote per contributing rater.
    dm=(counts+p)/(counts.sum(1,keepdims=True)+1.)
    return one,dm


def prepared(shape):
    c,r,cf,rf=shape
    folds=[]
    active=(np.bincount(c)[c]>=2)
    for i in range(5):
        for j in range(5):
            tr=np.flatnonzero((cf[c]!=i)&(rf[r]!=j))
            te=np.flatnonzero(active&(cf[c]==i)&(rf[r]==j))
            require(len(te)>0 and len(tr)>0,'Empty block')
            folds.append((tr,te))
    require(np.array_equal(np.sort(np.concatenate([x[1] for x in folds])),np.flatnonzero(active)),'Coverage')
    return folds


def score(v,shape,folds):
    c=shape[0]
    n=np.bincount(c)
    require(v.shape==c.shape and v.min()>=0 and v.max()<D,'Label')
    allcounts=np.bincount(c*D+v,minlength=D*len(n)).reshape(-1,D)
    out=np.zeros((len(c),3))
    for tr,te in folds:
        p,e=prior(v,c,tr)
        target=v[te]
        ix=np.arange(len(te)),target
        counts=allcounts[c[te]]
        counts[ix]-=1
        one,dm=predictions(p,e,counts)
        out[te]=np.log(np.column_stack([p[target],one[ix],dm[ix]]))
    eligible=n[c]>=2
    require(np.isfinite(out).all() and (out[eligible]<0).all(),'Prediction')
    return out,eligible


def panel(label,i,shape,folds):
    c,r,cf,rf=shape
    # Common draws across injection levels. All outcomes are invented.
    rng=np.random.default_rng(17930100+i)
    err,blend=WORLDS[label]
    p=np.arange(2,D+2,dtype=float)**(-.85)
    p/=p.sum()
    a=rng.choice(D,len(cf),p=p)
    b=(a+rng.integers(1,D,len(cf)))%D
    y=np.where(rng.random(len(c))<blend,b[c],a[c])
    v=np.where(rng.random(len(c))<err,rng.choice(D,len(c),p=p),y)
    z,t=score(v,shape,folds)
    # Equal weight per comment, not per annotation.
    weights=1./np.bincount(c)[c[t]]
    avg=weights@z[t]/weights.sum()
    return dict(panel=i,dm_single=float(avg[2]-avg[1]),dm_prior=float(avg[2]-avg[0]))


def fixture(u):
    require(u in GRID and len(UNITS)==10 and D==28,'Grid')
    p=np.full(D,1./D)
    z=np.zeros((2,D))
    z[0,1:3]=1
    a,b=predictions(p,.5,z)
    require(np.allclose(b[1],p) and np.allclose(a[1],p) and
            np.isclose(b[0,1],(1+p[1])/3) and np.isclose(a[0,1],a[0,2])
            and np.allclose(b.sum(1),1) and np.allclose(a.sum(1),1),'Posterior')
    return dict(votes=D,world=GRID[u],folds=25,panels=200)


def assemble(u,d,token,replay=False):
    label=GRID[u]
    allrows=[]
    if not replay:
        ready()
        shape=layout()
        folds=prepared(shape)
    for start in range(0,200,5):
        path=d/('cell-panel-%03d.json'%start)
        if not replay:
            atomic(d/'WORK.json',dict(at=now(),panels=start,total=200))
            vals=[panel(label,i,shape,folds) for i in range(start,start+5)]
            freeze(path,dict(unit=u,review=token,rows=vals,sha=digest(vals)))
        a=read(path)
        require(a['unit']==u and a['review']==token and digest(a['rows'])==a['sha']
                and [p['panel'] for p in a['rows']]==list(range(start,start+5)),'Panel record')
        allrows.extend(a['rows'])
    v=np.array([[x['dm_single'],x['dm_prior']] for x in allrows])
    require(v.shape==(200,2) and np.isfinite(v).all(),'Incomplete')
    return dict(unit=u,sample=200,rows=[dict(world=label,panels=200,
                calls=int((v[:,0]>=.005).sum()),mean=v.mean(0).tolist())],
                limit='Invented static annotation controls only. No temporal inference or human score.')
