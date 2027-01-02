"""Stage 15 Week 22, OS–OX. Stage 1. Local candidates only.
DESIGN CHECK (2027-01-01)
Lessons read: LESSONS §§2–5, CONTROLS §6.
Gates, null/alternative/direction:
Under the null leakage inflates apparent detection in either direction.
Under the alternative missing support attenuates true effects towards zero.
Demand low false calls and high recovery separately before using a test.
Verdict bands per arm, exhaustive:
Withhold incomplete coverage, more than 10 calls per null or 18 combined,
or fewer than 185 mid-dose detections. Controls never grant release.
"""
import csv,gzip,hashlib
from pathlib import Path
import numpy as np
from . import week20_source as src, week22_score as q, week22_companion as cp, week22_tier as tier
from .week22_bank import need,read,sha,DESIGN,atomic,now
HUMAN=True
PEAK=2
FILES=tier.FILES+['week22_tier.py']
ROOT=q.LOCAL
ASPECTS='compassion politeness industriousness orderliness assertiveness enthusiasm intellect openness volatility withdrawal'.split()

def stream(*keys):
    raw=('W22:OS-OX:v1|'+'|'.join(str(k)for k in keys)).encode()
    return np.random.default_rng(int(hashlib.sha256(raw).hexdigest()[:32],16))

def compare(a,b):
    x,y=np.asarray(a),np.asarray(b)
    need(x.shape==y.shape and np.all(np.isfinite(x)) and np.all(np.isfinite(y)),'Shape or validity')
    err=float(np.max(np.abs(x-y)))
    need(err<1.e-12,'Numerical replay disagreement')
    return err

def review(args):
    k,=args
    need(k in ('sun','bri'),'Source')
    return dict(registry=sha(q.REG),source=k,frame=q.authorize(k),model=cp.dependency('model-'+k),
                extras=cp.dependency('companion-'+k),sensitivity=cp.dependency('r3-grid'),atlas=cp.dependency('r2-atlas'))

def records(k):
    q.authorize(k)
    index={Path(e['path']).name:src.pin(e)for e in q.proof.paths(k)}
    def numeric(parts):
        return np.array([float(v) if v.strip().lower() not in ('','nan','null','.','na','n/a','-999','-9999')
                         else np.nan for v in parts])
    if k=='sun':
        mapping=src.completed('items-sun')['checks']
        sign=np.array(mapping['sign'])
        ix=np.arange(100)//10
        def take(name,columns):
            with index[name].open(encoding='utf-8-sig',errors='replace',newline='')as f:
                rows=csv.DictReader(f)
                return np.array([numeric([line[t]for t in columns])for line in rows])
        s1=take('AspectsWB_1_Sample1.csv',mapping['names'][0])
        s2=take('AspectsWB_2_Sample2.csv',mapping['names'][1])
        x=np.concatenate([(s1-3)*sign,s2-3])
        y=take('AspectsWB_5_CombinedPOMP.csv','MAS_POMP AUT_POMP REL_POMP R_POMP PUR_POMP M_POMP SWL_POMP'.split())
    else:
        key=read(DESIGN/'BRI_400_BLIND_KEY.json')
        metadata=read(index['BFAS_94_KEY.json'])
        items={t['item']:t for t in metadata['items']}
        with gzip.open(index['bfas_bri.csv.gz'],'rt',encoding='utf-8-sig')as f:
            it=csv.reader(f)
            fields=next(it)[1:]
            a=np.array([numeric(row[1:])for row in it])
        sign=np.array([items[t]['sign']for t in fields[:94]])
        ix=np.array([ASPECTS.index(items[t]['aspect'].lower()) for t in fields[:94]])
        x=(a[:,:94]-3)*sign
        outcome=[]
        for group in key['scales']:
            idx=[fields.index(name) for name,cat,_ in key['items']if cat==group]
            xs=a[:,idx]
            out=np.full(len(xs),np.nan)
            for i,v in enumerate(xs):
                selected=[max(int(code)-2,0)for code in v if np.isfinite(code)]
                if 2*len(selected)>=len(v):out[i]=sum(selected)/len(selected)
            outcome.append(out)
        y=np.array(outcome).T
    need(np.isin(sign,[-1,1]).all() and np.max(np.abs(x[np.isfinite(x)]))<=2,'Trait range')
    need(np.nanmin(y)>=0 and np.nanmax(y)<=(1 if k=='sun' else 3),'Reference range')
    return x,sign,ix,y,stream('respondent',k).permutation(len(x))%5

def split(k,sign,ix):
    labels=np.repeat((ix%2==0).reshape(-1,1),100,axis=1)
    r=stream('OS','shuffle',k)
    for dom in (1,3,4):
        for pol in (-1,1):
            subset=(ix//2==dom)&(sign==pol)
            # Generator.permuted(...,axis=0) shuffles each column separately.
            for j in range(1,100):labels[subset,j]=r.permutation(labels[subset,0])
    return labels

def differences(k,x,s,ix,labels):
    means=np.full((len(x),3,2),np.nan)
    for j,dom in enumerate((1,3,4)):
        for p,sign in enumerate((1,-1)):
            cell=(ix//2==dom)&(s==sign)
            values=[]
            for state in (True,False):
                v=x[:,cell&(labels==state)]
                den=np.isfinite(v).sum(1)
                values.append((np.nansum(v,axis=1),den,v.shape[1]))
            (a,n,l),(b,m,h)=values
            ok=(n>0)&(m>0)
            if k=='bri':ok&=n+m>max(l,h)
            means[ok,j,p]=(a[ok]/n[ok]-b[ok]/m[ok])/2
    count=np.isfinite(means).sum(2)
    return np.where(count,np.nansum(means,axis=2)/np.maximum(1,count),np.nan),means

def vectors(z,y):
    # Each pair stores count, raw sums and cross products independently.
    a=z[:,:,None];b=y[:,None,:]
    valid=np.isfinite(a+b)
    a=np.where(valid,a,0)
    b=np.where(valid,b,0)
    return np.stack([valid,a,b,a*a,a*b,b*b],axis=1).reshape(len(z),6,-1)

def standard(v):
    n,x,y,xx,xy,yy=np.moveaxis(v,-2,0)
    n0=np.maximum(n,1.)
    dx=xx-x**2/n0
    dy=yy-y**2/n0
    scale=dx*dy
    return np.where((n>2)&(scale>1e-12),(xy-x*y/n0)*np.sqrt(np.maximum(0.,n-1.))/np.sqrt(scale.clip(min=1e-12)),0)

def statistic(v,size):
    left=standard(v)
    right=standard(v.sum(axis=0)-v)
    return np.mean(np.sum(left*right,axis=-1),axis=0)/(v.shape[-1]*size)

def verify_model(k,a):
    x,s,ix,y,f=a
    labels=split(k,s,ix)
    scores=[]
    for j,row in enumerate(labels.T):
        z,parts=differences(k,x,s,ix,row)
        v=vectors(z,y)
        groups=[v[(f==t)&v[:,0].any(1)] for t in range(5)]
        block=np.stack([g.sum(0) for g in groups])
        n=sum(map(len,groups))
        scores.append(statistic(block,n if j==0 else count))
        if not j:
            peak=np.max(np.abs(standard(block.sum(0))))
            orig=groups
            count=n
            both=parts
    need(count==len(q.proof.persons(k)['model']),'Cohort changed')
    rank=1+sum(v>=scores[0] for v in scores[1:])
    r=stream('primary-boot',k)
    draws=[]
    for _ in range(80):
        batches=[]
        for v in orig:
            draw=r.integers(len(v),size=(25,len(v)))
            freq=np.zeros((25,len(v)))
            np.add.at(freq,(np.arange(25)[:,None],draw),1.)
            batches.append(np.einsum('ij,jmn->imn',freq,v,optimize=True))
        draws.extend(statistic(np.stack(batches),count))
    raw=np.array(draws)
    theta=scores[0]
    lo,hi=np.quantile(theta*2-raw,[.025,.975])
    p=(1+np.sum(raw>=2*theta))/2001.
    r=read(ROOT/('model-'+k)/'RESULT.json')
    path=ROOT/('model-'+k)/'work/resample.npz'
    need(sha(path)==r['product'],'Draw digest')
    with np.load(path,allow_pickle=False)as bundle:
        e=max(compare(bundle['statistics'],scores),compare(bundle['replicates'],raw))
    candidate=r['candidate']
    check=dict(people=count,rank=rank,peak=peak,estimate=theta,lower=lo,upper=hi,p=p,
               gated=p if rank<=2 and peak>2.8 and lo>0 else 1.,draws=2000)
    need(set(check)==set(candidate),'Score keys')
    return max(e,max(compare(v,candidate[name])for name,v in check.items())),both

def summary(x,seed):
    r=stream('bootstrap',seed)
    samples=[]
    for _ in range(2000):samples.append(x[r.integers(len(x),size=len(x))].mean(axis=0))
    return np.column_stack([x.mean(axis=0),np.percentile(samples,[2.5,97.5],axis=0).T])

def extras(k,data,halves):
    x,s,ix,y,f=data
    rows=np.zeros((len(y),2))
    support=np.zeros(len(y),int)
    for fold in range(5):
        for i in range(3):
            for j in range(y.shape[1]):
                v=np.column_stack([halves[:,i,:],y[:,j]])
                ok=np.isfinite(v).all(1)
                train=v[ok&(f!=fold)]
                keep=ok&(f==fold)
                if len(train)<11 or not keep.any():continue
                z=(v-train.mean(0))/train.std(0)
                coef=np.corrcoef(train.T)[:2,2]
                rows[keep]+=z[keep,1::-1]*z[keep,2:]*coef
                support[keep]+=1
    use=support>0
    value=summary(rows[use]/support[use,None],'transfer-'+k)
    candidate=read(ROOT/('companion-'+k)/'RESULT.json')
    e=compare(candidate['transfer'],value)
    ok=sorted(q.proof.persons(k)['angle'])
    a=np.column_stack([np.nanmean(x[ok][:,ix==j],axis=1) for j in [0,1,4,5]])
    v=np.column_stack([a[:,2:].mean(1),a[:,:2].mean(1),y[ok][:,[1,2]if k=='sun'else [10,4]]])
    def angle(z):
        c=np.corrcoef(z.T)[:2,2:]
        return np.arctan2(c[0,1]-c[1,0],np.trace(c)),np.linalg.det(c)/np.linalg.norm(c,ord=2)
    theta,sv=angle(v)
    need(candidate['angle']['identified']==(sv>.10),'Orientation')
    if sv>.10:
        r=stream('rotation',k)
        boot=np.array([angle(v[r.integers(len(v),size=len(v))])[0] for _ in range(2000)])
        ci=np.percentile(np.angle(np.exp(1j*(boot-theta))),[2.5,97.5])+theta
        e=max(e,compare(candidate['angle']['angle'],[theta,*ci]))
    return e

def fixture():
    z=np.arange(500).reshape(100,5)
    v=vectors(z[:,0:1],z[:,1:3]).sum(0)
    compare(standard(v),[np.sqrt(99)]*2)
    try:compare([0],[1.e-12])
    except ValueError:return True
    return False

def execute(d,rec):
    k,=rec['args']
    data=records(k)
    e,halves=verify_model(k,data)
    err=max(e,extras(k,data,halves))
    return dict(source=k,rank_verified=True,draws=2000,permutations=99,maximum_error=err,
                human_fold=True,release=False)
