"""Week 11 ANG1 on the documented setting and original study-day split.

DESIGN CHECK (2026-12-10). LESSONS sections 2, 3 and 5. Coin-flip halves can share a day's mood. Under the null the ordinal floor can shift the setting fraction above a half. The comparator changes the split by whole study days and requires a source-calibrated margin. A missing calibrated margin withholds both verdicts. A missing activity is never an extra setting.
"""
from pathlib import Path
import numpy as np
import pandas as pd
from runners.stage14.common import atomic,read,filehash
from . import week11_bindings as binding,week11_bundle as bundle
def design(u):
    if u=='ANG1-feelings':
        from . import week11_ang1_feelings as feelings
        return feelings.design()
    if u not in ('ANG1-0057','ANG1-0056'):raise ValueError(u)
    f=binding.files('ANG1-bind')
    return dict(inputs=[*f,Path(binding.__file__),bundle.BASE/'ops/op_split.py'],expected=f,operations=['execute'],peak=1.5,cap=18000,requires=['ANG1-bind'],source='OpenESM diary '+u[-4:]+', interaction ratings on dated study days.')
def rated(frame,codecounts,column='int_angry'):
    if codecounts['chosen']!='type_interaction':raise ValueError('Activity did not qualify on this edition')
    f=frame.loc[frame.interaction.eq(1),['id','day','type_interaction',column]].copy()
    if not f.type_interaction.dropna().isin(binding.KIND).all():raise ValueError('Undocumented setting')
    if not f[column].dropna().isin(range(1,7)).all():raise ValueError('Undocumented response')
    if not (f.day.dropna()%1==0).all():raise ValueError('Non-integral day')
    use=f.dropna().copy()
    if use.empty:raise ValueError('No dated interaction ratings')
    counts=codecounts['type_codes'];rare={int(k) for k,v in counts.items() if 50*v['rows']<codecounts['rows']}
    use['kind']=use.type_interaction.astype(int).mask(use.type_interaction.isin(rare),0)
    people,_=pd.factorize(use.id,sort=True)
    codes=use.kind.to_numpy(int);names=[binding.KIND[k] if k else 'other' for k in sorted(set(codes))]
    y=use[column].to_numpy(float);days=use.day.to_numpy(int)
    return (y,people,codes,days%2),names,dict(people=len(set(people)),eligible=len(y),missing_or_undated=len(f)-len(y),calendar_days=len(set(days)),kind_counts=[int((codes==k).sum()) for k in sorted(set(codes))],answer_counts=np.bincount(y.astype(int),minlength=7)[1:].tolist(),study_day_halves=np.bincount(days%2,minlength=2).tolist())
def fixture():
    z=pd.DataFrame(dict(id=['a','a','b','c','c'],day=[2,3,5,4,None],type_interaction=[1,3,2,1,3],int_angry=[1,4,2,6,1],interaction=[1,1,2,1,1]))
    meta=dict(chosen='type_interaction',rows=100,type_codes={'1':{'rows':68},'2':{'rows':1},'3':{'rows':31}})
    arr,labels,scope=rated(z,meta);assert arr[3].tolist()==[0,1,0] and scope['people']==2 and scope['missing_or_undated']==1 and labels==[binding.KIND[1],binding.KIND[3]]
    op=bundle.operator('split');fit=op.run(*op._toy(51,160,0.1,1.0,T=26),B=80,n_shuffle=0)
    assert fit['setting_share']['est']>.55
    from . import week11_ang1_feelings as feelings
    return dict(original_day_parity=True,missing_day_excluded=True,interaction_only=True,known_setting_effect=True,
                paired_feelings=feelings.fixture())
def run(u,d,mode):
    if u=='ANG1-feelings' and mode=='execute':
        from . import week11_ang1_feelings as feelings
        return feelings.run(d)
    if u not in ('ANG1-0057','ANG1-0056') or mode!='execute':raise ValueError((u,mode))
    diary=u[-4:]
    rec=read(bundle.gear.ROOT/'ANG1-bind/execute_SUMMARY.json')['diaries'][diary]
    f=binding.get(diary,['id','day','interaction','type_interaction','int_angry'])
    args,names,scope=rated(f,rec)
    result=bundle.operator('split').run(*args,names=names,seed=42,B=2000,n_shuffle=200)
    # No call to verdict here. Thresholds must come from the filed source-sized calibration.
    atomic(d/'execute_SUMMARY.json',dict(unit=u,source_shape=scope,fit=result,calibration='CAL4-'+u,decision='Estimates are held for the source calibration before the two registered threshold readings.'))
def check(u,d):
    if u=='ANG1-feelings':
        from . import week11_ang1_feelings as feelings
        return feelings.check(d)
    p=d/'execute_SUMMARY.json';r=read(p)
    if r['unit']!=u or not r['fit'] or sum(r['source_shape']['answer_counts'])!=r['source_shape']['eligible']:raise ValueError('Unverified setting fit')
    return {p.name:filehash(p)}
