"""Artificial panel qualification. No access to human response vectors.
DESIGN CHECK (2026-12-23)
Lessons read: LESSONS sections 2 to 5 and CONTROLS sections 1 and 6.
Gates, null/alternative/direction: under both the null and the alternative,
require valid clocks, keys, sources and independent groups. Leakage biases gain in the positive
direction, while broken links can cause a false negative. Refuse both before interpretation.
Verdict bands per arm, exhaustive: refuse an invalid execution, hold an
unqualified or unsafe contrast, otherwise release only the declared scope.
"""
from functools import lru_cache
from pathlib import Path
import numpy as np
from runners.stage14.common import read,filehash
from . import week17_bank as b,week17_coef as c,week17_addendum as a,week17_addendum_match as m
from .week15 import require

WORLDS={
 '3':[('circumplex',0),('dominance',0),('small',.08),('middle',.15),('large',.25)],
 '4':[('fungible',0),('preceding',0),('small',.10),('middle',.20),('large',.35)],
 '2b':[('preceding',0),('fatigue',0)]}
LIMIT='Synthetic calibration only. Unsupported panels invalidate qualification even if there are few false calls.'


def inputs(u):
    src=b.bound_inputs(c.__file__,[m.__file__])
    for k in a.BINDS:
        path=a.completed(k)
        src.extend(path/f for f in read(path/'CHECKS.json')['files'])
    if '2b' in u:
        src.extend([a.base.completed('NONFUNG-2-cal')/'RESULT.json',
                    Path(__file__).with_name('week17_cal_nonfung_2.py')])
    return src


@lru_cache(None)
def groups(source):
    d=a.completed(a.BINDS[int(source in ('0075','neubauer','0063','0076'))])
    f=d/f'cell-{source}.json'
    require(filehash(f)==read(d/'CHECKS.json')['files'][f.name],'Shape drift')
    rec=read(f)
    lengths=np.repeat(*np.array(sorted((int(k),v) for k,v in rec['shape'].items())).T)
    require(len(lengths)==rec['record']['groups'],'Bad cluster count')
    return np.repeat(np.arange(len(lengths)),lengths)


def latent(r,n,reliability):
    v,s,h=r.normal(size=(3,n))
    def observe():
        e,f,g=r.normal(size=(3,n))
        return np.sqrt(reliability)*np.array([v,s,h])+np.sqrt(1-reliability)*np.array([e,-.1*e+np.sqrt(.99)*f,g])
    return (v,s,h),observe(),observe()


def decile(v):
    return np.searchsorted(np.quantile(v,np.arange(.1,1,.1)),v)


def ld_panel(r,dose,mode,source):
    g=groups(source)
    n=len(g)
    (v,s,h),(x,y,z),(x2,y2,z2)=latent(r,n,.65)
    cost=r.integers(0,2,n)
    # One synthetic episode per slot. Two partners per couple have separate strata.
    person=g
    if source=='couples':
        person=2*g+(np.arange(n)%2)
    is_call=source in ('0073','couples')
    shared=0 if mode=='circumplex' else 1
    side=(r.normal(size=n)+.15*v+.10*s+shared*.25*h>0).astype(int)
    if source=='isear':
        key=(((person*3+np.digitize(x,[-.6,.6]))*4+np.digitize(y,[-.8,0,.8]))*2+(y2>0))*2+(x2>0)
    elif source=='crowd':
        key=((person*3+np.digitize(x,[-.5,.5]))*3+np.digitize(y,[-.5,.5]))*2+cost
    else:
        key=((person*10+decile(x))*10+decile(y))*2+cost
    if is_call:
        key=key*2+(z>0)
    i,j=m.differ(key,side)
    if len(np.unique(g[i]))<11:
        return None,len(i),False
    smd=max(abs(q[i].mean()-q[j].mean())/max(1e-10,np.std(q[np.r_[i,j]])) for q in (x,y))
    count=1 if is_call or source=='crowd' else 2
    # The control and push channels share dominance under the 3D rival.
    # Asking versus retreat has no specific shift in either null.
    nuisance=.25*v+.20*s+.12*v*s+.12*v*v+.08*cost+.17*r.normal(size=int(g.max()+1))[g]
    base=nuisance+shared*(.1 if is_call else .52)*h
    raw=base[:,None]+dose*side[:,None]+r.normal(size=(n,count))
    censored=c.z(np.maximum(raw-np.quantile(raw,.78,axis=0),0))
    def basis(vv,ss,hh):
        return np.column_stack([m.basis(vv),m.basis(ss),vv*ss,hh] if is_call else
                               [m.basis(vv),m.basis(ss),vv*ss])
    return m.estimate(r,censored,g,i,j,basis(x,y,z),basis(x2,y2,z2)),len(i),smd<.05


def lead3(mode,dose,i,r):
    parts=[[],[],[]]
    valid=True
    matched=0
    failures=0
    for src in ('0057','isear','crowd','0073','couples'):
        estimate,n,good=ld_panel(r,dose,mode,src)
        matched+=n
        if estimate is None:
            valid=False
            continue
        if not good:
            failures+=1
        point,boot=estimate
        for j in range(len(point)):
            parts[2 if src in ('0073','couples') else j].append((point[j:j+1],boot[:,j:j+1]))
    complete=valid and all(parts)
    lower=-np.inf
    if complete:
        components=[m.combine(p) for p in parts]
        joint=m.combine(components)
        lower=min(float(np.quantile(draw,.025)) for _,draw in components+[joint])
    return dict(call=bool(complete and not failures and lower>0),supported=int(complete),pairs=matched,
                imbalance=failures,estimable=int(complete and not failures))


def le_panel(r,dose,source,placebo):
    g=groups(source)
    n=len(g)
    (v,s,h),(x,y,z),(x2,y2,z2)=latent(r,n,.70)
    cost=r.integers(0,2,n)
    # Two longitudinal need ratings, measured independently of residual frustration.
    person=r.normal(size=g.max()+1)[g]
    sat=c.z(r.normal(size=(n,2))+.20*person[:,None]+.25*v[:,None])
    deficit=-sat+.3*r.normal(size=(n,2))
    miss=r.random(n)<.08
    t=np.flatnonzero((g[:-2]==g[2:])&~(miss[:-2]|miss[1:-1]|miss[2:]))+1
    # Each origin enters once, for its larger deficit.
    role=deficit[t].argmax(axis=1)
    active=deficit[t,role]>=np.quantile(deficit,.75,axis=0)[role]
    da,db=(sat[t+1]-sat[t])[np.arange(len(t))[:,None],np.c_[role,1-role]].T
    arm=m.arms(da,db)
    gain=np.hypot(da,db)
    # Baseline proxies are ordinal in the constructed diaries. Calipers apply jointly.
    ordinal=lambda a: c.z(np.digitize(a[t],[-.55,.55]))
    X=np.column_stack([role,cost[t],gain,ordinal(x),ordinal(y),ordinal(z)])
    i,j=m.caliper(active,g[t],X,arm)
    if min(len(np.unique(g[t[q]])) for q in [i,j,np.flatnonzero(active&(arm==3))])<11:
        return None,len(i),False
    balanced=abs(gain[i].mean()-gain[j].mean())<.05
    direction=np.where(arm==2,1.,0.)
    time=t-1 if placebo else t+1
    inc=np.zeros(n)
    inc[t+1]=gain
    mood=.3*v+.22*s+.18*h+.25*person+r.normal(size=n)+.35*inc
    response=-.37*mood+.24*person+.08*v**2+.12*h+r.normal(size=n)
    response[t+1]+=dose*direction
    # Two noisy readings, including the actual preceding occasion on the same history.
    first=(mood+np.sqrt(.3/.7)*r.normal(size=n))[time]
    second=(mood+np.sqrt(.3/.7)*r.normal(size=n))[time]
    cov=np.c_[first,x[t],y[t],z[t]]
    iv=np.c_[second,x2[t],y2[t],z2[t]]
    return m.estimate(r,c.z(response)[time,None],g[time],i,j,cov,iv),len(i),balanced


def lead4(mode,dose,i,r):
    # The two null readings use identical histories and different target clocks.
    if not dose and i>=0:
        r=b.rng('W17-NONFUNG-4-cal','fungible',i)
    parts=[]
    valid=True
    failures=matched=0
    for source in ('0075','neubauer','0063','0057'):
        estimate,n,good=le_panel(r,dose,source,mode=='preceding')
        matched+=n
        if estimate is None:
            valid=False
        else:
            parts.append(estimate)
            failures+=int(not good)
    call=False
    if valid:
        value,draw=m.combine(parts)
        lo,hi=np.quantile(draw,[.025,.975])
        call=lo>0 or (mode=='preceding' and hi<0)
    return dict(call=bool(call and not failures),supported=int(valid),pairs=matched,imbalance=failures,
                estimable=int(valid and not failures))


def all_actions(continued,fast,blunder):
    return np.select([~continued,fast&~blunder,fast&blunder],[0,1,2],default=3)


def prior(mode,dose,i,r):
    # Common random numbers reproduce the exact original placebo for the selection contrast.
    if i>=0:
        r=b.rng('W17-NONFUNG-2-cal','preceding',i)
    n=800
    g=np.repeat(np.arange(n),12)
    t=np.tile(np.arange(12),n)
    phase=r.uniform(-np.pi,np.pi,n)[g]+.15*t
    control=r.integers(0,3,n)[g]
    tendency=r.normal(size=n)[g]
    fatigue=.4*np.cos(phase)+.11*t+.1*control
    gap=r.normal(size=len(t))
    loss=r.integers(2,8,len(t))
    upset=(r.normal(size=len(t))+.35*gap+.15*loss+.2*tendency+fatigue>1).astype(float)
    stop=.22*t+.4*upset-2.4
    if mode=='fatigue':
        stop+=.65*fatigue
    cont=r.random(len(t))<1/(1+np.exp(stop))
    previous=tendency+fatigue+.3*gap+.1*loss+r.normal(size=len(t))
    controls=[np.sin(phase),np.cos(phase),gap,t]
    def test(k):
        return c.test(r,c.partial(upset[k],previous[k],[x[k] for x in controls],g[k],((g*10+loss)[k],)))
    saved=r.bit_generator.state
    selected=test(cont & (t>0))
    r.bit_generator.state=saved
    unrestricted=test(t>0)
    # The prior control is scored before actions are sampled. No stop can censor g.
    action=all_actions(cont,r.random(len(t))<.42,r.normal(size=len(t))+.35*fatigue>1)
    hot=np.eye(4)[action]
    require(hot.sum()==len(g) and (hot[:,0]==~cont).all(),'Action coverage')
    coeff=np.array([c.partial(upset,v,controls,g,(g*10+loss,))[0].sum() for v in hot.T])
    require(abs(coeff.sum())<1e-6,'Joint mass')
    return dict(call=unrestricted['call'],selected=int(selected['call']),full=len(action),
                prior=int((t>0).sum()),stop=int((action==0).sum()),supported=1)


def finish(k,rows):
    decision=b.gate(rows,pool=18 if k!='2b' else None,thresholds={3:170} if k!='2b' else {})
    decision['checks']['support']=all(row['diagnostics']['supported']['min']==1 for row in rows)
    if k=='2b':
        old=read(a.base.completed('NONFUNG-2-cal')/'RESULT.json')['rows'][0]['calls']
        decision['checks']['same_worlds']=round(rows[0]['diagnostics']['selected']['mean']*200)==old
    decision['passed']=all(decision['checks'].values())
    return decision


def which(u):
    k=u.split('-')[2]
    return k,{'3':lead3,'4':lead4,'2b':prior}[k]


def fixture(u):
    k,run=which(u)
    tests=m.fixture()
    require(list(all_actions(np.array([0,1,1,1],bool),np.array([1,1,1,0],bool),
        np.array([1,0,1,0],bool)))==[0,1,2,3],'Lost stop')
    rows=[run(label,dose,-1,np.random.default_rng(1700)) for label,dose in WORLDS[k][:2]]
    require(all(type(j['call']) is bool and np.isfinite(list(j.values())).all() for j in rows),'Fixture')
    return dict(tests,worlds=len(WORLDS[k]),actions=4,reps=2000)


def assemble(u,d,token,replay=False):
    k,run=which(u)
    return b.run(u,d,token,replay,WORLDS[k],run,lambda rows:finish(k,rows),LIMIT)
