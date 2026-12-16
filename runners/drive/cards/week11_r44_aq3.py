"""AQ3. Previous and next activities, using complete within-person rating shuffles.

DESIGN CHECK (2026-12-16)
Lessons read: LESSONS §§2–5 and CONTROLS §§1,6. Gates, null/alternative/direction:
under exchangeability the observed values may fall in a central shuffle band.
Under an association either sign can fall outside it. Failure direction:
moving current activities or times would destroy the schedule control.
Use one row permutation per person shared by both directions and all kinds.
Verdict bands per arm, exhaustive: strict tails are outside, boundaries and
the interior are inside. Report incomplete bands as unavailable. These are
descriptions only. Missing companion answers cannot count as being alone.
"""
from collections import Counter
from pathlib import Path
import numpy as np
import pandas as pd
from runners.stage14.common import filehash,atomic
from . import week11_r44_aq3_bind as bind
from .week11_r44_common import check,summary,design_for,result,bundle_file,op
from .week11_r44_aq3_bind import RATINGS,KINDS,LIMIT

BIND='U31-AQ3-bind'
CONTRAST={'sad_less_stress':{'sad':1,'stress':-1}}
DIRECTIONS=('forward','mirror','difference')


def design(unit):
    if unit!='U31-AQ3-next' or not result(BIND)['cells']['bound']:
        raise ValueError('AQ3 source not bound')
    pins=bind.sources()
    path=bundle_file('ops/op_pairs.py')
    pins[path]=filehash(path)
    return design_for('Four annual time-use surveys with rated activities and their neighbors',
                      [BIND],pins,cap=7200,peak=5)


def within_shuffle(people,rng):
    # Sort rows within each person by independent continuous random keys.
    return np.lexsort((rng.random(len(people)),people))


def relation(est,lo,hi):
    return 'outside the band' if est<lo or est>hi else 'inside the band'


def held(x):
    counts=x.family.value_counts()
    reference=sorted(counts[counts==counts.max()].index)[0]
    family=x.family.where(x.family.map(counts).ge(500),'pooled')
    h=x[['company','alone']].astype(float).add_suffix('_now')
    for k in sorted(set(family)-{reference}):
        h['family_'+k]=(family==k).astype(float)
    for n in range(1,6):h['hour_'+str(4*n)]=((x.hour//4)==n).astype(float)
    return h.to_numpy(),list(h.columns),dict(reference=reference,pooled=sorted(counts[counts<500].index))


def independent(x,p,names):
    # Adjacent differences span all within-person differences. Keep the first
    # independent column in registered order. Work on the small Gram matrix.
    z=np.diff(x,axis=0)[p[1:]==p[:-1]]
    gram=z.T@z
    keep=[]
    for i in range(len(names)):
        test=keep+[i]
        if np.linalg.matrix_rank(gram[np.ix_(test,test)],tol=1e-7)==len(test):keep.append(i)
    return keep,[n for i,n in enumerate(names) if i not in keep]


def setup(x):
    p=x.person.to_numpy()
    if (np.diff(p)<0).any():raise ValueError('People are not contiguous')
    y=x[RATINGS].to_numpy(float)
    h,names,families=held(x)
    out=[x[[side+'_'+k for k in KINDS]].to_numpy(float) for side in ('after','before')]
    return (p,bind.within(p),h,RATINGS+names,out),y,families


def raw(data,y,both=False):
    p,ix,_,_,ys=data
    i,j=bind.matches(y,ix)
    ev=[]
    shared=np.ones(len(i),bool)
    if both:
        for z in ys:shared&=np.isfinite(z[i,0])&np.isfinite(z[j,0])
    for z in ys:
        ok=shared&np.isfinite(z[i,0])&np.isfinite(z[j,0])
        a,b=i[ok],j[ok]
        n=dict(pairs=len(a),people=len(np.unique(p[a])))
        ev.append({k:dict(**n,sadder=z[a,t].mean(),stressed=z[b,t].mean(),
                          estimate=(z[a,t]-z[b,t]).mean()) if len(a) else dict(**n,estimate=None)
                   for t,k in enumerate(KINDS)})
    return ev


def adjusted(data,y,operator):
    p,_,h,names,ys=data
    x=np.column_stack([y,h])
    complete=np.isfinite(x).all(axis=1)
    rows=[]
    for targets in ys:
        result={}
        for j,k in enumerate(KINDS):
            target=targets[:,j]
            mask=complete&np.isfinite(target)
            v,g=x[mask],p[mask]
            keep,dropped=independent(v,g,names)
            rec=dict(dropped=dropped,people=len(np.unique(g)),episodes=len(g),estimate=None)
            if 'sad' in dropped or 'stress' in dropped:
                rec['reason']='Contrast lost rank'
            else:
                z=operator.run(target[mask],v[:,keep],g,x_names=[names[i] for i in keep],
                               contrasts=CONTRAST,linear=True)
                rec['counts']=z['counts']
                if z['void']:rec['reason']=z['reason']
                else:
                    rec.update(estimate=z['contrast']['sad_less_stress']['est'],
                               linear=z['linear']['sad']['est']-z['linear']['stress']['est'],
                               ordered=z['contrast']['sad_less_stress'])
            result[k]=rec
        rows.append(result)
    return rows


def compare(data,y,fn,n,progress=None):
    points=fn(data,y)
    bank={k:[] for k in KINDS}
    failures=Counter()
    ranks=Counter()
    rng=np.random.default_rng(0)
    for d in range(n):
        index=within_shuffle(data[0],rng)
        if not np.array_equal(data[0][index],data[0]):raise ValueError('Person changed')
        a,b=fn(data,y[index])
        for k in KINDS:
            good=True
            for t,row in enumerate((a[k],b[k])):
                if row.get('dropped')!=points[t][k].get('dropped'):
                    ranks[k+' '+DIRECTIONS[t]+' '+','.join(row['dropped'])]+=1
                if row['estimate'] is None or not np.isfinite(row['estimate']):
                    failures[k+' '+DIRECTIONS[t]+' '+row.get('reason','undefined')]+=1
                    good=False
            if good:
                u,v=a[k]['estimate'],b[k]['estimate']
                bank[k].append([u,v,u-v])
        if progress and (d+1)%5==0:progress(d+1)
    cells={}
    for k in KINDS:
        a,b=[z[k] for z in points]
        c=dict(forward=a,mirror=b,difference={},completed=len(bank[k]))
        if a['estimate'] is not None and b['estimate'] is not None:
            c['difference']['estimate']=a['estimate']-b['estimate']
            if 'linear' in a:c['difference']['linear']=a['linear']-b['linear']
        for i,d in enumerate(DIRECTIONS):
            row=c[d]
            if n and len(bank[k])==n and row.get('estimate') is not None:
                lo,hi=np.quantile(np.asarray(bank[k])[:,i],[.025,.975])
                row.update(lo=lo,hi=hi,reading=relation(row['estimate'],lo,hi))
            else:row['reading']='not estimable'
        cells[k]=c
    return dict(cells=cells,shuffles=n,void=dict(failures),changed_rank=dict(ranks))


def fixture():
    rng=np.random.default_rng(0)
    ids=np.repeat(np.arange(850),3)
    scores=rng.integers(0,7,(len(ids),6)).astype(float)
    scores[:,0]=np.repeat(rng.integers(0,7,850),3)
    h=rng.integers(0,2,(len(ids),2)).astype(float)
    h=np.column_stack([h,h[:,0],np.ones(len(ids))])
    z=(scores[:,1]-scores[:,2]+rng.normal(size=len(ids))*3>0).astype(float)
    target=np.column_stack([z,1-z,z,1-z,z])
    data=(ids,bind.within(ids),h,RATINGS+['first','second','duplicate','constant'],[target,1-target])
    idx=within_shuffle(ids,rng)
    assert np.array_equal(ids[idx],ids) and not np.array_equal(scores[idx],scores)
    v=raw(data,scores)
    assert v[0]['company']['estimate']>0>v[1]['company']['estimate']
    operator=op('pairs')
    result=compare(data,scores,lambda d,y:adjusted(d,y,operator),3)
    c=result['cells']['company']
    assert c['completed']==3 and c['forward']['estimate']>0>c['mirror']['estimate']
    # Happiness was fixed within every invented respondent for the raw match.
    assert c['forward']['dropped']==c['mirror']['dropped']==['happy','duplicate','constant']
    assert c['completed']==3 and not result['changed_rank']
    assert np.isclose(c['difference']['estimate'],2*c['forward']['estimate'])
    assert relation(0,0,1)=='inside the band' and relation(2,0,1)=='outside the band'
    return dict(signed_direction=True,paired_shuffle=True,rank=True,boundaries=True)


def run(unit,directory,mode):
    b=result(BIND)['cells']
    if not b['bound']:raise ValueError('Closed at binding')
    frame=bind.load_frame()
    if bind.bind(frame)!=b:raise ValueError('Source support changed')
    data,y,families=setup(frame)
    operator=op('pairs')
    def progress(form):
        return lambda n:atomic(directory/'METER.json',dict(form=form,draw=n))
    forms={}
    if b['form_a']:
        forms['A']=compare(data,y,raw,1000,progress('A'))
        for k,side in zip(DIRECTIONS,['after','before']):
            if forms['A']['cells']['company'][k]['pairs']!=b[side]['matched']:raise ValueError('Matched support changed')
    forms['B']=compare(data,y,lambda d,y:adjusted(d,y,operator),200,progress('B'))
    summary(directory,unit,decision='descriptive',forms=forms,families=families,limit=LIMIT)
