"""Week 9 decay comparisons on documented status prompts and person-days."""
from pathlib import Path
import numpy as np
import pandas as pd
from . import week7_answered_v1 as clocks, week8_diary_items as items
from . import week8_cluster_ols as ols, week9_local as local

STATUS=['int_ashamed','int_proud','beh_criticism','status_upstaged','status_admired','status_respected']
MEMBERS={'FAD1':('0056','0057'),'FAD2':('0072','0062','0063','0039','0064')}


def fields(card,m):
    if card=='FAD1':
        return STATUS
    return list(dict.fromkeys([*items.SAD[m],*(k for v in items.NEEDS[m].values() for k in v)]))


def design(card,unit):
    m=unit.split('-')[-1]
    if m not in MEMBERS[card] or unit!=card+'-diary-'+m:
        raise ValueError('Unknown diary unit')
    path,_,inputs,expected=items.binding(m,fields(card,m))
    if card=='FAD1':
        with path.open(encoding='utf-8-sig') as f:
            if set(clocks.CLOCKS)-set(f.readline().strip().split('\t')):
                raise ValueError('Missing original prompt clock')
    return local.design(card,'openESM '+m+', class P',
            [*inputs,Path(__file__),Path(clocks.__file__),Path(ols.__file__)],expected,
            10000 if card=='FAD1' else 10500,.65,['FAD1-tworates-replay'])


def shortfall(signal,person):
    return (signal>=signal.groupby(person).transform('mean')+1).astype(float).where(signal.notna())


def fixture():
    s=pd.Series([2.,4.,np.nan,5.,5.])
    assert shortfall(s,pd.Series([1,1,1,2,2])).fillna(-1).tolist()==[0,1,-1,0,0]
    op=local.bundle.operator('tworates')
    lags=op._lag_matrix(np.array([1.,3.,5.,6.]),np.array([0,0,0,1]),np.array([0,1,4,0]),2)
    assert lags[1,1]==1 and np.isnan(lags[2,1]) and np.isnan(lags[3,1])
    return {'checks':['one full point within person','missing rating','lag never crosses a missing day or person']}


def binding_control(y,x,people):
    frame=pd.DataFrame({'y':y,'x':x,'person':people}).dropna()
    z=frame[['y','x']]-frame.groupby('person')[['y','x']].transform('mean')
    denom=float(np.square(z.x).sum())
    return float((z.x*z.y).sum()/denom) if denom>0 else None


def prompts(m):
    path,columns,_,_=items.binding(m,STATUS)
    df=pd.read_csv(path,sep='\t',usecols=list(dict.fromkeys([*columns,*clocks.CLOCKS])),dtype={'id':str})
    clock,support=clocks.chronology(df[list(clocks.CLOCKS)])
    frame=df.loc[clock.index].copy()
    valid_people=clock.loc[clock.gap.notna(),'id'].unique()
    frame=frame.loc[frame.id.isin(valid_people)].copy()
    frame['gap']=clock.gap
    for key in STATUS:
        frame[key]=pd.to_numeric(frame[key],errors='coerce').where(frame.interaction.eq(1)&frame[key].between(1,6))
    return frame,support,dict(people=df.id.nunique(),occasions=len(df),interactions=int(df.interaction.eq(1).sum()),
            ordered_people=frame.id.nunique(),ordered_occasions=len(frame),missing=df[STATUS].isna().sum().to_dict(),
            gaps=support)


def status_fit(frame,support):
    op=local.bundle.operator('tworates')
    people=pd.factorize(frame.id)[0]
    outputs={}
    control=binding_control(frame.int_proud,frame.status_admired,people)
    if control is None or control<=0:
        raise ValueError('Previously bound concurrent pride and admiration control failed')
    for rule,ok in [('all',frame.gap.notna()),('short',frame.gap.le(support['cap_minutes']))]:
        # Keep every answered position, including prompts without interaction items.
        # A gap in the clock gets more than two unused positions.
        order=np.cumsum(np.where(ok,1,4))
        for key in ('beh_criticism','status_upstaged'):
            result=op.run(frame.int_ashamed,frame[key],frame.int_proud,frame.status_admired,people,order,scale_min=1,seed=39)
            outputs[rule+'_'+key]=dict(table=result,reading=op.verdict(result,'a_fades_slower_floorguard'))
        lead=frame.status_admired.shift(-1).where(ok.shift(-1,fill_value=False))
        lag=frame.status_admired.shift().where(ok)
        X=np.column_stack([lead,frame.status_admired,lag])
        roster=np.unique(people)
        est,n=ols.fit(X,frame.int_proud,people,people,roster,ols.draws(len(roster),39),np.eye(3))
        outputs[rule+'_pride']=dict(support=n,slopes=[ols.summary(est[:,i]) for i in range(3)])
    for key in ('beh_criticism','status_upstaged'):
        def direction(rule):
            r=outputs[rule+'_'+key]['table']
            return np.sign(r['diff_rho']),r['diff_rho_lo']>0 or r['diff_rho_hi']<0
        outputs[key+'_reading']='undecided' if direction('all')!=direction('short') else outputs['all_'+key]['reading']['verdict']
    return {'concurrent_pride_admiration':control},outputs


def daily_fit(m):
    op=local.bundle.operator('tworates')
    f,_=items.load(m,fields('FAD2',m))
    daily=f.dropna(subset=['ordinal']).groupby(['id','ordinal'])[fields('FAD2',m)].mean().reset_index()
    people=pd.factorize(daily.id)[0]
    orders=daily.ordinal.to_numpy(int)
    needs={}
    for family,columns in items.NEEDS[m].items():
        signed=pd.concat([daily[k]*sign for k,sign in columns.items()],axis=1).mean(axis=1,skipna=False)
        needs[family]=shortfall(signed,daily.id)
    y=daily[items.SAD[m]].mean(axis=1,skipna=False)
    x=needs['belonging']
    reference=binding_control(y,x,people)
    if reference is None or reference<=0:
        raise ValueError('Concurrent sadness and belonging-shortfall control failed')
    results={}
    for family,other in needs.items():
        if family=='belonging' and len(needs)>1:
            continue
        table=op.run(y,x,y,other,people,orders,scale_min=items.BOUNDS[m][0],seed=39)
        results[family]=table['a'] if family=='belonging' else table
    counts=dict(people=f.id.nunique(),occasions=len(f),daily_people=daily.id.nunique(),days=len(daily),
                missing=f[fields('FAD2',m)].isna().sum().to_dict())
    return counts,{'concurrent_belonging_shortfall_sadness':reference},results


def run(card,unit,d,mode):
    m=unit.split('-')[-1]
    if card=='FAD1':
        frame,support,counts=prompts(m)
        control,values=status_fit(frame,support)
    else:
        counts,control,values=daily_fit(m)
    local.summary(d,mode,counts,control,values)
