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

from pathlib import Path
import numpy as np
from . import week20_replay as prior, week20_source as src, week22_acoustic as audio
from .week22_check import need, read, sha, cp, q, stream, compare, summary, ROOT

PANEL={'c1':'bias-c1-repair1','urai':'bias-urai','ravdess-positive':'ravdess-positive',
       'ravdess-rest':'ravdess-rest','crema-spoken':'crema-spoken','c3b-spoken':'c3b-spoken'}

def regression(x,y,g,f):
    # Fit by least squares on actual rows with equal subject weights. Evaluate
    # the residuals directly instead of using augmented moment matrices.
    n=len(f)
    counts=np.bincount(g)
    weights=1/np.sqrt(counts[g])
    out=np.empty((n,4))
    width=x.shape[1]
    for fold in range(5):
        train=f[g]!=fold
        xx=x[train]*weights[train,None]
        yy=y[train]*weights[train]
        fit=[]
        for size in (width-2,width-1,width):
            beta,_,rank,_=np.linalg.lstsq(xx[:,:size],yy,rcond=None)
            need(rank==size,'Unidentified regressor')
            fit.append(beta)
        influence=np.linalg.pinv(xx.T@xx)*sum(f!=fold)
        for k in np.flatnonzero(f==fold):
            a=x[g==k]
            b=y[g==k]
            errors=[b-a[:,:len(s)]@s for s in fit]
            row=fit[2]-influence@(a.T@errors[2]/len(a))
            vals=np.mean(np.square(errors),axis=1)
            out[k]=[row[-1],row[-2],vals[0]-vals[2],vals[1]-vals[2]]
    return out

def bias(k):
    q.authorize(k)
    key='df.csv' if k=='c1' else '2ifc_data_allsj.csv'
    p,=[src.pin(e) for e in src.entries(k)if Path(e['path']).name==key]
    data=prior.session_rows(p,k)
    ix=np.lib.stride_tricks.sliding_window_view(np.arange(len(data)),9)
    contiguous=(np.diff(data[ix,1],axis=1)==0)&(np.diff(data[ix,2],axis=1)==1)
    ix=ix[contiguous.all(1)]
    need(len(ix)==(70144 if k=='c1' else 55283),'Trial support')
    ix=ix[data[ix,4].all(1)]
    here,prev=data[ix[:,-1]],data[ix[:,-2]]
    person=here[:,0].astype(int)
    n=len(np.unique(person))
    need(set(person)==set(range(n))==set(data[:,0]),'Subject roster')
    ev=here[:,9]
    low=-prev[:,6]
    sight=np.sign(ev)
    win=prev[:,8]
    plus=win*prev[:,7]
    minus=(win-1)*prev[:,7]
    x=np.column_stack((np.ones(len(ix)),sight,ev,low,sight*low,ev*low,win,plus,minus,minus*low,plus*low))
    if k=='c1':
        # Only the two known parallel nuisance columns may be redundant.
        basis=np.delete(x,[2,5],1)
        verify=basis@np.linalg.lstsq(basis,x,rcond=None)[0]
        need(abs(verify-x).max()<1.e-11,'Unexpected trial basis')
        x=basis
    f=stream('folds','bias-'+k).permutation(n)%5
    estimates=regression(x,here[:,7],person,f)
    r=read(ROOT/PANEL[k]/'RESULT.json')
    need(r['people']==n and r['trials']==len(ix) and r['draws']==2000,'Trial population')
    return compare(r['candidate'],summary(estimates,'trial-'+k))

def accuracy(a,g,f,j,labels):
    hit=np.empty((1+g.max(),2))
    lo,hi=labels
    for fold in range(5):
        x,y=[a[(f[g]!=fold)&(j==label)] for label in labels]
        u,v=x.mean(0),y.mean(0)
        cov=((x-u).T@(x-u)+(y-v).T@(y-v))/(len(x)+len(y))
        w=np.linalg.lstsq(cov+.1*np.eye(len(u)),v-u,rcond=None)[0]
        for i in np.flatnonzero(f==fold):
            for side,c in enumerate((lo,hi)):
                guess=(a[(g==i)&(j==c)]-(u+v)/2)@w>0
                hit[i,side]=np.mean(guess==side)
    return hit.mean(1)

def features(z,keep):
    # Average decoded windows separately inside each retained clip.
    a,b,t,which=[z[k]for k in ('features','formants','offset','clip')]
    order=np.argsort(which,kind='stable')
    parts=np.split(order,np.bincount(which,minlength=len(keep)).cumsum()[:-1])
    ans=[]
    for i in np.flatnonzero(keep):
        ii=parts[i]
        x=a[ii].astype(float)
        db=10*np.log10(np.exp(2*x[:,6]).mean())
        density=16000*len(ii)/(4000+np.ptp(t[ii]))
        ans.append([db,density,(x[:,12]-x[:,13]).mean(),b[ii,0].mean(dtype=float),
                    b[ii,1].mean(dtype=float),(x[:,15]-x[:,13]).mean()])
    return np.array(ans)

def estimate(arm,x,g,j,f):
    groups=np.arange(len(f))
    z=np.zeros_like(x)
    for i in groups:
        a=x[g==i]
        z[g==i]=(a-a.mean(0))/a.std(0)
    m=np.array([[z[(g==i)&(j==t)].mean(0) for t in range(1+j.max())] for i in groups])
    if arm=='positive':
        diff=m[:,1:]-m[:,:1]
        unit=diff/np.linalg.norm(diff,axis=2,keepdims=True)
        cosine=(unit[:,0]*(unit[:,1]-unit[:,2])).sum(1)
        return np.stack([cosine,accuracy(z,g,f,j,(1,3))-accuracy(z,g,f,j,(1,2))],axis=1)
    rms=m[:,:,0]
    delta=rms[:,1]-rms[:,0]
    if arm=='rest':return np.c_[delta,rms[:,2:].mean(1)-rms[:,1]]
    return np.column_stack([delta,accuracy(z,g,f,j,(0,1)),rms[:,2:]-rms[:,1,None]])

def voice(tag):
    k,arm=tag.split('-')
    q.authorize(k)
    meta=audio.review([k,arm])
    keep,g,j,_,e=audio.frame(k,arm,meta)
    need(e['history'],'Speaker clearance')
    p=src.LOCAL/('frame-'+k)/'work/frame.npz'
    need(sha(p)==meta['frame'],'Window provenance')
    with np.load(p,allow_pickle=False)as bundle:x=features(bundle,keep)
    f=stream('folds',k).permutation(len(np.unique(g)))%5
    m=estimate(arm,x,g,j,f)
    r=read(ROOT/tag/'RESULT.json')
    need(r['clips']==len(g) and r['people']==len(m) and r['draws']==2000,'Population')
    return compare(r['candidate'],summary(m,tag))
