"""LE descriptive arms after the sensitivity hold. Keep missed prompts on the timeline.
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
    def mean(keys):
        return x[keys].mean(axis=1,skipna=False)
    def avg(k):
        return mean([k+str(i) for i in range(1,6)])
    def stamp(k):
        return pd.to_datetime(x[k],format='mixed',utc=True,errors='coerce')
    f=pd.DataFrame(dict(g=h.groups(x.id),day=x.day,order=np.arange(len(x))))
    if s=='0057':
        f['time']=stamp('created_esm')
        f['slot']=f.time
        values=[x.status_respected,x.comfort,(x.status_criticised+x.status_upstaged)/2,
                (x.status_ignored+x.status_sidelined)/2,x.int_pleasure,x.int_activity,x.beh_leadership,x.communication]
    elif s=='0075':
        f['time']=stamp('date')
        f['slot']=x.day
        values=[x.needs_competence_satisfied,x.needs_relatedness_satisfied,x.needs_competence_frustrated,
                x.needs_relatedness_frustrated,x.affective_valence,x.sleep_quality,
                x.needs_autonomy_satisfied-x.needs_autonomy_frustrated,
                pd.Series(h.groups(x.day_type)).where(x.day_type.notna())]
    elif s=='neubauer':
        f['time']=x.day
        f['slot']=x.day
        def daily(k):
            return mean([f'{k}_{j}_dd' for j in (1,2,3)])
        values=[daily('com_sat'),daily('rel_sat'),daily('com_dis'),daily('rel_dis'),avg('pa')-avg('na'),
                avg('pa')+avg('na'),daily('aut_sat')-daily('aut_dis'),pd.Series(0.,index=x.index)]
    else:
        require(s=='0063','Cohort')
        f['time']=stamp('datetime')
        f['slot']=x.beep
        values=[x.good_at_this,(x.appreciated+x.part_of_company)/2,x.doubt,x.misunderstood,
                (x.happy+x.satisfied-x.down)/3,x.energetic-x.tired,
                x.chose_doing-x.feels_like_obligation,x.feels_like_obligation]
    for k,v in zip('abdevhuc',values):
        f[k]=v if k in 'de' or (k=='c' and s!='0063') else h.z(v)
    return f


def links(s,f):
    keys=['g']+(['day'] if s in ('0057','0063') else [])
    f=f.sort_values(keys+['slot','order']).reset_index(drop=True)
    good=~f.duplicated(keys+['slot'],keep=False)&f.slot.notna()&f.time.notna()
    right=f.shift(-1)
    ok=good&good.shift(-1,fill_value=False)&(f.g==right.g)&(f.time<right.time)
    if s in ('0057','0063'):
        ok &= f.day==right.day
    if s!='0057':
        ok &= f.slot+1==right.slot
    return f,np.flatnonzero(ok)

def run(s,x):
    if s=='0076':
        require(not x[['problem_progress','productive','interaction_pleasant']].notna().all(axis=1).any(),'Recheck joint support')
        return [dict(source=s,status='disjoint modules')]
    f,t=links(s,build(s,x))
    result=[]
    g=f.g.to_numpy()
    N=int(x.id.nunique())
    for role,(first,other,deficit) in enumerate(('abd','bae')):
        limit=f[deficit].quantile(.75)
        origins=f[deficit].ge(limit)&f[list('abvhuc')].notna().all(axis=1)
        complete=f[['a','b','v',deficit]].notna().all(axis=1)
        start=np.flatnonzero(origins)
        linked=t[origins.to_numpy()[t]&complete.to_numpy()[t+1]]
        # Lost links include the end of a recorded series. Never classify them as no gain.
        item=dict(source=s,role=role,arm='origins',status='unsupported')
        if io.floor(item,g[start],N):
            item.update(status='coverage',n=len(start),unlinked=len(start)-len(linked))
        result.append(item)
        i=linked
        delta=f[[first,other]].to_numpy()[i+1]-f[[first,other]].to_numpy()[i]
        a,b=delta.T
        arm=match.arms(a,b)
        mag=np.hypot(a,b)
        state=np.c_[mag,f[list('vhuc')].to_numpy()[i]]
        response=np.c_[f[['v',deficit]].to_numpy()[i+1],mag]
        labels=['pleasantness','persistence','magnitude']
        if s=='0057':
            response=np.c_[response,f.time.diff().dt.total_seconds().to_numpy()[i+1]/60]
            labels+=['minutes']
        people=g[i]
        for k in (1,2,3):
            q=arm==k
            row=dict(source=s,role=role,arm=str(k),status='unsupported')
            if io.floor(row,people[q],N):
                row.update(status='descriptive',n=int(q.sum()),values=h.moment(response[q],people[q],N,labels,1740+role),
                           signature=digest(f.order.to_numpy()[i[q]].tolist()))
            result.append(row)
        # Roles are matched separately. Source order is deterministic after clock sorting.
        two,one=match.caliper(arm>0,people,state,arm)
        row=dict(source=s,role=role,arm='paired',status='unsupported')
        if io.floor(row,people[one],N):
            if len(set(people[two]))>=11 and N-len(set(people[two])) not in range(1,11):
                row.update(status='balance',n=len(one),other=sorted(set(people[two].tolist())),
                    signature=digest(np.c_[one,two].tolist()),difference=float(mag[two].mean()-mag[one].mean()),
                    balance=h.smd(state[two],state[one]))
            else:
                row=dict(source=s,role=role,arm='paired',status='unsupported')
        result.append(row)
    return result


def fixture(u):
    f=pd.DataFrame(dict(g=[0]*6,day=[1,2,4,4,5,6],slot=[1,2,4,4,5,6],order=range(6),time=[1,2,4,4,5,6]))
    require(links('neubauer',f)[1].tolist()==[0,4],'Gap or duplicate')
    return dict(moments=h.known(),**match.fixture())


def assemble(u,d,token,replay=False):
    return io.execute(u,d,token,replay,run)
