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

from .week15_r4_common import ROOT,FOLDER,gen,compare,interval,check,sources,read
from pathlib import Path
from scipy.special import ndtr, logsumexp, softmax
from scipy.optimize import minimize
import csv, hashlib, json, time
import numpy as np

SRC=ROOT/'.agent-state/drive-20261218/week13/source/optimal_nudging_changing_costs_data.csv'
MASS=np.diff(np.r_[0,ndtr((np.arange(10)-4.5)/1.75),1])
J=np.arange(25)
COL=J%5
# Original randomization namespace for the within-panel resampling.
HIST='b8c7da8fe15f91d149d44eefdd93d7ff4a88e0cc63ee0055239c02d684293ebc'
def inputs(u):
    return {**sources(u,__file__),ROOT/'tools/week15_follow.py':None,
       FOLDER/'REPLAY_SEARCH.md':None,SRC:'39e360b5002babf22454031666249507873aec64b9a736e359c2c72fd16f9532'}

def sha(v):
    return hashlib.sha256(json.dumps(v,sort_keys=True,allow_nan=False).encode()).hexdigest()

def source():
    games=[]
    with SRC.open(encoding='utf-8-sig',newline='') as f:
        for r in csv.DictReader(f):
            if r['is_practice'].lower() not in ('0','false'):continue
            a,b,c,z,h=[np.asarray(json.loads(r[k])).ravel() for k in
                ('weights','cost_matrix','payoff_matrix','click_values','uncovered_values')]
            rem=b.astype(int)
            use=[];shows=[]
            for j in z.astype(int):
                check(0<=j<25,'Out of range')
                if rem[j]>0:
                    use.append(j)
                    rem[j]-=1
                    if rem[j]==0:shows.append(j)
            check(np.array_equal(shows,h.astype(int)) and len(use)==int(r['points_click_cost']),'Recorded payments')
            games.append((r['participant_id'],int(r['trial_index']),r['problem_id'],r['nudge_type'],
                          a.astype(float).repeat(5),b.astype(int),c.astype(float)-5,use,len(z)>0,float(r['reaction_time'])))
    return sorted(games,key=lambda x:x[:2])

def features(w,prices,remaining,score,k,last,prior):
    order=len(prior)
    best=np.sort(score)
    edge=score-np.where(score==best[-1],best[-2],best[-1])
    gap=edge[COL]
    absolute=abs(gap)
    c=remaining
    gone=prices-c
    priority=w-c*100
    z=priority==np.max(priority,where=c>0,initial=-1e6)
    dist=np.zeros(25) if last<0 else np.hypot(J//5-last//5,COL-last%5)
    a=np.zeros((26,26))
    a[:25,:10]=np.column_stack([np.ones(25),c,w,J//5,COL,z,gone,dist,J//5==last//5,J==last])
    a[:25,10:15]=[np.log1p(k),np.log1p(edge.max()),order/30,(sum(prior)+1)/(order+2),prior[-1] if prior else .5]
    a[:25,15:]=np.column_stack([gap,absolute,gap*c,gap*w,absolute*c,absolute*w,c*w,
            c*w*absolute,(absolute-2).clip(0),(absolute-5).clip(0),(gone>0)&(c>0)])
    gain=np.maximum(gap[:,None]+w[:,None]*np.arange(-5,6),0)@MASS-gap.clip(0)-c
    return a,np.r_[gain,0.],np.r_[c>0,True]

def draw(logit,mask,r):
    c=softmax(np.where(mask,logit,-np.inf)).cumsum()
    c[-1]=1.
    return int((c<=r).sum())

def panel(games,beta=None,stream=None):
    series={};records=[];n=0
    for p,_,t,kind,w,price,prizes,path,clicked,ms in games:
        prior=series.setdefault(p,[])
        if kind=='random':
            left=price.copy();score=np.zeros(5);last=-1
            for k in range(1+int(price.sum())):
                a,v,legal=features(w,price,left,score,k,last,prior)
                if beta is None:
                    y=25 if k==len(path) else path[k]
                else:y=draw(a[:,:len(beta)]@beta,legal,stream[n,k])
                if y==25 and (not np.isfinite(ms) or ms<=0):break
                check(legal[y],'Illegal move')
                records.append((a,v,y,legal,p,t,n,k,last,score.copy()))
                if y==25:break
                left[y]-=1
                if left[y]==0:score[y%5]+=w[y]*prizes[y]
                last=y
            if beta is not None:clicked=last>=0
            n+=1
        prior.append(clicked)
    return [np.asarray(v) for v in zip(*records)]

def premium(a,scores):
    # The expected improvement is piecewise linear in the relative gap.
    knots=np.arange(6)
    inc=np.maximum(np.arange(-5,6)-knots[:,None],0)@MASS
    out=np.zeros(a.shape[:2])
    for j in J:
        w=a[:,j,2]
        changes=w[:,None]*np.arange(-5,6)
        s=np.broadcast_to(scores[:,None],(len(a),11,5)).copy()
        s[:,:,COL[j]]+=changes
        pair=np.sort(s,axis=2)
        edge=abs(s-np.where(s==pair[:,:,-1:],pair[:,:,-2:-1],pair[:,:,-1:]))
        v=np.zeros_like(changes)
        for h in J:
            if j==h:continue
            weight=a[:,h,2:3]
            price=a[:,h,1:2]
            jump=weight*np.interp(edge[:,:,COL[h]]/weight,knots,inc)-price
            np.maximum(v,jump,out=v,where=price>0)
        out[:,j]=np.where(a[:,j,1]>0,v@MASS,0.)
    return out

def solve(a,y,m):
    i=np.arange(len(y))
    def objective(b):
        logits=np.where(m,a@b,-np.inf)
        c=logsumexp(logits,axis=1)
        delta=np.exp(logits-c[:,None])
        delta[i,y]-=1.
        grad=np.einsum('ij,ijk->k',delta,a)+b*.5
        return (c-logits[i,y]).sum()+.25*b@b,grad
    start=np.zeros(a.shape[2])
    for options in [dict(maxiter=160),dict(maxiter=1500,maxls=70,maxcor=32)]:
        res=minimize(objective,start,jac=True,method='L-BFGS-B',options=dict(options,ftol=1e-10))
        if res.success and np.isfinite(res.fun):return res.x
        start=res.x
    raise ValueError('Fit did not converge')

def residual(a,v,mask):
    rows=a[mask]
    scale=np.sqrt((rows**2).mean(0))
    scale[scale<1e-8]=1.
    z=a/scale
    return z,v-z@np.linalg.lstsq(rows/scale,v[mask],rcond=1e-11)[0]

def mean_by(y,k):
    _,ix=np.unique(k,return_inverse=True)
    return np.bincount(ix,weights=y)/np.bincount(ix)

def folds(k,axis):
    v,i=np.unique(k,return_inverse=True)
    return gen('W14-'+axis,'master',0).permutation(len(v))[i]%5

def predict(z,y,m,last):
    a=np.where(m,z,-np.inf)
    direct=logsumexp(a,axis=1)-a[np.arange(len(y)),y]
    subset=y<25
    consistent=((COL==last[:,None]%5)==(y%5==last%5)[:,None])[subset]
    choices=a[subset,:25]
    condition=np.zeros(len(y))
    condition[subset]=logsumexp(choices,axis=1)-logsumexp(np.where(consistent,choices,-np.inf),axis=1)
    return np.stack([direct,condition])

def evaluate(data,view,axis,mode,key,folder,panel_id=0):
    x,_,y,m,_,_,ids,_,last,_=data
    take=~m[:,:25].all(axis=1)
    if view=='resolved':take&=~m[np.arange(len(m)),last]
    if view=='leader':
        pos=np.flatnonzero(x[:,0,11]>0)
        take=pos[np.unique(ids[pos],return_index=True)[1]]
    a,v,y,m,p,t,ids,k,last,score=[r[take] for r in data]
    check((last>=0).all() and m[np.arange(len(y)),y].all(),'Broken prefix')
    extra=premium(a,score) if mode=='two' else None
    pf=folds(p,'people');tf=folds(t,'tasks')
    dev=np.full((2,2,len(y)),np.nan)
    masks=list(np.ndindex(5,5)) if axis=='joint' else list(zip(range(5),range(5)))
    seen=np.zeros(len(y))
    for i,(r,c) in enumerate(masks):
        if axis=='joint':
            test=(pf==r)&(tf==c)
            train=(pf!=r)&(tf!=c)
        else:
            test=(pf==r) if axis=='person' else (tf==c)
            train=~test
        check(train.any() and test.any(),'Fold support')
        seen[test]+=1
        use=train[:,None]&m
        use[:,-1]=False
        if mode=='switch':direct,increment=a[:,:,:15].copy(),v
        else:
            direct,increment=residual(a,v,use)
            if mode=='two':
                direct=np.dstack([direct,increment])
                _,increment=residual(direct,extra,use)
        for j,rules in enumerate([direct,np.dstack([direct,increment])]):
            b=solve(rules[train],y[train],m[train])
            dev[j,:,test]=predict(rules[test]@b,y[test],m[test],last[test]).T
        (folder/'FOLD.json').write_text(json.dumps(dict(panel=panel_id,view=view,done=i+1,at=time.time())))
    check((seen==1).all() and np.isfinite(dev).all(),'Incomplete folds')
    cross=np.select([y==25,y==last,(y%5)==(last%5)],[0,1,2],3)
    tags=['Stop','Repeat payment','Other cell same option','Other option']
    if mode=='switch':tags=['Stop','Same cell','Other cell in same option','Other option']
    counts={label:int((cross==i).sum()) for i,label in enumerate(tags)}
    if mode=='switch':counts['States evaluated']=len(y)
    else:counts.update({'All trials':2500,'Trials reaching view':len(np.unique(ids)),'Held actions':len(y),'Test groups':len(masks)})
    out={}
    for j,mask in enumerate([y>=0,y<25]):
        if j and mode=='switch':continue
        for label,groups in [('person',p),('task',t)]:
            gain=np.subtract(*(mean_by(row[j,mask],groups[mask]) for row in dev))
            if mode=='switch':
                tag={'person':'Participant gain','task':'Task gain'}[label]
                seed=tag
            elif mode=='two':
                part=['Action','Switch given continuation'][j]+' by '+label
                tag=part+' gain';seed=(key,part)
            else:
                tag=['action','switch'][j]+' '+label
                seed=(key,view,tag)
            out[tag]=(float(gain.mean()),interval(gain,seed),len(gain))
    return counts,out

def fixture(u):
    w=np.ones(25)*4
    c=np.ones(25,int)*3
    a,v,m=features(w,c,c,np.zeros(5),0,-1,[])
    check(m.all() and not a[25].any() and np.isclose(v[0],4*(np.arange(-5,6).clip(0)@MASS)-3),'Bounded gain')
    a[1:25,1]=0
    check(not premium(a[None],np.zeros((1,5))).any(),'No second payment')
    a[2,1]=1.
    e=premium(a[None],np.zeros((1,5)))[0,0]
    # If the first prize is positive, the rival has to beat it.
    target=MASS@np.maximum(0,np.maximum(4*np.arange(-5,6)[None,:]-np.maximum(4*np.arange(-5,6)[:,None],0),0)@MASS-1.)
    check(np.isclose(e,target) and e>0,'Independent second reveal')
    y=np.array([0,25]); mask=np.ones((2,26),bool)
    pred=predict(np.zeros((2,26)),y,mask,np.array([0,0]))
    check(np.allclose(pred[0],np.log(26)) and np.isclose(pred[1,0],np.log(5)),'Null loss')
    return dict(bounded=True,conditional=True,premium=True)

def run(u,d):
    key=u[3:]
    games=source()
    data=panel(games)
    a,v,y,m,p,t,ids,k,last,_=data
    check((len(np.unique(ids)),len(y),int((~m[:,:25].all(axis=1)).sum()))==(2500,14561,11524),'Support changed')
    if 'policy' in key:
        _,_,law,mode=key.split('-')
        direct=a[:,:,:15 if law=='direct' else 26]
        scales=np.sqrt((direct[:,:25][m[:,:25]]**2).mean(axis=0))
        scales[scales<1e-8]=1.
        beta=solve(direct/scales,y,m)/scales
        length=1+max(r[5].sum() for r in games if r[3]=='random')
        stats={};counts={'Completed panels':20,'Source trials per panel':2500}
        prior=read(d/'RESERVATION.json')['review']
        for i in range(20):
            seed=sha([key,HIST,i])
            dest=d/f'panel-{i:02}.json'
            old=d.with_name(u)/dest.name
            if d.name!=u and old.exists() and read(old).get('pins')==sha(read(FOLDER.parents[3]/'.agent-state/drive-20261221/week15/reviews'/prior['review'])['pins']):
                obj=read(old)
                check(obj['key']==seed and obj['checksum']==sha(obj['stats']),'Resume')
                result=obj['stats']
            else:
                stream=gen('LOOK-policy',law,i).random((2500,length))
                if mode=='path':current=panel(games,beta,stream)
                else:
                    current=list(data)
                    current[2]=np.array([draw(logits,mask,r) for logits,mask,r in zip(direct@beta,m,stream[ids,k])])
                result={}
                for view in ('revealed','leader'):
                    _,s=evaluate(current,view,'joint','policy',seed,d,i)
                    result.update({view+' '+label:value for label,value in s.items()})
            obj=dict(key=seed,stats=result,checksum=sha(result),pins=sha(read(ROOT/'.agent-state/drive-20261221/week15/reviews'/prior['review'])['pins']))
            with dest.open('x') as f:json.dump(obj,f)
            check(read(dest)==obj or sha(read(dest))==sha(obj),'Checkpoint')
            for label,(point,ci,n) in result.items():
                stats.setdefault(label,[]).append(point)
                counts[label+' screens']=counts.get(label+' screens',0)+int(point>.005 and ci[0]>0)
            (d/'PANELS.json').write_text(json.dumps(dict(done=i+1,total=20,at=time.time())))
        estimates={h+' gain':(np.mean(x),interval(x,(key,h+' gain')),20) for h,x in stats.items()}
        how='Recreate 20 panels by the '+law+' policy on '+mode+' paths. Refit the two views at 25 crossed folds. Check within-panel calls and panel-level intervals.'
    else:
        simple=key=='LOOK-switch'
        view,axis=('revealed','joint') if simple else key.split('-')[-2:]
        counts,estimates=evaluate(data,view,axis,'switch' if simple else 'two',key,d)
        how='Check '+view+' decisions under '+axis+' exclusion. Compare masked conditional logits, with separate participant and task draws. '+('Add one disclosure value.' if simple else 'Add the independently enumerated premium of an optional second disclosure after projecting on the training design.')
    return compare(u,'Experiment 5. Reconstruct random-price trials and all earlier payment history from the source archive.',how,estimates,counts,'Selected paths and repeated tasks limit generalization.')
