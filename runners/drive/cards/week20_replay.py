"""W20 CHECK20, independent implementation.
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
import csv
import hashlib
import io
import zipfile
import math
import numpy as np
from scipy.linalg import qr
from scipy.special import expit
from .week20_gate import DEF,DESIGN,LOCAL,STAGE,admissible,completed,controls,freeze,history,need,read,sha,tick
from .week20_source import entries,pin,gate
FILES=DEF+['../../../docs/design/stage-15/week20/REPLAY.md']
HUMAN=True
PEAK=4
BASE={'c1':'actual-c1-repair1','urai':'actual-urai','rt':'rt-primary'}
def authorize():
    # Only admit human replay after all preceding reserve tiers are resolved.
    for key in ('R1','R2','R3'):
        v=read(STAGE/(key+'.json'))
        need(v['tier']==key and v['verified'] and v['complete'],'Open tier')
    return controls()
def review(args):
    k,=args
    need(k in BASE,'Source')
    tags=[BASE[k]]
    if k!='rt':
        if completed('distant-'+k)['eligible']:tags.append('mask-'+k)
    files=[]
    for tag in tags:
        item=completed(tag)
        need(item['draws']==2000 and item['passes_form'] and item['candidate']==sha(LOCAL/tag/'CANDIDATE.json'),'Evidence')
        files.append(sha(LOCAL/tag/'BLOCK_DONE.json'))
    return dict(bind=admissible(k),components=tags,terminals=files,
                reserve=[sha(STAGE/(x+'.json'))for x in ('R1','R2','R3')],inputs=[x['sha256']for x in entries(k)])
def seeds(*parts):
    seed='W20/20261229/'+'/'.join([str(t)for t in parts])
    b=hashlib.sha256(seed.encode('ascii')).digest()
    return np.random.Generator(np.random.PCG64(int.from_bytes(b[:16],byteorder='little')))
def student(values,key):
    n,d=values.shape
    point=values.sum(axis=0)/n
    error=np.sqrt(np.sum((values-point)**2,axis=0)/(n*(n-1)))
    rand=seeds(key,'student')
    pivots=np.empty((2000,d))
    for j in range(2000):
        f=np.bincount(rand.integers(0,n,size=n),minlength=n)
        mean=f@values/n
        se=np.sqrt(f@(values-mean)**2/(n*(n-1)))
        need(min(se)>1.e-12,'Degenerate participant draw')
        pivots[j]=(mean-point)/se
    pivots.sort(axis=0)
    low=.025*pivots[49]+.975*pivots[50]
    high=.975*pivots[1949]+.025*pivots[1950]
    return np.stack([point,point-error*high,point-error*low],1)
def session_rows(p,k):
    c=k=='c1'
    fields=('subject_id session_id run_id trial_id drug sr_mapping choice correct stimulus strength rt pupil_raw version' if c
            else 'subjnr sessionnr blocknr trialnr resp correct stim coherence rt baseline_pupil decision_pupil feedback_pupil').split()
    seen={};blocks={};stratum={};serial={};rows=[]
    def num(s):
        return float('nan')if s.strip().lower()in ('','nan','na','null','n/a') else float(s)
    with open(p,encoding='utf-8-sig',newline='') as f:
        it=csv.reader(f);header=next(it)
        select=[header.index(x)for x in fields]
        for line in it:
            parts=[line[i]for i in select]
            sid=seen.setdefault(parts[0],len(seen))
            which=tuple(parts[:3])
            if c:
                a,m,y,correct,sign,level,rt,pupil=map(num,parts[4:12])
                version=parts[-1].strip().upper()
                valid=version in ('A','B','C','D')
                if valid:need('ABCD'[int(a+2*m)]==version,'Assignment')
                need(a in (0,1) and m in (0,1),'Codes')
                y=2*y-1;v=2*a-1;pol=2*m-1;signal=(2*sign-1)*level
                ok=valid and math.isfinite(pupil)
                phasic=0.
            else:
                y,correct,sign,level,rt,base,phase,feed=map(num,parts[4:])
                pol=0.;signal=sign*level;v=math.tanh(base);phasic=math.tanh(phase)
                ok=math.isfinite(feed);a=0
            group=(sid,a)
            if which not in blocks:
                blocks[which]=len(blocks)
                serial[which]=stratum.get(group,0)%5
                stratum[group]=stratum.get(group,0)+1
            good=ok and y in (-1,1) and correct in (0,1) and rt>0 and math.isfinite(signal+rt+v+phasic)
            rows.append([sid,blocks[which],num(parts[3]),serial[which],good,pol,v,y,correct,signal,
                         math.log(rt) if rt>0 else 0.,phasic])
    need((len(rows),len(blocks),len(seen))==((73840,462,19) if c else (67175,1350,27)),'Frame')
    return np.array(rows,dtype=float)
def design(rows):
    edges=np.r_[0,1+np.flatnonzero(np.diff(rows[:,1])),len(rows)]
    clock=np.empty(len(rows));valid=[]
    for start,stop in zip(edges,edges[1:]):
        clock[start:stop]=np.linspace(-1.,1.,stop-start)
        subset=rows[start:stop]
        active=0
        for j in range(len(subset)):
            if j and subset[j,2]!=subset[j-1,2]+1:active=0
            active=active+1 if subset[j,4] else 0
            if active>=9:valid.append(start+j)
    ix=np.asarray(valid,int)
    j=ix[:,None]-np.arange(1,9)
    signed=rows[j,7]
    feedback=signed*(2*rows[j,8]-1)
    decay=np.exp(-.24*np.arange(8))
    weights=decay/np.linalg.norm(decay)
    derivative=decay*np.arange(1,9);derivative/=np.linalg.norm(derivative)
    z=clock[ix];pol=rows[ix,5];v=rows[ix,6]
    a=rows[ix-1,10];b=rows[ix-2,10]
    nuisance=np.stack([np.ones(len(z)),z,z*z,z*z*z,pol,a,b,pol*a,pol*b,
                       feedback@weights,signed[:,0]*rows[ix-1,11],v],1)
    sensory=rows[ix,9]
    return rows[ix,:4].astype(int),nuisance,sensory,signed*weights,-v[:,None]*signed*derivative,(1+rows[ix,7])/2
def readout(des,mask):
    labels,u,e,h,d,y=des
    groups,folds=labels[:,0],labels[:,3]
    person=[]
    for unit in np.unique(groups):
        actor=np.flatnonzero(groups==unit)
        gain=[];decay=[];excess=[[],[]]
        for j in range(5):
            test=actor[folds[actor]==j];tr=actor[folds[actor]!=j]
            need(len(test) and len(tr)>25,'Empty split')
            r,piv=qr(u[tr],pivoting=True,mode='r',check_finite=False)
            diag=abs(r.diagonal())
            z=u[:,piv[diag>1.e-8*diag[0]]]
            diffuse=np.stack([e,h.sum(1)],axis=1)
            def estimate(b):
                X=np.c_[z,d.sum(1)] if b else z
                theta=np.r_[np.zeros(X.shape[1]),.8,.3,0.]
                for _ in range(18):
                    one=theta[:-3];two=theta[-3:-1];scale=theta[-1]
                    v=u[tr,-1]
                    motor=diffuse[tr]*np.exp((scale*v).clip(-3,3))[:,None]
                    linear=motor@two
                    pr=expit(X[tr]@one+linear)
                    M=np.c_[X[tr],motor,linear*v]
                    weighted=M*np.sqrt(pr-pr**2)[:,None]
                    delta=np.linalg.solve(weighted.T@weighted+np.identity(len(theta)),(y[tr]-pr)@M-theta)
                    theta+=delta/max(abs(delta).max(),1.)
                    theta[-1]=min(.8,max(-.8,theta[-1]))
                    if max(abs(delta))<1.e-6:break
                power=np.exp(np.clip(theta[-1]*u[test,-1],-3.,3.))
                history=theta[-2]*h[test]*power[:,None]
                if b:history+=theta[-4]*d[test]
                signal=z[test]@theta[:z.shape[1]]+e[test]*power*theta[-3]
                def loss(value):return np.logaddexp(0.,value*(1.-2*y[test]))
                cost=loss(signal+history[:,:4].sum(1))-loss(signal+history[:,4:].sum(1))
                return loss(signal+history.sum(1)),cost,theta
            a,m,_=estimate(False);b,n,par=estimate(True)
            gain.extend(a-b);decay.append(par[-4])
            for i,upper in enumerate((u[test,-1]<=0,u[test,-1]>0)):excess[i].extend((n-m)[upper])
        need(not mask or all(excess),'Empty tonic window')
        person.append([np.mean(gain),np.mean(decay)]+([np.mean(excess[0])-np.mean(excess[1])]if mask else []))
    return np.asarray(person)
def regress(raw,logtime):
    n=len(raw)
    # Eliminate column effects, then partial out the within-person
    # intercept, order trend and signed response in the normal equations.
    order=np.array([group+5*q for group in (0,3,1,2,4) for q in range(10)])-24.5
    def prep(x):
        y=x-np.mean(x,axis=0,keepdims=True)
        y-=np.mean(y,axis=1,keepdims=True)
        return y-(y@order/(order@order))[:,None]*order
    a=prep(np.abs(raw));b=prep(raw);y=prep(logtime)
    weight=np.einsum('ij,ij->i',a,b)/np.einsum('ij,ij->i',b,b).clip(1.e-10)
    z=a-weight[:,None]*b
    return (z*y).sum(1)/np.square(z).sum(1).clip(1.e-10)
def latency(p,d):
    order=[f'{k}{i}' for k in ('EXT','EST','AGR','CSN','OPN') for i in range(1,11)]
    strata=[[] for _ in range(10)]
    total=1015341
    # Stream twice to retain only eligible indices, then the sampled
    # response and clock vectors. Read no demographic fields.
    def parse():
        with zipfile.ZipFile(p)as archive:
            member,=[name for name in archive.namelist() if name.endswith('/data-final.csv')]
            with archive.open(member) as f:
                it=csv.reader(io.TextIOWrapper(f,encoding='utf-8-sig'),delimiter='\t')
                header=next(it)
                ids=[header.index(x)for x in order+[x+'_E'for x in order]]
                flag=header.index('IPC')
                for i,row in enumerate(it):
                    if row[flag] not in ('1','1.0'):continue
                    try:val=[float(row[j]) for j in ids]
                    except ValueError:continue
                    if all(x in (1,2,3,4,5)for x in val[:50])and all(100<=x<=60000 for x in val[50:]):
                        yield i,val
                need(i+1==total,'Reader count')
    for i,_ in parse():strata[i*10//total].append(i)
    sel=np.concatenate([seeds('rt','frame',i).choice(np.array(part),10000,replace=False)for i,part in enumerate(strata)])
    index={int(v):i for i,v in enumerate(sel)}
    domain=frozenset(range(total));people=frozenset(index)
    need(len(index)==100000 and history(domain,[],[people]),'Timer support')
    tick(d,'reconstructed sampling strata',10)
    data=np.full((100000,100),np.nan)
    for i,x in parse():
        if i in index:data[index[i]]=x
    need(np.isfinite(data).all(),'Missing rows')
    b=regress(data[:,:50]-3.,math.log(1000)-np.log(data[:,50:]))
    draws=[]
    r=seeds('rt','whole-bootstrap')
    for j in range(2000):
        idx=r.integers(0,10000,100000).reshape(10,10000)
        sample=np.take_along_axis(b.reshape(10,10000),idx,axis=1)
        draws.append(sample.mean())
        if j%200==199:tick(d,'second timer draws',j+1)
    draws.sort()
    return domain,people,np.array([[b.mean(),.025*draws[49]+.975*draws[50],.975*draws[1949]+.025*draws[1950]]])
def fixture():
    x=seeds('known').integers(-2,3,size=(200,50)).astype(float)
    t=.7*np.abs(x)+x+.4*np.arange(50)
    return bool(np.allclose(regress(x,t),.7)and np.allclose(regress(x,x),0.,atol=1.e-10)and controls())
def execute(d,rec):
    k,=rec['args']
    ids=rec['parameters']['components']
    if k=='rt':
        domain,people,est=latency(pin(entries('rt')[0]),d)
        old=[]
    else:
        path,=[pin(v) for v in entries(k) if v['path'].endswith('/df.csv' if k=='c1' else '/2ifc_data_allsj.csv')]
        rows=session_rows(path,k)
        domain=frozenset(map(int,rows[:,0]))
        e=design(rows)
        people=frozenset(map(int,e[0][:,0]))
        old=[domain]
        need(domain==people and history(domain,old,[people]),'Missing participant')
        tick(d,'second loader eligible windows',len(e[0]))
        scores=readout(e,len(ids)==2)
        est=student(scores[:,:2],k)
        if len(ids)==2:est=np.vstack([est,student(scores[:,2:3],'masked-'+k)])
        np.save(d/'work/influence.npy',scores)
        for tag in ids:
            need(completed(tag)['support']==len(e[0])and completed(tag)['blocks']==len(set(e[0][:,1])),'Trial frame')
    # No first-implementation figures are opened until the replay is complete.
    expected=[]
    for tag in ids:
        v=read(LOCAL/tag/'CANDIDATE.json')
        for row in ([v] if isinstance(v,dict)else v):
            need(row['n']==len(people),'Count mismatch')
            expected.append([row['estimate'],row['lower'],row['upper']])
    need(est.shape==np.shape(expected) and np.isfinite(est).all(),'Shape')
    delta=float(abs(est-np.array(expected)).max())
    need(delta<1.e-8,'Score mismatch')
    with gate.support()as (_,second,selector):
        for a,b,c in est:
            value=dict(estimate=float(a),lower=float(b),upper=float(c),n=len(people))
            table=[(1,'summary',[second.Entry(value,people)])]
            allowed=selector.choose(dict(fine=[],coarse=[],summary=table),domain,old)
            alt,_=second.decide(table,domain,old)
            need(allowed==alt and alt['summary']==[value],'Disclosure')
    freeze(d/'REPLAY.json',est.tolist())
    return dict(source=k,release=False,human_fold=True,verified=True,draws=2000,
                max_error=delta,replay=sha(d/'REPLAY.json'),count=len(people))
