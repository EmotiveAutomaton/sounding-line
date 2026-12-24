"""Independent LD and LE reconstructions and two-position adjustment.
DESIGN CHECK (2026-12-23)
Lessons read: LESSONS sections 2 to 5 and CONTROLS sections 1 and 6.
Gates, null/alternative/direction: under both the null and the alternative,
require valid clocks, keys, sources and independent groups. Leakage biases gain in the positive
direction, while broken links can cause a false negative. Refuse both before interpretation.
Verdict bands per arm, exhaustive: refuse an invalid execution, hold an
unqualified or unsafe contrast, otherwise release only the declared scope.
"""
from collections import defaultdict
from pathlib import Path
import math
import numpy as np
import pandas as pd
from runners.stage14.common import read,filehash
from . import week17_addendum_io as io
from .week15 import require,digest

w=io.w


def inputs(u):
    if u=='W17-'+w.HOLM:
        io.nulls()
        return [Path(io.__file__),io.NOTE,*[w.completed(k)/'RESULT.json' for k in w.CALS]]
    return io.inputs(u)


def standard(x):
    a=np.asarray(x,float)
    return (a-np.nanmean(a))/np.nanstd(a)


def scale(x,names):
    return np.mean([standard(x[k]) for k in names.split()],axis=0)


def rank(x):
    return np.searchsorted(np.unique(x),x)


def moments(keys,values,cols,seed):
    # Independently aggregate whole people and use multiplicity weights.
    unique,idx=np.unique(keys,return_inverse=True)
    n=len(unique)
    X=np.column_stack([values,np.ones(len(keys))])
    table=np.zeros((n,X.shape[1]))
    np.add.at(table,idx,X)
    pos=table.sum(axis=0)
    point=pos[:-1]/pos[-1]
    rng=np.random.default_rng(seed)
    samples=[]
    for _ in range(40):
        ids=rng.integers(n,size=(50,n))
        weights=np.array([np.bincount(t,minlength=n) for t in ids])
        sums=weights@table
        samples.append(sums[:,:-1]/sums[:,[-1]])
    boot=np.sort(np.vstack(samples),axis=0)
    bounds=[boot[j]*(1-f)+boot[j+1]*f for j,f in [(49,.975),(1949,.025)]]
    return {k:list(map(float,v)) for k,v in zip(cols,np.stack([point,*bounds]).T)}


def imbalance(x,y):
    out=[]
    for a,b in zip(x.T,y.T):
        d=math.sqrt(((a-a.mean())@(a-a.mean())/len(a)+(b-b.mean())@(b-b.mean())/len(b))/2)
        out.append(float((a.mean()-b.mean())/d) if d else 0. if a.mean()==b.mean() else None)
    return out


def frame3(s,x):
    if s in ('0056','0057'):
        g=rank(x.id)
        outcomes=dict(agency=scale(x,'beh_leadership int_success beh_selfesteem'),
                      push=scale(x,'beh_criticism beh_unfriendly'),withdrawal=scale(x,'beh_reserved beh_uninvolved'))
        if s=='0057':
            outcomes.update(giving=x['beh_help'])
        diff=(x.status_criticised-x.status_ignored)+(x.status_upstaged-x.status_sidelined)
        tab=pd.DataFrame(dict(g=g,p=g,v=x.int_pleasure,a=x.int_activity,cost=x.communication,side=diff,**outcomes))
        return tab.loc[x.interaction.eq(1)],len(set(g))
    if s=='couples':
        roster=list(zip(x.couple,x.id))
        people={k:i for i,k in enumerate(sorted(set(roster)))}
        tab=pd.DataFrame(dict(g=rank(x.couple),p=[people[k] for k in roster],v=x.MoNA,a=x.nerv,cost=x.prevC,
                         side=x.down-x.angr,disclosure=x.speak,listening=x.listen))
        return tab.loc[x.hassle_a.eq(1)],len(set(x.couple))
    if s=='0073':
        g=rank(x.id)
        control=-x[['out_of_control','behavior_control_difficulty','emotions_out_of_control']].mean(axis=1,skipna=False)
        tab=pd.DataFrame(dict(g=g,p=g,v=x.affect_grid_x,a=x.affect_grid_y,cost=x.task_difficulty,control=control,
            side=x.ashamed_emotion.eq(x.ashamed_emotion.min()).astype(int)*2-1,call=x.impulse_contact_emotion_regulation,
            contact=x.seek_contact_affect,solitary=x.impulse_self_regulation))
        return tab.loc[x.negative_event.gt(x.negative_event.min())&x.ashamed_emotion.notna()],len(set(g))
    if s=='crowd':
        g=rank(x.prolific_id)
        tab=pd.DataFrame(dict(g=g,p=g,v=x.unpleasantness,a=x.urgency,cost=x.effort,
                              side=x.emotion.map({'anger':1,'sadness':-1}),
                              control_gap=x.self_control-x.chance_control,avoidance=x.not_consider))
        return tab,len(set(g))
    keys=['ID','COUNTRY','SUBJ']
    valid=x.groupby(keys)['ID'].transform('size').eq(1)
    dat=x[valid].reset_index(drop=True)
    rows=[]
    for m in (3,4):
        vals=dat[[f'{k}{m}_1' for k in ['PLEA','INTS','ERGO','COPE','MOVE','EXP10']]+[f'TROPHO_{m}',f'VERBAL_{m}']].values
        for g,row in enumerate(vals):
            if np.isfinite(row).all() and np.array_equal(np.floor(row),row):
                v,a,c,cope,d,aggression,t,speech=row
                rows.append([g,g,v,a,c,t,7-2*m,int(cope==5)-int(cope==1),int(d==1 and aggression==1),int(d==-1 and speech==0)])
    return pd.DataFrame(rows,columns='g p v a cost other side control_gap push withdrawal'.split()),len(dat)


def run3(s,x):
    z,N=frame3(s,x)
    f=z.loc[z.side.ne(0)].dropna().reset_index(drop=True)
    cuts={}
    if len(f) and s not in ('isear','crowd'):
        for col in ['v','a']+(['cost'] if s=='couples' else []):
            n=3 if col=='cost' else 10
            cuts[col]=np.quantile(f[col],np.arange(1,n)/n).tolist()
    import bisect
    pool=defaultdict(lambda:[[],[]])
    for r in f.itertuples():
        key=[]
        for col in list(f.columns)[1:f.columns.get_loc('side')]:
            item=getattr(r,col)
            key.append(bisect.bisect_left(cuts[col],item) if col in cuts else item)
        pool[tuple(key)][int(r.side>0)].append(r.Index)
    paired=[pair for key in sorted(pool) for pair in zip(pool[key][1],pool[key][0])]
    row=dict(source=s,status='unsupported')
    if not paired:
        return [row]
    i,j=np.asarray(paired).T
    people=f.g.values
    if not io.floor(row,people[i],N):
        return [row]
    cols=list(f.columns[f.columns.get_loc('side')+1:])
    row.update(status='descriptive',pairs=len(paired),signature=digest(sorted(paired)),
               balance=imbalance(f.loc[i,['v','a']].values.astype(float),f.loc[j,['v','a']].values.astype(float)))
    row['left']=moments(people[i],f.loc[i,cols].values,cols,1730)
    row['right']=moments(people[j],f.loc[j,cols].values,cols,1730)
    return [row]

def frame4(s,x):
    # Independent array path. Form edges from a key multimap, never compressed complete rows.
    g=rank(x.id)
    day=x.day.to_numpy()
    if s=='neubauer':
        stamp=day
    else:
        col={'0057':'created_esm','0075':'date','0063':'datetime'}[s]
        stamp=pd.to_datetime(x[col],utc=True,errors='coerce',format='mixed')
    slot=stamp if s=='0057' else x.beep.to_numpy() if s=='0063' else day
    table=defaultdict(list)
    hourly=s in ['0057','0063']
    for i in range(len(x)):
        if pd.notna(slot[i]):
            table[g[i],day[i] if hourly else 0,slot[i]].append(i)
    origins=[]
    keys=sorted(table)
    for key,nxt in zip(keys,keys[1:]):
        if key[:2]!=nxt[:2] or (s!='0057' and key[2]+1!=nxt[2]):
            continue
        if len(table[key])==len(table[nxt])==1:
            i=table[key][0]
            j=table[nxt][0]
            if stamp[i]<stamp[j]:
                origins.append((i,j))
    t,u=np.array(origins,dtype=int).reshape(-1,2).T
    minutes=None
    if s=='0057':
        minutes=(stamp.iloc[u].reset_index(drop=True)-stamp.iloc[t].reset_index(drop=True)).dt.total_seconds().values/60
        data=[x.status_respected,x.comfort,(x.status_upstaged+x.status_criticised)*.5,
              (x.status_sidelined+x.status_ignored)*.5,x.int_pleasure,x.int_activity,x.beh_leadership,x.communication]
    elif s=='0075':
        idx={key:n for n,key in enumerate(sorted(set(x.day_type.dropna())))}
        data=[x['needs_'+k+'_'+ending] for ending in ('satisfied','frustrated') for k in ('competence','relatedness')]
        data.extend([x.affective_valence,x.sleep_quality,x.needs_autonomy_satisfied-x.needs_autonomy_frustrated,
                     x.day_type.map(idx)])
    elif s=='0063':
        data=[x.good_at_this,(x.part_of_company+x.appreciated)*.5,x.doubt,x.misunderstood,
              (x.happy+x.satisfied-x.down)/3,x.energetic-x.tired,x.chose_doing-x.feels_like_obligation,x.feels_like_obligation]
    else:
        pa,na=[sum(x[k+str(i)] for i in range(1,6))/5 for k in ('pa','na')]
        a,b,c,d,e,f=[sum(x[k+'_'+str(i)+'_dd'] for i in [1,2,3])/3
                      for k in ['com_sat','rel_sat','com_dis','rel_dis','aut_sat','aut_dis']]
        data=[a,b,c,d,pa-na,pa+na,e-f,np.zeros(len(x))]
    X=np.array([standard(col) if j in (0,1,4,5,6) or (s=='0063' and j==7) else np.asarray(col)
                for j,col in enumerate(data)],float).T
    return g,t,u,minutes,X


def separate(arm,g,X):
    pool=set(np.flatnonzero(arm==2).tolist())
    result=[]
    for j in np.flatnonzero(arm==1):
        if not pool:
            break
        candidates=np.array(sorted(pool))
        distances=abs(X[candidates]-X[j]).max(1)
        distances[g[candidates]==g[j]]=np.inf
        i=distances.argmin()
        if distances[i]<=.1:
            v=int(candidates[i])
            pool.remove(v)
            result.append([int(j),v])
    return np.asarray(result,int).reshape(-1,2).T


def run4(s,x):
    if s=='0076':
        keep=x.problem_progress.notna()&x.productive.notna()&x.interaction_pleasant.notna()
        require(not keep.any(),'Review 0076')
        return [dict(source=s,status='disjoint modules')]
    g,t,u,elapsed,Y=frame4(s,x)
    count=len(set(g))
    out=[]
    for r in [0,1]:
        q=2+r
        select=np.isfinite(Y[:,[0,1,4,5,6,7]]).all(1)&(Y[:,q]>=np.nanpercentile(Y[:,q],75))
        avail=select[t]&np.isfinite(Y[u][:,[0,1,4,q]]).all(1)
        i,j=t[avail],u[avail]
        row=dict(source=s,role=r,arm='origins',status='unsupported')
        if io.floor(row,g[select],count):
            row.update(status='coverage',n=int(sum(select)),unlinked=int(sum(select))-len(i))
        out.append(row)
        a=Y[j,r]-Y[i,r]
        b=Y[j,1-r]-Y[i,1-r]
        arm=np.zeros(len(i),int)
        arm[(abs(a)<.25)&(abs(b)<.25)]=3
        arm[(a>=.75)&(abs(b)<.25)]=1
        arm[(b>=.75)&(abs(a)<.25)]=2
        gain=np.sqrt(a*a+b*b)
        X=np.column_stack([gain,Y[i,4:]])
        values=np.column_stack([Y[j,4],Y[j,q],gain])
        labels=['pleasantness','persistence','magnitude']
        if elapsed is not None:
            labels.append('minutes')
            values=np.c_[values,elapsed[avail]]
        for code in (1,2,3):
            ids=np.flatnonzero(arm==code)
            row=dict(source=s,role=r,arm=str(code),status='unsupported')
            if io.floor(row,g[i[ids]],count):
                row.update(status='descriptive',n=len(ids),values=moments(g[i[ids]],values[ids],labels,1740+r),
                           signature=digest(i[ids].tolist()))
            out.append(row)
        one,two=separate(arm,g[i],X)
        row=dict(source=s,role=r,arm='paired',status='unsupported')
        oth=sorted(set(g[i[two]].tolist()))
        if len(oth)>=11 and count-len(oth) not in range(1,11) and io.floor(row,g[i[one]],count):
            row.update(status='balance',n=len(one),other=oth,signature=digest(np.column_stack([one,two]).tolist()),
                       difference=float((gain[two]-gain[one]).mean()),balance=imbalance(X[two],X[one]))
        out.append(row)
    return out

def compare(a,b,key='record'):
    if isinstance(a,dict):
        require(set(a)==set(b),'Fields differ at '+key)
        for k in a:
            compare(a[k],b[k],key+'/'+k)
    elif isinstance(a,list):
        require(len(a)==len(b),'Length mismatch '+key)
        for i,(v,z) in enumerate(zip(a,b)):
            compare(v,z,key+'/'+str(i))
    elif isinstance(a,float):
        require(isinstance(b,(float,int)) and math.isclose(a,b,rel_tol=1e-8,abs_tol=1e-8),'Estimate mismatch '+key)
    else:
        require(a==b,'Rebuild differs at '+key)


def holm(ps):
    require(len(ps)==2 and all(0<=p<=1 for p in ps),'Supplemental denominator')
    order=np.argsort(ps,kind='stable')
    out=[None,None]
    prev=0
    for i,pos in enumerate(order):
        prev=max(prev,min(1.,ps[pos]*(2-i)))
        out[pos]=prev
    return out


def adjudicate():
    io.nulls()
    rows=[]
    for k in w.LEADS:
        x,y=[read(w.completed(code)/'RESULT.json') for code in [k,'CHECK17-'+k]]
        require(x['held'] and y['held'] and x['primary'] is None and y['primary'] is None,'Unreviewed primary')
        compare(x['rows'],y['rows'],k)
        rows.append(dict(lead=k,rows=len(x['rows']),verified=True,primary=None,adjustment_input=1.))
    adjusted=holm([z['adjustment_input'] for z in rows])
    require(adjusted==[1.,1.] and len(w.base.LEADS)==6,'Family changed')
    for v,t in zip(rows,adjusted):
        v.update(adjusted_placeholder=t)
    return rows


def fixture(u):
    g=np.repeat(np.arange(12),2)
    vals=moments(g,np.arange(24)[:,None],['test'],4)['test']
    require(vals[0]==11.5 and vals[1]<11.5<vals[2],'Independent means')
    require(holm([.04,.015])==[.04,.03] and holm([.02,.02])==[.04,.04],'Holm order')
    ii,jj=separate(np.array([1,1,2,2]),np.arange(4),np.array([0.,1.,.09,1.11])[:,None])
    require(ii.tolist()==[0] and jj.tolist()==[2],'Caliper')
    return dict(draws=2000,holm=2,independent=True)


def assemble(u,d,token,replay=False):
    if u=='W17-'+w.HOLM:
        rows=io.freeze_result(u,d,token,replay,'two',adjudicate)
        return dict(unit=u,rows=rows,sample=2,held=True,limit='Placeholder probabilities retain positions only.')
    return io.execute(u,d,token,replay,run3 if u.endswith('3') else run4)
