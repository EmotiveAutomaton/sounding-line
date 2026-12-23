"""Independent replay of exposure, conditional Tobit slopes, rotations and paired tails.
DESIGN CHECK (2026-12-22)
Lessons read: LESSONS sections 3 to 5 and CONTROLS section 1.
Gates, null/alternative/direction: under the null and under the alternative
require complete records and intact clusters. Failure in either direction
can create a false positive by leakage or a false negative by mispairing.
Verdict bands per arm, exhaustive: withhold unsupported or ambiguous fields,
quarantine failed checks, otherwise retain audited structure only.
"""
from pathlib import Path
import hashlib,math,time
import numpy as np
from scipy.optimize import minimize
from scipy.special import logsumexp
from runners.stage14.common import read,freeze,atomic,now
from . import week16_audit as audit, week16 as reg
from . import week16_check16_diary as reader, week16_check16_integral as fit
from .week15 import require


def paths():
    return [audit.source('openesm-0057',x) for x in ('*static.tsv','*ts.tsv')]


def inputs(u):
    return [Path(reader.__file__),Path(fit.__file__),reg.DESIGN.parent/'week10/TRD1_BINDING.md',
            reg.DESIGN/'PERSON_2_CLOCK.md',reg.DESIGN.parent/'week7/ANSWERED_PROMPTS.md',
            paths()[1].parent.parent/'DOCUMENTED_METADATA.json',
            *audit.registered('PERSON-bind',paths())]


def random(label,i):
    message='|'.join(['W16','0','PERSON2',label,str(i)])
    return np.random.default_rng(int.from_bytes(hashlib.sha256(message.encode()).digest()[:16],'little'))


def orthogonal(i):
    # Different construction, same ordered normal columns and positive diagonal convention.
    normals=random('rotations',i).standard_normal((5,5))
    basis=[]
    for col in normals.T:
        v=col.copy()
        for b in basis:
            v-=b*(v@b)
        basis.append(v/np.linalg.norm(v))
    return np.array(basis).T


def turn(z,k):
    z=z.copy()
    v=math.radians(k)
    c,s=math.cos(v),math.sin(v)
    z[:,1:3]=np.stack([z[:,1]*c-z[:,2]*s,z[:,1]*s+z[:,2]*c],axis=1)
    return z


def profile(z,train,cells):
    loss=[]
    summaries=[]
    for row in (cells[2],cells[4]):
        p,cue=row[2],row[-1][:,0]
        count=np.bincount(p,minlength=len(train))
        keep=train&(count!=0)
        y=np.bincount(p,cue,minlength=len(train))[keep]/count[keep]
        summaries.append((z[keep],y))
    for k in range(-90,90,5):
        total=0.
        for j,(people,y) in enumerate(summaries,1):
            x=np.c_[np.ones(len(y)),turn(people,k)[:,j]]
            resid=y-x@np.linalg.lstsq(x,y,rcond=None)[0]
            total+=len(y)*np.log(max(1.e-12,np.mean(resid**2)))
        loss.append((total,k))
    return min(loss)[1]


def entry(z,train,records):
    total=np.zeros(len(train))
    for _,p,label in records:
        m=int(label.max())+1
        use=train[p]
        idx=p[use]
        freq=np.bincount(label[use],minlength=m)
        require(min(freq)>0,'Unseen context category')
        x=np.column_stack([np.ones(len(z)),z])
        # Factor the score over observations. Collapse only the gradient by owner.
        def fun(v):
            b=v.reshape(x.shape[1],m)
            a=x@b
            score=a-logsumexp(a,axis=1,keepdims=True)
            d=np.bincount(idx,minlength=len(z))[:,None]*np.exp(score)
            np.add.at(d,(idx,label[use]),-1.)
            g=x.T@d
            g[1:]+=b[1:]
            return -score[idx,label[use]].sum()+np.sum(b[1:]**2)*.5,g.ravel()
        opt=minimize(fun,np.zeros(m*x.shape[1]),jac=True,method='L-BFGS-B',
            options=dict(maxiter=800,ftol=1.e-14))
        require(opt.success,'Independent exposure fit failed')
        xx=x@opt.x.reshape(x.shape[1],m)
        score=xx-logsumexp(xx,axis=1,keepdims=True)
        gain=score[p,label]-np.log(freq[label]/freq.sum())
        total+=np.bincount(p,gain,minlength=len(train))
    return total[~train]


def contrast(data,fold,events,eqs):
    contributions=np.zeros((6,len(fold)))
    prepared=[]
    for k in range(5):
        mask=fold!=k
        z=(data-data[mask].mean(axis=0))/data[mask].std(axis=0)
        selected=turn(z,profile(z,mask,eqs))
        contributions[0,~mask]=entry(z,mask,events)
        for dim,_,pid,y,controls in eqs:
            focal=controls[:,0]
            base=np.c_[np.ones(len(pid)),controls]
            level=np.column_stack((base,z[pid]))
            args=(pid,y,focal,mask)
            r0,b0=fit.model(base,*args)
            a,ba=fit.model(level,*args,np.r_[b0[:-1],np.zeros(5),b0[-1]])
            plus=focal*selected[pid,dim]
            b,_=fit.model(np.c_[base,plus],*args,np.r_[b0[:-1],0.,b0[-1]])
            contributions[1,~mask]+=a-r0
            contributions[2,~mask]+=b-a
            start=np.r_[ba[:-1],0.,ba[-1]]
            for j,vec in enumerate([selected,z,turn(z,45)],3):
                if j==3 or dim in (1,2):
                    prediction,_=fit.model(np.c_[level,focal*vec[pid,dim]],*args,start)
                contributions[j,~mask]+=prediction-a
            prepared.append((args,z,dim,level,a,start))
    return contributions,prepared


def random_gain(prepared,i,n):
    total=0.
    q=orthogonal(i)
    for args,z,k,level,a,start in prepared:
        p,_,variable,_=args
        slope=variable*(z@q[:,k])[p]
        alt,_=fit.model(np.c_[level,slope],*args,start)
        total+=sum(alt-a)
    return float(total/n)


def result(d,token):
    cal=reg.completed('PERSON-2-cal')
    # Derive the screen again from the fixed 200 panel identities.
    calls={}
    for i in range(200):
        for label,a in read(cal/f'cell-{i:04d}.json')['result'].items():
            calls[label]=calls.get(label,0)+int(a['call'])
    plant=[calls.pop(f'slope {x} percent') for x in (10,25,50)]
    passed=all(v<=20 for v in calls.values()) and plant[1]>=160 and sorted(plant)==plant
    require(passed==read(cal/'RESULT.json')['qualified'],'Independent calibration discrepancy')
    if not passed:
        rc=read(reg.completed('PERSON-bind')/'cell-support.json')
        count=next(x['groups'] for x in rc['data']['rows'] if x['field']=='0057.social_complete')
        return audit.record(count,{'social_inventory':count},'Screen failed before estimation.',screen_held=True)
    files=paths()
    meta=read(files[1].parent.parent/'DOCUMENTED_METADATA.json')
    keys=('id','wave','day','beep','created_esm','ended_esm')
    timing=[{k:r[k] for k in keys} for r in reader.read_table(files[1])]
    count=sum(math.isfinite(reader.rating(r['beep'])) for r in timing)
    require(count==0 and 'no beep information available' in meta['additional_comments'],
            'Unregistered scheduled timing')
    pairs=sum(linked for _,_,linked in reader.ordered(timing))
    require(len(timing)==64810 and pairs==42736,'Independent clock audit')
    x,f,visits,tests=reader.extract(*(reader.read_table(p) for p in files))
    sums,designs=contrast(x,f,visits,tests)
    bench=[]
    for i in range(200):
        start=time.process_time()
        gain=random_gain(designs,i,len(f))
        require(math.isfinite(gain),'Invalid null score')
        bench.append(gain)
        freeze(d/f'cell-rotation-{i:03d}.json',dict(token=token,i=i,gain=gain,cpu=time.process_time()-start))
        atomic(d/'ROTATIONS.json',dict(at=now(),finished=i+1,required=200))
    p=float(sums[3].mean())
    draws=random('whole',0).choice(sums[3],size=(2000,len(f))).mean(1)
    ci=np.percentile(draws,[2.5,97.5])
    stats=dict(point=p,lo=float(ci[0]),hi=float(ci[1]),rotation95=float(np.percentile(bench,95)),
               rotations_below=sum(g<p for g in bench))
    for name,j in [('expo_gain',0),('A_gain',1),('B_minus_A',2),('unrotated',4),('fixed45',5)]:
        stats[name]=float(np.mean(sums[j]))
    n=dict(people=len(f),prompts=len(visits[0][1]),scheduled_keys=count,answered_pairs=pairs)
    for _,name,pids,_,_ in tests:
        n[name+'_prompts']=len(pids)
        n[name+'_people']=len(set(pids))
    return audit.record(len(f),n,'The replay covers adjacent answers only because scheduled numbers are unavailable.',
                        stats,int((draws<=0).sum()))


def assemble(u,d,token,replay=False):
    x=audit.persist(d,token,replay,lambda:result(d,token))
    if x['support']=='scored':
        rotation=[]
        for i in range(200):
            row=read(d/f'cell-rotation-{i:03d}.json')
            require(row['token']==token and row['i']==i,'Reordered rotation')
            rotation.append(row['gain'])
        require(float(np.percentile(rotation,95))==x['statistics']['rotation95'],'Rotation audit')
    return x


def fixture(u):
    q=orthogonal(0)
    require(np.allclose(q@q.T,np.eye(5)),'Rotation basis')
    return dict(independent_basis=True)
