"""Section 8 generated trajectories and fixed-screen controls.

DESIGN CHECK (2026-12-19)
Lessons read: LESSONS sections 2 to 5 and CONTROLS sections 1 and 3.
Gates, null/alternative/direction: under the null a cheap policy rarely
gains over .005 nats with a positive lower bound from a new value term.
Under the alternative, changing path selection alters the apparent gain.
Failure direction: leaking the next prize or dropping difficult panels
can inflate a gain. Ignoring censoring can hide a stopping effect.
Verdict bands per arm, exhaustive: bad support or failed refits hold the
affected bank. Every valid count is preliminary, including zero alarms.
"""
from pathlib import Path
import time

import numpy as np
from scipy.special import softmax

from runners.stage14.common import atomic, freeze, read
from .week14 import STATE, RAW, DESIGN, REPO, digest, require, report, rng
from .week14_common import means, interval
from . import week14_flex as f

L = f.L
M = 20


def inputs(u):
    return {**f.inputs(u), Path(f.__file__): None, DESIGN/'LOOK_POLICY.md': None,
            REPO/'tools/week14_two_block.py': None, REPO/'tools/week14_policy_block.py': None}


def matrix(trials):
    x,y,ok,p,t,m = L.build(trials, 'paid', False)
    gaps = np.stack([z[4] for trial in trials for z in L.states(trial)])
    a,v = f.matrices(x,gaps)
    return a,v,y,ok,p,t,m


def visible(t, rem, score, k, last):
    """Construct only the prefix features, without access to future payments."""
    idx = np.arange(25)
    row, col = idx//5, idx%5
    keep = rem > 0
    w = t['weights']
    raw = -100*rem+w
    first = raw == np.where(keep,raw,-1e6).max()
    dist = np.zeros(25) if last<0 else np.hypot(row-last//5,col-last%5)
    gap = score - np.where(np.eye(5,dtype=bool),-np.inf,score).max(axis=1)
    x = np.zeros((1,26,17))
    x[0,:25,:10] = np.column_stack((np.ones(25),rem,w,row,col,first,t['price']-rem,
                                    dist,row==last//5,idx==last))
    x[0,:25,10:15] = (np.log1p(k),np.log1p(gap.max()),t['order']/30,t['history'],t['recent'])
    return f.matrices(x, gap[None])[0][0]


def choose(v, legal, uniform):
    require(0 <= uniform < 1 and legal[-1], 'Draw or stop')
    prob = softmax(np.where(legal,v,-np.inf))
    cum = np.cumsum(prob)
    cum[-1] = 1.
    y = int(np.searchsorted(cum, uniform, side='right'))
    require(legal[y], 'Impossible draw')
    return y


def replay(t, beta, stream):
    rem = t['price'].copy()
    score = np.zeros(5)
    path, seen = [], []
    for k,r in enumerate(stream):
        a = visible(t,rem,score,k,path[-1] if path else -1)
        j = choose(a[:,:len(beta)]@beta, np.r_[rem>0,True], r)
        if j == 25:
            return dict(t,paid=path,seen=seen,click=path)
        rem[j] -= 1
        path.append(j)
        if rem[j] == 0:
            seen.append(j)
            score[j%5] += t['weights'][j]*(t['prizes'][j]-5)
    raise ValueError('Insufficient draw stream')


def generate(source,beta,streams):
    previous = {}
    trials = []
    for trial in source:
        history = previous.setdefault(trial['pid'],[])
        if trial['layout'] == 'random':
            t = dict(trial,order=len(history),history=(sum(history)+1)/(len(history)+2),
                     recent=history[-1] if history else .5)
            trial = replay(t,beta,streams[len(trials)])
            trials.append(trial)
        history.append(bool(trial['click']))
    return trials


def selected(data, view):
    a,v,y,ok,p,t,m = data
    if view == 'revealed':
        ix = np.flatnonzero((~ok[:,:25]).any(axis=1))
    else:
        pos = a[:,0,11]>0
        ix = np.flatnonzero(pos)[np.unique(m[pos,0],return_index=True)[1]]
    return [z[ix] for z in data]


def refit(data, view, key, d, panel):
    a,val,y,ok,p,t,m = selected(data,view)
    last = m[:,2]
    cat = f.categories(y,last)
    loss = np.full((2,len(y),2),np.nan)
    for i,(train,test) in enumerate(f.splits(p,t,'joint')):
        x,r,_ = f.project(a,val,ok,train)
        for h,z in enumerate((x,np.dstack((x,r)))):
            pred,_ = L.fit(z,y,ok,train,test)
            loss[h,test] = f.evaluate(pred,y[test],ok[test],last[test])
        atomic(d/'progress-fold.json',dict(at=time.time(),panel=panel,view=view,done=i+1,total=25))
    require(np.isfinite(loss).all(), 'Coverage')
    out = dict(actions=len(y),trials=len(np.unique(m[:,0])),people=len(np.unique(p)),
               tasks=len(np.unique(t)),continued=int((cat>0).sum()))
    for label,mask,j in [('action',np.ones(len(y),bool),0),('switch',cat>0,1)]:
        for level,g in [('person',p),('task',t)]:
            tag = label+' '+level
            l0,l1 = (means(x[mask,j],g[mask]) for x in loss)
            require(len(l0)>=11, 'Support')
            gain = l0-l1
            ci = interval(gain,(key,view,tag))
            out[tag] = [float(l0.mean()),float(l1.mean()),float(gain.mean()),*ci]
    return out


def validate(rec, key):
    data = rec['data']
    require(rec['key']==key and rec['digest']==digest(data),'Changed panel')
    for view in ('revealed','leader'):
        z = data[view]
        require(11<=z['trials']<=2500 and z['actions']>=z['trials'] and
                0<z['continued']<=z['actions'] and min(z['people'],z['tasks'])>=11, 'Panel size')
        for endpoint in ('action','switch'):
            for axis in ('person','task'):
                direct,aug,gain,lo,hi = z[endpoint+' '+axis]
                require(lo<=hi and min(direct,aug)>=0 and abs(direct-aug-gain)<1e-10, 'Pair')
    return data

def fixture(u):
    parent = f.fixture(u)
    t = dict(price=np.array([3]+[1]*24),weights=np.repeat([4,3,2,1,1],5),
             paid=[0,0,0,2],click=[0,0,0,2],seen=[0,2],prizes=np.full(25,9),
             pid=1,task=1,layout='random',order=0,history=.5,recent=.5,ms=10)
    x = matrix([t])[0]
    for i,_,rem,score,_,last in L.states(t):
        require(np.allclose(visible(t,rem,score,i,last),x[i],rtol=0,atol=1e-13),'State parity')
    beta = np.zeros(x.shape[-1])
    require(replay(t,beta,[.999])['paid']==[], 'Initial stop')
    q = replay(t,beta,[.001,.001,.001,.999])
    require(q['paid']==[0,0,0] and q['seen']==[0], 'Partial reveal')
    require(len(matrix([dict(q,ms=0)])[2])==3 and len(matrix([q])[2])==4,'Censoring')
    tr = generate([t,t],beta,[[.999],[.001,.999]])
    require(tr[-1]['history']==1/3 and tr[-1]['recent']==0,'Regenerated history')
    require(len(selected(matrix([q]),'leader')[2])==1,'Lead')
    changed = dict(t,prizes=np.zeros(25))
    require(np.array_equal(matrix([changed])[0][:3],x[:3]),'Leak')
    return dict(**parent,policy=True,history=True,stopped=True)


def run(u,d):
    _,_,law,mode = u.split('-')
    require(law in ('direct','flex') and mode in ('path','fixed'), 'Policy ID')
    source = L.setup()
    trials = [z for z in source if z['layout']=='random']
    original = matrix(trials)
    a,val,y,ok,p,t,m = original
    require(len(trials)==2500 and len(y)==14561 and len(selected(original,'revealed')[2])==11524
            and len(selected(original,'leader')[2])==1287, 'Source support')
    cols = 15 if law=='direct' else a.shape[-1]
    raw = a[:,:,:cols]
    scale = np.sqrt(np.mean(raw[:,:25][ok[:,:25]]**2,axis=0))
    scale[scale<1e-8] = 1.
    all_rows = np.ones(len(y),bool)
    _,b = L.fit(raw/scale,y,ok,all_rows,all_rows)
    beta = b/scale
    max_draws = max(int(z['price'].sum()) for z in trials)+1
    pins = digest(read(STATE/'reviews'/read(d/'RESERVATION.json')['review']['review'])['pins'])
    bank = []
    for j in range(M):
        key = digest([u,pins,j])
        name = 'panel-%02d.json'%j
        old = RAW/u/name
        if old.exists():
            rec = read(old)
        else:
            stream = rng('LOOK-policy',law,j).random((len(trials),max_draws))
            if mode=='path':
                data = matrix(generate(source,beta,stream))
            else:
                draw = np.array([choose(v,mask,r) for v,mask,r in
                                 zip(raw@beta,ok,stream[m[:,0],m[:,1]])])
                data = a,val,draw,ok,p,t,m
            result = {v:refit(data,v,key,d,j) for v in ('revealed','leader')}
            result['opportunities'] = len(data[2])
            result['stops'] = int((data[2]==25).sum())
            rec = dict(key=key,digest=digest(result),data=result)
        bank.append(validate(rec,key))
        freeze(d/name,rec)
        require(read(d/name)==rec,'Panel readback')
        atomic(d/'progress-panels.json',dict(at=time.time(),done=j+1,total=M))
    rows = [['Completed panels',M,'panels'],['Source trials per panel',len(trials),'trials'],
            ['Missing terminal times per original panel',sum(int(not np.isfinite(z['ms']) or z['ms']<=0) for z in trials),'trials'],
            ['Exchangeable states',0,'states']]
    for tag in ('opportunities','stops'):
        rows.append(['Mean '+tag,float(np.mean([x[tag] for x in bank])),'decisions'])
    iv,sizes = {},{}
    for view in ('revealed','leader'):
        for tag in ('trials','actions','continued','people','tasks'):
            rows.append([view+' mean '+tag,float(np.mean([x[view][tag] for x in bank])),tag])
        for e in ('action','switch'):
            for g in ('person','task'):
                prefix = view+' '+e+' '+g
                stats = np.array([x[view][e+' '+g] for x in bank])
                for j,feature in enumerate(('direct','augmented','gain')):
                    label = prefix+' '+feature
                    rows.append([label,float(stats[:,j].mean()),'nats per decision'])
                    sizes[label]=M
                    if j==2:
                        iv[label]=interval(stats[:,j],(u,label))
                rows.append([prefix+' screens',int(((stats[:,2]>.005)&(stats[:,3]>0)).sum()),'panels'])
    return report('Does a fitted cheap search generate one-look advantages under '+mode+' selection?',
                  'Twenty generated panels on exposed Experiment 5 random-price schedules. Generator '+law+'.',
                  'Simulate '+mode+' choices. Refit all 25 joint intersections per view and panel. Test the .005-nat screen with positive fitted-cluster lower limits. Outer intervals resample panels.',
                  rows,'Limited simulator assay. Conditional on fitted generator and task bank. No exchangeable permutation or human mechanism inference.',
                  sizes=sizes,intervals=iv,headline='revealed action person gain')
