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

import numpy as np
import pandas as pd
from pathlib import Path
from datetime import datetime
from sklearn.linear_model import LogisticRegression
from .week15_r4_common import check,gen,interval,compare,sources,FOLDER
from . import week15_r4_paragon as g

PARTNERS=['interaction_partner'+str(j+1) for j in range(5)]
def inputs(u):
    return {**sources(u,__file__),FOLDER.parents[3]/'tools/week15_follow.py':None,Path(g.__file__):None,FOLDER/'REPLAY_DIARY.md':None,**{g.raw(k):v for k,v in g.HASHES.items()}}

def raw(k,cols):
    names=['id','day','beep','interaction',*cols]
    return pd.read_csv(g.raw(k),sep='\t',low_memory=False,dtype={'id':'str'},usecols=list(dict.fromkeys(names)))

def reports(k,cols):
    f=raw(k,cols)
    return f[f.interaction.eq(1)&f.id.notna()&f.day.mod(1).eq(0)].sort_values(['id','day','beep'])

def answered(k,cols):
    def parse(v):
        try:z=datetime.fromisoformat(str(v).replace('Z','+00:00'))
        except ValueError:return np.nan
        return z.timestamp() if z.utcoffset() is not None and not z.utcoffset().total_seconds() else np.nan
    f=raw(k,['created_esm','ended_esm',*cols])
    f=f[f.id.notna() & f.id.ne('')].copy()
    f['created']=f.created_esm.map(parse)
    f['answered']=f.ended_esm.map(parse)
    day=np.floor(f.created/86400)
    bad=(~np.isfinite(f.created))|(~np.isfinite(f.answered))|(f.created>f.answered)|f.duplicated(['id','answered'],keep=False)
    bad|=f.day.ne(day-day.groupby(f.id).transform('min')+1)
    return f[~f.id.isin(f.loc[bad,'id'])].sort_values(['id','answered']).reset_index(drop=True)

def acts(u):
    f=answered('0057',PARTNERS+['type_interaction','beh_help'])
    following=f.shift(-1)
    flag=f.interaction.eq(1)
    f['partner']=f[PARTNERS].bfill(axis=1).iloc[:,0]
    f['rate']=(1+flag.groupby(f.id).cumsum())/(3+f.groupby('id').cumcount())
    take=flag&following.interaction.isin([1,2])&following.id.eq(f.id)&following.day.eq(f.day)&following.created.gt(f.answered)
    t=f.loc[take]
    p=np.unique(t.id,return_inverse=True)[1]
    strata=gen(u[3:]).permutation(p.max()+1)[p]%5
    X=np.column_stack([t.rate,t.beep.fillna(0),t.beep.isna(),t.day]+[t[k].eq(v) for k,n in [('partner',11),('type_interaction',3),('beh_help',6)] for v in range(1,n+1)])
    y=following.interaction[take].eq(1).to_numpy(int)
    gain=np.zeros(len(t))
    for h in range(5):
        test=strata==h
        for width,sign in [(4,1),(X.shape[1],-1)]:
            model=LogisticRegression(max_iter=500).fit(X[~test,:width],y[~test])
            gain[test]-=sign*model.predict_log_proba(X[test,:width])[np.arange(test.sum()),y[test]]
    v=g.average(gain,p)
    return compare(u,'OpenESM 0057, valid consecutive answered forms.',
        'Reconstruct UTC submission order. Predict the next interaction with and without activity, relationship and help categories. Draw held-participant means 2,000 times.',
        {'Context gain':(v.mean(),interval(v,u[3:]),len(v))},
        {'Eligible':len(y),'Respondents':len(v),'Next interaction':int(y.sum()),'Excluded':int(flag.sum()-len(y))})

def complete(k,full):
    cols=list(g.CUES);items=list(g.ITEMS)
    if k=='0057' and full:
        cols.insert(1,'comfort')
        items.insert(4,'int_excluded');items.append('int_lonely')
    f=reports(k,cols+items)
    n=len(f)
    f=f.dropna(subset=cols+items)
    f=f[f.groupby('id').id.transform('size')>=6]
    return f[cols].to_numpy(int)-1,f[items].to_numpy(int)-1,np.unique(f.id,return_inverse=True)[1],n

def ranks(u):
    k='0056' if u.endswith('transfer') else '0057'
    x,y,p,n=complete(k,True)
    split=gen(u[3:]).permutation(p.max()+1)[p]%5
    gain=np.zeros(len(y))
    for j in range(5):
        test=split==j
        mx=x[~test].mean(0);my=y[~test].mean(0)
        a=x[~test]-mx
        co=np.linalg.lstsq(np.vstack([a,np.sqrt(10)*np.eye(a.shape[1])]),
            np.vstack([y[~test]-my,np.zeros((a.shape[1],y.shape[1]))]),rcond=None)[0]
        basis=np.linalg.eigh(co.T@(a.T@a)@co)[1][:,::-1]
        for r,sgn in [(2,1),(3,-1)]:
            z=basis[:,:r]
            err=y[test]-my-(x[test]-mx)@co@z@z.T
            gain[test]+=sgn*np.mean(err**2,1)
    v=g.average(gain,p)
    return compare(u,'OpenESM '+k+' with six complete forms per person or more.',
        'Use an augmented least squares ridge fit with training-only eigendirections. Score rank two less rank three within person and resample held-person means.',
        {'Third direction gain':(v.mean(),interval(v,u[3:]),len(v))},
        {'Respondents':len(v),'Complete interactions':len(x),'Anonymous targets':y.shape[1]})

def conditional(x,y,p):
    wt=1/np.bincount(p)[p]
    mass=np.eye(6)[y]*wt[:,None,None]
    avg=(mass.sum(0)+1/6)/(len(np.unique(p))+1)
    group=[]
    for col in x.T:
        z=np.zeros((6,12,6))
        np.add.at(z,col,mass)
        group.append((z+10*avg)/(10+z.sum(2,keepdims=True)))
    return avg,np.stack(group)

def common(u):
    stats={};counts={}
    for k in ('0057','0056'):
        x,y,p,n=complete(k,False)
        count=int(p.max()+1)
        counts.update({k+' retained people':count,k+' retained reports':len(y),k+' other interactions':n-len(y)})
        if k=='0057':frozen=conditional(x,y,p)
        fold=gen('common-'+k).permutation(count)[p]%5
        losses=np.zeros((5,len(y)))
        for j in range(5):
            t=fold==j
            local=conditional(x[~t],y[~t],p[~t])
            def pred(tables):return tables[1][np.arange(5)[:,None],x[t].T].mean(0)
            raw0=pred(frozen)
            adjust=raw0*local[0]/frozen[0]
            for l,q in enumerate([local[0],pred(local),frozen[0],raw0,adjust/adjust.sum(-1,keepdims=True)]):
                arr=np.broadcast_to(q,(t.sum(),12,6))
                losses[l,t]=-np.log(arr[np.arange(t.sum())[:,None],np.arange(12),y[t]]).mean(1)
        vals=np.stack([g.average(v,p) for v in losses])
        stats[k+' local context gain']=vals[0]-vals[1]
    stats.update({'Frozen context gain':vals[2]-vals[3],'Recalibration gain':vals[3]-vals[4],'Local advantage over frozen':vals[3]-vals[1]})
    return compare(u,'OpenESM common item panels.',
        'Fit person-weighted smoothing tables on 0057 before opening 0056. Use five held-person folds for target adjustment and resample people.',
        {name:(z.mean(),interval(z,(u[3:],name)),len(z)) for name,z in stats.items()},counts)

def crossover(u):
    key=u[-4:]
    ys=['int_angry','int_sad','int_proud','int_relaxed']
    pairs=[('Adverse',g.CUES[1::3],g.CUES[2:4])]
    if key=='0057':pairs.append(('Positive',[g.CUES[0]],['comfort']))
    f=reports(key,g.CUES+ys+['int_pleasure']+(['comfort'] if key=='0057' else []))
    counts={'All interactions':len(f)}
    est={}
    for name,a,b in pairs:
        s=f.dropna(subset=a+b+ys+['int_pleasure']).copy()
        counts[name+' complete']=len(s)
        left=s[a].max(axis=1);right=s[b].max(axis=1)
        keep=(left>3)^(right>3)
        t=s[keep].copy()
        t['positive']=left[keep]>3
        t['level']=np.maximum(left[keep],right[keep])
        for condition in (0,1):
            tag=name+(' pleasure matched' if condition else ' exposure matched')
            t['bin']=np.minimum(9,t.int_pleasure//10)*condition
            both=[]
            for flag in (False,True):
                parts=t.loc[t.positive==flag].groupby(['id','level','bin'])[ys]
                z=parts.mean()
                z['n']=parts.size()
                both.append(z)
            joined=both[0].index.intersection(both[1].index).sort_values()
            z0,z1=[a.loc[joined] for a in both]
            mass=np.minimum(z0.n,z1.n)
            weighted=(z1[ys]-z0[ys]).mul(mass,axis=0).groupby(level=0).sum()
            panel=weighted.div(mass.groupby(level=0).sum(),axis=0).to_numpy()
            n=len(panel)
            counts[tag+' contributors']=n
            counts[tag+' weight per side']=int(mass.sum())
            counts[tag+' unmatched mass']=len(s)-int(2*mass.sum())
            if n<20:continue
            center=panel.mean(0)
            boot=panel[gen('joint',(u[3:],tag)).integers(0,n,(2000,n))].mean(1)
            radius=np.quantile(np.max(np.abs(boot-center),axis=1),.95)
            for item,m in zip(ys,center):
                est[tag+' '+item[4:]]=(m,[m-radius,m+radius],n)
    return compare(u,'OpenESM '+key+' matched within respondent.',
        'Intersect opposite-side cells by participant and maximum cue rating, with and without pleasure bins. Weight by overlap. Use the joint maximum error of 2,000 person draws.',est,counts)

def fixture(u):
    g.fixture(u)
    x=np.full((48,5),2,int)
    y=np.full((48,12),3,int)
    base,z=conditional(x,y,np.repeat(np.arange(12),4))
    check(np.isclose(z[0,1],base).all() and z[0,2,0,3]>base[0,3],'Known context')
    return dict(conditional=True,uniform=True)

def run(u,d):
    if u.endswith('-acts'):return acts(u)
    if u.endswith('-common'):return common(u)
    if 'crossover' in u:return crossover(u)
    check(u.endswith(('-transfer','-discover')),'Scope')
    return ranks(u)
