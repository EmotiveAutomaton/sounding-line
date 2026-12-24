"""Independent raw row walk, projection and resampling of the fallback diary comparisons.
DESIGN CHECK (2026-12-23)
Lessons read: LESSONS sections 2 to 5 and CONTROLS sections 1 and 6.
Gates, null/alternative/direction: under both the null and the alternative,
require valid clocks, keys, sources and independent groups. Leakage biases gain in the positive
direction, while broken links can cause a false negative. Refuse both before interpretation.
Verdict bands per arm, exhaustive: refuse an invalid execution, hold an
unqualified or unsafe contrast, otherwise release only the declared scope.

"""
from collections import defaultdict
import csv
import numpy as np
import pandas as pd
import pyreadstat
from scipy.linalg import pinv
from . import week17_nonfung_map as m
from .week15 import digest,require
from runners.stage14.common import freeze,read


def inputs(u):
    return m.inputs(u)


def records():
    output={}
    for k,path in m.key.inventory().items():
        if k=='couple':
            data,_=pyreadstat.read_sav(str(path),usecols=m.COLUMNS[k],output_format='dict')
            rows=[dict(zip(data,v)) for v in zip(*data.values())]
            for obj in rows:
                obj['couple']=str(obj['couple'])
                obj['id']=str(obj['id'])
        else:
            rows=[]
            with path.open(encoding='utf-8-sig',newline='') as f:
                for line in csv.DictReader(f,delimiter='\t'):
                    obj={}
                    for field in m.COLUMNS[k]:
                        v=line[field]
                        if field in ('id','had_stress'):
                            obj[field]=v
                        elif field in ('date','created_esm'):
                            obj[field]=pd.to_datetime(v,utc=True)
                        else:
                            obj[field]=float(v) if v not in ('','NA','NaN','N/A','NULL') else np.nan
                    rows.append(obj)
        output[k]=rows
    return output


def window(k,rows):
    people=defaultdict(list)
    field=dict(day='day',need='day',prompt='created_esm',couple='trial')[k]
    for pos,row in enumerate(rows):
        people[row['id']].append((row[field],pos))
    for person,events in people.items():
        events.sort()
        for j,((t,i),(u,l)) in enumerate(zip(events,events[1:])):
            a,z=rows[i],rows[l]
            if k=='prompt':
                if a['day']!=z['day'] or t>=u or (j>0 and events[j-1][0]==t) or (
                     j+2<len(events) and events[j+2][0]==u):
                    continue
                dt=(u-t).total_seconds()/3600
            else:
                require(t<u,'Duplicate occasion')
                if u!=t+1:
                    continue
                dt=1 if k!='day' else (z['date']-a['date']).total_seconds()/3600
                require(dt>0,'Invalid link')
            cluster=a.get('couple',person)
            require(z.get('couple',person)==cluster,'Cluster mismatch')
            yield cluster,person,i,l,dt,a,z


def collect(k,rows):
    labels={'prompt':['contest','task','respect'],'day':['rel-event','game-event','com-event',
        'rel-severity','game-severity','com-severity'],'need':['rel-mood','com-mood'],'couple':['MOclose','speak']}
    tables={tag:[] for tag in labels[k]}
    def avg(row,*fields):
        return sum(row[t] for t in fields)/len(fields)
    def push(label,values):
        if np.isfinite(values).all():
            tables[label].append(((group,who,i,j),values))
    for group,who,i,j,time,a,b in window(k,rows):
        if k=='prompt':
            st=avg(a,'status_criticised','status_upstaged')
            be=avg(a,'int_lonely','int_excluded','status_ignored')
            if a['interaction']==1 and b['interaction']==2 and b['type_activity'] in (1,2):
                push('contest',[st-be,b['occup_angry']-b['occup_sad'],a['int_pleasure'],7-a['int_relaxed'],
                                time,a['int_angry']-a['int_sad'],st+be])
            elif a['interaction']==2 and a['type_activity'] in (1,2) and b['interaction']==1:
                approach=avg(b,'int_angry','beh_criticism','beh_unfriendly')
                withdraw=avg(b,'int_sad','beh_reserved','beh_help')
                push('task',[7-a['occup_success'],approach-withdraw,a['occup_pleasure'],7-a['occup_relaxed'],
                         time,a['occup_angry']-a['occup_sad']])
            elif a['interaction']==1 and b['interaction']==1 and st>1:
                push('respect',[b['comfort']-b['status_respected'],b['int_angry'],a['int_pleasure'],
                    7-a['int_relaxed'],time,a['int_angry'],st,b['status_respected']+b['comfort']])
        elif k=='couple':
            if a['hassle_a']==1:
                for tag in tables:
                    push(tag,[a['angr']-a['down'],b[tag],a['MoNA'],a['nerv'],time,a['MOclose']])
        else:
            if k=='day':
                mood=a['affective_valence']
                yes={'Yes':1.,'No':0.}.get(a['had_stress'],np.nan)
                reported=[a[f] for f in m.STRESS if np.isfinite(a[f])]
                axes={'event':yes,'severity':sum(reported)/len(reported) if yes==1 and reported else np.nan}
                def rating(row,need,level):
                    key={'com':'competence','rel':'relatedness'}[need]
                    item={'sat':'satisfied','dis':'frustrated'}[level]
                    return row['needs_'+key+'_'+item]
            else:
                mood=avg(a,'pa1','pa2','pa3','pa4','pa5')-avg(a,'na1','na2','na3','na4','na5')
                axes={'mood':0}
                def rating(row,need,level):
                    return avg(row,*[f'{need}_{level}_{v}_dd' for v in (1,2,3)])
            for test,axis in axes.items():
                for target,other in [('rel','com'),('com','rel')]:
                    outcome=rating(b,target,'dis')
                    now=rating(b,target,'sat')
                    pre=[time,rating(a,target,'dis'),rating(a,other,'dis')]
                    windfalls={target:rating(b,other,'sat')}
                    if target=='rel' and k=='day':
                        windfalls['game']=b['gaming_progress']
                    for name,off in windfalls.items():
                        push(name+'-'+test,[off-now,outcome,mood,axis,*pre,off+now])
    return {k:sorted(v) for k,v in tables.items()}


def coefficient(cases,index,axis):
    exposures=defaultdict(set)
    for (_,who,i,j),measure in cases:
        exposures[who].add(measure[0])
    kept=[(ids,z) for ids,z in cases if len(exposures[ids[1]])>1]
    if len({t[0][0] for t in kept})<11:
        return None
    labels,raw=zip(*kept)
    group=np.array([index[v[0]] for v in labels])
    fold=np.mod(group,5)
    if len(set(fold))<5:
        return None
    people=defaultdict(list)
    for pos,row in enumerate(labels):
        people[row[1]].append(pos)
    z=np.asarray(raw,dtype=float)
    out=np.empty((len(group),2))
    for held in range(5):
        train=fold!=held
        means=z[train].mean(axis=0)
        sd=z[train].std(axis=0).clip(min=1e-10)
        obs=((z-means)/sd).T
        def basis(v):
            return [v,v**2,v**3,np.clip(v,0,None)**3]
        left=basis(obs[2])
        cols=[*obs[:2],*obs[4:],*left]
        if axis:
            right=basis(obs[3])
            cols+=right+[i*j for i in left for j in right]
        mat=np.column_stack(cols)
        for ids in people.values():
            mat[ids]-=mat[ids].mean(axis=0)
        pred=pinv(mat[train,2:],rtol=1e-9)@mat[train,:2]
        out[~train]=mat[~train,:2]-mat[~train,2:]@pred
    ab=np.zeros((len(index),2))
    np.add.at(ab,group,out[:,[0]]*out[:,[1,0]])
    if (ab[:,1]>1.e-9).sum()<11:
        return None
    sig=digest([[int(row[2]),int(row[3])] for row in labels])
    return ab,[len(people),len(set(group)),len(labels),sig]


def trial(data):
    lines=[]
    for k in m.COLUMNS:
        sets=collect(k,data[k])
        unique=sorted({ids[0] for tab in sets.values() for ids,measures in tab})
        positions={s:j for j,s in enumerate(unique)}
        for name,cases in sets.items():
            for axis in range(1 if k=='need' else 2):
                cell=dict(key=[k,name,axis],status='unsupported')
                lines.append(cell)
                coef=coefficient(cases,positions,axis)
                if coef is None:
                    continue
                ab,proof=coef
                rng=np.random.default_rng(m.SEED[k])
                sums=[]
                for j in range(20):
                    ids=rng.integers(len(ab),size=(100,len(ab)))
                    sums.append(ab[ids].sum(1))
                numerator,denominator=np.vstack(sums).T
                if denominator.min()<=1e-9:
                    continue
                sampled=numerator/denominator
                left,right=np.percentile(sampled,[2.5,97.5])
                if np.isfinite(sampled).all() and right-left>1e-9:
                    n,d=ab.sum(0)
                    cell.update(status='descriptive',estimate=float(n/d),lower=float(left),upper=float(right),
                        draws=sampled.tolist(),fold=digest(unique),support=proof)
    return lines


def fixture(u):
    rows=trial({k:df.to_dict('records') for k,df in m.fake().items()})
    require(len(rows)==24 and rows[1]['lower']>0,'Artificial contrast')
    return dict(rows=len(rows),supported=sum(x['status']=='descriptive' for x in rows),
                keys=digest([x.get('support') for x in rows]))


def assemble(u,d,token,replay=False):
    require(u=='W17-CHECK17-NONFUNG-1' and m.gate.barrier()['NONFUNG-1']['passed'],'Calibration')
    path=d/'cell-separate.json'
    if not replay:
        rows=trial(records())
        freeze(path,dict(review=token,rows=rows,identity=digest(rows)))
    out=read(path)
    require(out['review']==token and digest(out['rows'])==out['identity'],'Invalid row record')
    rows=out['rows']
    signature=digest([[r['key'],r['status'],r.get('support'),r.get('fold')] for r in rows])
    record=dict(lead='NONFUNG-1',solver='independent',status='unsupported',people=0,groups=0,
        membership=signature,fold_hash=digest(m.SEED),requirements=False,kind='closed')
    return dict(unit=u,primary=record,sample=len(rows),rows=rows,
                limit='Independent descriptive controls. The original composite has no identifying event flag.')
