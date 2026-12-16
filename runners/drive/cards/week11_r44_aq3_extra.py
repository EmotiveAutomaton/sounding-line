"""Equal happiness, with both neighbors and then equal sadness plus stress.

DESIGN CHECK (2026-12-16)
Lessons read: LESSONS §§2–5, L73, L132 and CONTROLS §1.
Gates, null/alternative/direction: under the null, equal totals do not
systematically change the lead and the expected contrast is zero. Under the
alternative unequal totals can drive the lead, so the paired change may
lie outside its band. Reversing the neighbors must reverse the estimate.
A false positive would result if a narrow band were treated as evidence
despite missing draws. The control must not permit that. Failure direction:
moving current activities or times would destroy the schedule control.
Use one row permutation per person shared by both directions and all kinds.
Verdict bands per arm, exhaustive: strict tails are outside, ties and the
central band are inside. Fewer than 20 people or a missing shuffle mean
no interpretable band.
"""
from pathlib import Path
import numpy as np
from runners.stage14.common import filehash,atomic
from . import week11_r44_aq3 as parent
from .week11_r44_aq3 import bind,KINDS,DIRECTIONS,LIMIT
from .week11_r44_common import design_for,summary,result,gear

FORMS=('Shared','Balanced')


def design(unit):
    if unit!='U31-AQ3-extra-balance':raise ValueError(unit)
    note=gear.AUTHORITY.with_name('AQ_FOLLOWUPS_2026-12-16.md')
    pins=bind.sources()
    for p in (note,Path(parent.__file__)):pins[p]=filehash(p)
    return design_for('Time-use diary, common neighbors and exact equal totals',
                      ['U31-AQ3-next','U28-AQ2-other'],pins,cap=1200,peak=5)


def paired(data,y):
    p,ix,_,_,out=data
    i,j=bind.matches(y,ix)
    usable=np.isfinite(out[0][:,0])&np.isfinite(out[1][:,0])
    valid=usable[i]&usable[j]
    i,j=i[valid],j[valid]
    ties=y[i,1:3].sum(axis=1)==y[j,1:3].sum(axis=1)
    forms={}
    for key,a,b in [('Shared',i,j),('Balanced',i[ties],j[ties])]:
        n=len(a)
        ct=len(np.unique(p[a]))
        sides=[]
        for z in out:
            if n:
                s,t=z[a].mean(axis=0),z[b].mean(axis=0)
                if not np.isfinite([s,t]).all():raise ValueError('Missing outcome in matched set')
            sides.append({k:dict(people=ct,pairs=n,sadder=s[idx],stressed=t[idx],estimate=s[idx]-t[idx])
                          if n else dict(people=0,pairs=0,estimate=None) for idx,k in enumerate(KINDS)})
        forms[key]=sides
    return forms


def numbers(points,form,k):
    x,y=[z[k]['estimate'] for z in points[form]]
    if x is None or y is None:return None
    return np.array([x,y,x-y])


def mark(row,bank,ct,n):
    if len(bank)==n and ct>=20 and row.get('estimate') is not None:
        lo,hi=np.quantile(bank,[.025,.975])
        row.update(lo=lo,hi=hi,reading=parent.relation(row['estimate'],lo,hi))
    else:row['reading']='not estimable'


def compare(data,y,n,progress=None):
    points=paired(data,y)
    bank={form:{k:[] for k in KINDS} for form in (*FORMS,'change')}
    rng=np.random.default_rng(0)
    for d in range(n):
        index=parent.within_shuffle(data[0],rng)
        if not np.array_equal(data[0][index],data[0]):raise ValueError('Person changed')
        draw=paired(data,y[index])
        for k in KINDS:
            a,b=[numbers(draw,form,k) for form in FORMS]
            if a is not None:bank['Shared'][k].append(a)
            if b is not None:
                bank['Balanced'][k].append(b)
                bank['change'][k].append(b[2]-a[2])
        if progress and (d+1)%10==0:progress(d+1)
    forms={}
    for form in FORMS:
        cells={}
        for k in KINDS:
            forward,mirror=[z[k] for z in points[form]]
            v=numbers(points,form,k)
            draws=bank[form][k]
            cell=dict(forward=forward,mirror=mirror,completed=len(draws),difference=dict(estimate=v[2] if v is not None else None))
            for t,name in enumerate(DIRECTIONS):mark(cell[name],[z[t] for z in draws],forward['people'],n)
            cells[k]=cell
        forms[form]=dict(cells=cells,shuffles=n,changed_rank={},void={})
    change={}
    for k in KINDS:
        a,b=[numbers(points,form,k) for form in FORMS]
        d=bank['change'][k]
        row=dict(estimate=b[2]-a[2] if b is not None else None,completed=len(d))
        mark(row,d,points['Balanced'][0][k]['people'],n)
        change[k]=row
    return forms,change


def fixture():
    # Equal totals in one pair, unequal in a second, missing before in a third.
    ids=np.repeat(np.arange(90),2)
    y=np.tile([[4,4,1,0,2,0],[4,1,4,2,0,1]],(90,1)).astype(float)
    y[60:120:2,1]=5
    after=np.tile([[1.,0.,1.,0.,1.],[0.,1.,0.,1.,0.]],(90,1))
    before=1-after
    after[60:120]=before[60:120]
    before[120::2,0]=np.nan
    data=(ids,bind.within(ids),None,None,[after,before])
    pt=paired(data,y)
    assert pt['Shared'][0]['company']['people']==60 and pt['Balanced'][1]['company']['pairs']==30
    assert np.allclose(numbers(pt,'Shared','company'),[0,-1,1])
    assert np.allclose(numbers(pt,'Balanced','company'),[1,-1,2])
    for left,right in zip(pt['Shared'],parent.raw(data,y,both=True)):
        for k in KINDS:assert np.isclose(left[k]['estimate'],right[k]['estimate'])
    forms,change=compare(data,y,30)
    assert change['company']['estimate']==1 and change['company']['completed']==30
    assert change['alone']['estimate']==-1
    switched=(ids,data[1],None,None,[before,after])
    _,reverse=compare(switched,y,30)
    assert np.isclose(change['company']['hi'],-reverse['company']['lo'])
    for n,ct in [(10,19),(11,20)]:
        test=dict(estimate=0)
        mark(test,[0]*10,ct,n)
        assert test['reading']=='not estimable'
    return dict(equal_total=True,no_missing_neighbor=True,paired_difference=True,reverse=True,threshold=True)


def run(unit,directory,mode):
    x=bind.load_frame()
    if bind.bind(x)!=result(parent.BIND)['cells']:raise ValueError('Mismatched binding')
    data,y,_=parent.setup(x)
    forms,change=compare(data,y,1000,lambda i:atomic(directory/'METER.json',dict(draw=i)))
    for ref,key in zip(parent.raw(data,y,both=True),DIRECTIONS):
        for k in KINDS:
            actual=forms['Shared']['cells'][k][key]
            if actual['people']!=ref[k]['people'] or actual['pairs']!=ref[k]['pairs']:raise ValueError('Different matched sets')
            if ref[k]['pairs'] and not np.isclose(actual['estimate'],ref[k]['estimate']):raise ValueError('Different contrast')
    summary(directory,unit,forms=forms,change=change,decision='descriptive',limit=LIMIT+
            ' Equal sums assign the same weight to sadness and stress and need not mean equally bad experiences.')
