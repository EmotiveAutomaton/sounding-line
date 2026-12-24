"""LD descriptive strata. No confirmatory estimation after the sensitivity failure.
DESIGN CHECK (2026-12-23)
Lessons read: LESSONS sections 2 to 5 and CONTROLS sections 1 and 6.
Gates, null/alternative/direction: under both the null and the alternative,
require valid clocks, keys, sources and independent groups. Leakage biases gain in the positive
direction, while broken links can cause a false negative. Refuse both before interpretation.
Verdict bands per arm, exhaustive: refuse an invalid execution, hold an
unqualified or unsafe contrast, otherwise release only the declared scope.
"""
from pathlib import Path
import numpy as np
import pandas as pd
from . import week17_addendum_io as io,week17_addendum_desc as h,week17_addendum_match as match
from .week15 import require,digest


def inputs(u):
    return [*io.inputs(u),Path(h.__file__),Path(match.__file__)]


def build(s,x):
    if s in ('0057','0056'):
        cols=dict(agency=h.composite(x,'beh_leadership','int_success','beh_selfesteem'),
                  push=h.composite(x,'beh_criticism','beh_unfriendly'),
                  withdrawal=h.composite(x,'beh_reserved','beh_uninvolved'))
        if s=='0057':
            cols['giving']=x.beh_help
        k=(x.interaction==1)
        side=x.status_criticised+x.status_upstaged-x.status_ignored-x.status_sidelined
        return pd.DataFrame(dict(g=h.groups(x.id),p=h.groups(x.id),v=x.int_pleasure,a=x.int_activity,
            cost=x.communication,side=side,**cols))[k]
    if s=='0073':
        k=x.negative_event>x.negative_event.min()
        direction=np.where(x.ashamed_emotion==x.ashamed_emotion.min(),1,-1)
        return pd.DataFrame(dict(g=h.groups(x.id),p=h.groups(x.id),v=x.affect_grid_x,a=x.affect_grid_y,
             cost=x.task_difficulty,control=-(x.out_of_control+x.behavior_control_difficulty+x.emotions_out_of_control)/3,
             side=direction,call=x.impulse_contact_emotion_regulation,contact=x.seek_contact_affect,
             solitary=x.impulse_self_regulation))[k & x.ashamed_emotion.notna()]
    if s=='couples':
        return pd.DataFrame(dict(g=h.groups(x.couple),p=h.groups(pd.MultiIndex.from_frame(x[['couple','id']])),
             v=x.MoNA,a=x.nerv,cost=x.prevC,side=x.down-x.angr,disclosure=x.speak,listening=x.listen))[x.hassle_a==1]
    if s=='crowd':
        return pd.DataFrame(dict(g=h.groups(x.prolific_id),p=h.groups(x.prolific_id),v=x.unpleasantness,
             a=x.urgency,cost=x.effort,side=x.emotion.map({'anger':1,'sadness':-1}),
             control_gap=x.self_control-x.chance_control,avoidance=x.not_consider))
    require(s=='isear','Unknown cohort')
    key=['ID','COUNTRY','SUBJ']
    x=x.loc[~x.duplicated(key,keep=False)&x[key].notna().all(axis=1)].rename(columns=io.b.MAP).reset_index(drop=True)
    out=[]
    for i in [3,4]:
        y=x[[k+str(i) for k in io.b.ISEAR]].copy()
        y.columns=io.b.ISEAR
        valid=y[['PLEA','INTS','ERGO','TROPHO','COPE','MOVE','EXP10','VERBAL']].mod(1).eq(0).all(axis=1)
        row=pd.DataFrame(dict(g=x.index,p=x.index,v=y.PLEA,a=y.INTS,cost=y.ERGO,other=y.TROPHO,
            side=1 if i==3 else -1,control_gap=y.COPE.eq(5).astype(int)-y.COPE.eq(1).astype(int),
            push=(y.MOVE.eq(1)&y.EXP10.eq(1)).astype(int),
            withdrawal=(y.MOVE.eq(-1)&y.VERBAL.eq(0)).astype(int)))
        out.append(row[valid])
    return pd.concat(out,ignore_index=True)


def paired(s,z):
    f=z.dropna().query('g >= 0 and p >= 0 and side != 0').reset_index(drop=True)
    if not len(f):
        return f,np.empty(0,int),np.empty(0,int)
    strata=f[['p','v','a','cost']].copy()
    if s=='isear':
        strata['other']=f.other
    elif s!='crowd':
        for k in ['v','a']:
            strata[k]=h.bins(f[k],10)
        if s=='couples':
            strata['cost']=h.bins(f.cost,3)
        if s=='0073':
            strata['control']=f.control
    keys=h.groups(pd.MultiIndex.from_frame(strata))
    i,j=match.differ(keys,(f.side.to_numpy()>0).astype(int))
    return f,i,j


def run(s,x):
    z=build(s,x)
    f,i,j=paired(s,z)
    n={'couples':'couple','crowd':'prolific_id'}.get(s,'id')
    universe=int((~x.duplicated(['ID','COUNTRY','SUBJ'],keep=False)&x[['ID','COUNTRY','SUBJ']].notna().all(axis=1)).sum()) if s=='isear' else int(x[n].nunique())
    row=dict(source=s,status='unsupported')
    if not io.floor(row,f.g.to_numpy()[i],universe):
        return [row]
    h0=f[['v','a']].to_numpy(float)
    out=list(f.columns[f.columns.get_loc('side')+1:])
    y=f[out].to_numpy(float)
    row.update(status='descriptive',pairs=len(i),balance=h.smd(h0[i],h0[j]),
               signature=digest(sorted(zip(i.tolist(),j.tolist()))))
    for role,who in [('left',i),('right',j)]:
        row[role]=h.moment(y[who],f.g.to_numpy()[who],universe,out,1730)
    return [row]


def fixture(u):
    z=pd.DataFrame(dict(g=[0,0,1],p=[0,0,1],side=[1,-1,-1],v=[2,2,2],a=[1]*3,cost=[2]*3))
    _,i,j=paired('crowd',z)
    require(i.tolist()==[0] and j.tolist()==[1],'Pair direction')
    return dict(known=h.known(),separate=True)


def assemble(u,d,token,replay=False):
    return io.execute(u,d,token,replay,run)
