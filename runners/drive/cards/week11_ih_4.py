"""Support only. The four earlier-by-later cells are feature availability checks."""
import numpy as np
import pandas as pd
from . import week11_ih_diary as di
from .week11_ih import design_for, complete, check


def design(unit):
    return design_for(unit,4,'Wave 1 interaction feature support in 0057 and 0056',
                      di.pins(True),['U10-clock','U28-AQ2-bind'],peak=1.5)


def grid(pairs,comfort):
    features=di.FEATURES if comfort else di.FIVE
    required=['a_'+k for k in di.BAD]+['b_'+k for k in features]
    x=pairs.dropna(subset=required).copy()
    if not x[required].isin(range(1,7)).all().all():
        raise ValueError('Feature level changed')
    status=x[['a_status_criticised','a_status_upstaged']].gt(1).any(axis=1)
    belong=x[['a_status_ignored','a_status_sidelined']].gt(1).any(axis=1)
    clean=x[['b_'+k for k in di.BAD]].eq(1).all(axis=1)
    r=x.b_status_respected.ge(5)
    first={'status only':status&~belong,'belonging only':belong&~status,'both':status&belong}
    later={'not clean':~clean}
    if comfort:
        c=x.b_comfort.ge(5)
        later.update({'respect only':clean&r&~c,'comfort only':clean&~r&c,
                      'both high':clean&r&c,'neither high':clean&~r&~c})
    else:
        later.update({'high respect':clean&r,'lower respect':clean&~r})
    rows=[]
    memberships=[]
    for a,m in first.items():
        for b,n in later.items():
            z=x.loc[m&n]
            rows.append(dict(earlier=a,later=b,**di.volume(z)))
            if comfort and a!='both' and b in ('respect only','comfort only'):
                memberships.extend(z.id.unique())
    assert sum(v['pairs'] for v in rows)==int((status|belong).sum())
    # Count bare hit-to-clean transitions even where an upper-side item is absent.
    before=pairs[['a_'+k for k in di.BAD]].gt(1).any(axis=1)
    after=pairs[['b_'+k for k in di.BAD]].eq(1).all(axis=1)
    out=dict(all_adjacent=di.volume(pairs),classifiable=di.volume(x),support=rows,
             any_hit_to_clean=di.volume(pairs.loc[before&after]),
             complete_hit_to_clean=di.volume(x.loc[(status|belong)&clean]))
    if comfort:
        out['people_in_two_or_more_distinct_cells']=int(pd.Series(memberships,dtype='object').value_counts().ge(2).sum())
    return out


def fixture():
    x=pd.DataFrame({'id':[1,1,1,2,2,3]})
    for side in ('a_','b_'):
        for k in di.FEATURES:x[side+k]=1.
    x['a_status_criticised']=[2,2,1,2,2,3]
    x['a_status_ignored']=[1,1,4,3,1,1]
    x['b_status_respected']=[5,6,4,5,1,5]
    x['b_comfort']=[4,4,6,6,1,np.nan]
    x.loc[4,'b_status_sidelined']=2
    c=grid(x,True)
    assert len(c['support'])==15 and c['people_in_two_or_more_distinct_cells']==1
    assert c['any_hit_to_clean']['pairs']==5 and c['complete_hit_to_clean']['pairs']==4
    assert len(grid(x.drop(columns='b_comfort'),False)['support'])==9
    return dict(floor=True,threshold=True,distinct_cells=True,missing_comfort=True)


def run(unit,d,mode):
    results={}
    for k,cols in [('0057',di.FEATURES),('0056',di.FIVE)]:
        pairs=di.paired(di.sequence(k,cols),cols)
        if k=='0057':di.check_prior(pairs)
        results[k]=grid(pairs,k=='0057')
        results[k]['all_features_both']=grid(pairs.dropna(),k=='0057')
    complete(d,unit,results)
