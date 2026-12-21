"""Markers in the five prior typed words.
DESIGN CHECK (2026-12-21)
Lessons read: LESSONS sections 2 to 5 and CONTROLS section 1.
Gates, null/alternative/direction: under the null prior handling gives no gain.
Under the alternative a concentrated history shifts mass to the repeated choice.
The failure direction of future handling is inflated prediction.
Verdict bands per arm, exhaustive: stop on broken pins, withhold cells
below eleven contributors, otherwise descriptions only.
"""
from pathlib import Path
from collections import Counter, defaultdict
import numpy as np
from .week15 import require, report, rng, result, completed, DESIGN
from . import week15_bind as b

from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
m=b.spans.menu

def inputs(u):
    return {**b.inputs(b.M),Path(b.__file__):None,DESIGN/'WRITING.md':None}

def scores(x,y,people,seed):
    _,g=np.unique(people,return_inverse=True)
    fold=(m.rng(seed).permutation(g.max()+1)%5)[g]
    ll=np.empty((len(y),2))
    for k in range(5):
        tr=fold!=k;te=~tr
        for j,width in enumerate((5,13)):
            scale=StandardScaler().fit(x[tr,:width])
            model=LogisticRegression(max_iter=1500).fit(scale.transform(x[tr,:width]),y[tr])
            require(max(model.n_iter_)<1500 and len(model.classes_)==4,'Unstable forecast')
            ll[te,j]=-model.predict_log_proba(scale.transform(x[te,:width]))[np.arange(te.sum()),y[te]]
    return ll

def tagged(ww,m):
    pre=b.before(ww,m)
    if len(pre)!=5 or any(w['pause_seconds'] is None or w['pause_seconds']<0 or w['revised'] is None for w in pre):return -1
    return max(1000000 if w['revised'] else w['pause_seconds'] for w in pre)

def layout():
    records=[]
    audit=m.base.parent.cw.selection.load(m.base.parent.cw.inputs())
    for s,ww in b.words():
        past=[]
        for j,z in enumerate(s['rows']):
            require(len(audit.join(z)['canonical_positions'])==int(z['handling'] in m.ACTIONS[:2]),'Join')
            records.append((s['writer'],m.ACTIONS.index(z['handling']),m.visible(z,j)+m.history(past,z['open_at']),tagged(ww,z)))
            past.append(z)
    people,y,x,tag=map(np.asarray,zip(*records))
    require(len(x)==16855 and (tag>=0).sum()==15589,'Bind count')
    seed='SPOTLIGHT-writing-history1'
    ll=scores(x,y,people,seed)
    ref=m.losses(x,y,people,seed)
    ids,g=np.unique(people,return_inverse=True)
    require(np.allclose(np.stack([ll[g==i].mean(0) for i in range(len(ids))]),ref[:,1:]),'Cold or history changed')
    return ll,y,tag,g

def forecast(base,ix,prior,n):
    prob=base*(ix+n*prior)/prior
    return prob/prob.sum()

def fixture(u):
    ww=[dict(completed_ordinal=j,seconds=j,revised=False,pause_seconds=1) for j in range(6)]
    ww[-1]['revised']=True
    require(tagged(ww,dict(ordinal=5,open_at=5000))==1,'Leak')
    a=np.full(4,.25)
    require(np.allclose(forecast(a,4*a,a,1),a) and forecast(a,np.array([4,0,0,0]),a,1)[0]>.25,'Profile')
    return dict(strict=True,uniform=True)

def cross(y,g,mark,k,streak):
    sample=[]
    for person in np.unique(g):
        i=[np.flatnonzero((g==person)&(mark==v)) for v in (0,1)]
        if len(i[0])<=streak or len(i[1])<=k:continue
        ix=[i[0][:streak],i[1][:k]]
        end=max(z[-1] for z in ix)
        late=[z[z>end] for z in i]
        if min(map(len,late))==0:continue
        def counts(q):return np.stack([np.bincount(y[v],minlength=4) for v in q])
        sample.append((counts(ix),counts(late)))
    if len(sample)<11:return []
    ix,late=np.array(sample).transpose(1,0,2,3)
    folds=rng('menu-k',k,streak).permutation(len(ix))%5
    out=[]
    for f in range(5):
        tr=folds!=f
        pri=late[tr].sum(0)+1
        pri=pri/pri.sum(1,keepdims=True)
        for j in np.flatnonzero(~tr):
            cell=[]
            for a in range(2):
                for c in range(2):
                    def gain(i,h):
                        rate=forecast(pri[c],ix[i,a],pri[a],h)
                        return (late[i,c]@np.log(rate/pri[c]))/late[i,c].sum()
                    size=max([1,4,16,64,256],key=lambda h:sum(gain(i,h) for i in np.flatnonzero(tr)))
                    cell.append(gain(j,size))
            out.append(cell)
    return np.array(out)

def analyze(grid=False):
    ll,y,tag,g=layout()
    rows=[]; ci={}
    def put(name,v):
        v=np.asarray(v)
        if len(v)<11:return
        rows.append([name,float(v.mean()),'nats per menu'])
        ci[name]=np.quantile(rng(name).choice(v,(2000,len(v))).mean(1),[.025,.975]).tolist()
    for seconds in ([1,2,4,8] if grid else [2]):
        marks=np.where(tag<0,-1,(tag>=seconds).astype(int))
        label=f'{seconds}s '
        both=[]
        for j in np.unique(g):
            ix=[(g==j)&(marks==r) for r in (0,1)]
            if all(v.any() for v in ix):both.append([ll[v].mean(0) for v in ix])
        require(len(both)>=11,'Paired writers')
        both=np.array(both)
        rows.append([label+'paired writers',len(both),'writers'])
        for r,kind in enumerate(('streak','marked')):
            rows.append([label+kind+' menus',int((marks==r).sum()),'menus'])
            put(label+kind+' cold',both[:,r,0])
            put(label+kind+' gain',both[:,r,0]-both[:,r,1])
        put(label+'marked less streak cold',both[:,1,0]-both[:,0,0])
        put(label+'marked less streak gain',(both[:,1,0]-both[:,1,1])-(both[:,0,0]-both[:,0,1]))
        for k,s in ([(2,2),(4,4),(8,8)] if grid else [(4,4),(4,12)]):
            a=cross(y,g,marks,k,s)
            if len(a)<11:continue
            head=label+f'marked {k} streak {s} '
            rows.append([head+'writers',len(a),'writers'])
            for name,v in zip(('streak to streak','streak to marked','marked to streak','marked to marked'),a.T):
                put(head+name,v)
    return report('Do handling histories forecast differently after a pause or revision?', 'CoAuthor. Observed menu order within archived sessions.',
        'Replay the Week 14 held-writer cold and history forecasts. Compare writer means on complete five-word prefixes. In archive order use disjoint first regime menus for the four-action profile, later menus after both prefixes and training-writer smoothing in five folds. Intervals use 2,000 writer draws.',
        rows,'The revised flag can refer to later changes. Archive order between sessions need not be calendar order. Markers are descriptive and do not identify attention.',intervals=ci)

def run(u,d):return analyze()
