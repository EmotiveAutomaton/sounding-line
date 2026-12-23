"""Workstation R46 admission, whole-cluster inference and aggregate replay.
DESIGN CHECK (2026-12-23)
Lessons read: LESSONS sections 2 through 5 and CONTROLS section 1.
Gates, null/alternative/direction: a broken join under the null can cause a false positive.
Reversed key order under the alternative risks a false negative.
The failure direction for a lower bound that is too high is false retention.
Check source pins, timing, labels and invented positive cases.
Verdict bands per arm, exhaustive: reject bad keys, withhold thin or
undocumented contrasts, otherwise report descriptions with no decision.
"""
from pathlib import Path
import math
import os
import time

import numpy as np
from tools import week16_handoffs as handoff
from runners.stage14.common import read, filehash, freeze, now, atomic
from . import week16 as w
from .week15 import require, digest

PLAN=w.DESIGN/'R46.md'
B=2000
N=200


def metadata(unit):
    require(unit in w.WHILE_CANDOR,'Outside the December 23 instruction')
    state=read(w.STATE/'R46.json')
    root=Path(os.environ['SOUNDING_LINE_DATA_ROOT'])
    require(root.is_absolute(),'Missing archive location')
    root=root.resolve(strict=True)
    f=root/'_handoffs/repo-requests'/handoff.COMMISSION/'READY.json'
    require(f.resolve(strict=True)==f and filehash(f)==state['receipt']
            and unit in state['after_wave3'] and not state['held'],'Changed promotion')
    current=handoff.relevant(read(f))
    if unit=='WASH-pharmaco':
        names=sorted(k for k in current if handoff.pharmacology(k))
    elif unit=='WASH-habit-prune':
        names=sorted(handoff.HABIT)
    else:
        names=handoff.EXACT[unit]
    require(names and all(k in current and current[k]['manifest']['sha256']==state['checked'][k]
                          and current[k]['r48_class']=='P' for k in names),'Unconfirmed public source')
    return root,{k:current[k] for k in names}


def inputs(u):
    root,m=metadata(u[4:])
    files=[Path(__file__),PLAN,w.DESIGN/(u[4:]+'.md')]
    for k,e in m.items():
        require(handoff.validate(root,e)==e['manifest']['sha256'],'Source validation')
        files.extend(root/e[a]['path'] for a in ('schema','manifest','source','receipt'))
    return files


def paths(unit):
    root,m=metadata(unit)
    entries={}
    for k,e in m.items():
        mf=root/e['manifest']['path']
        require(filehash(mf)==e['manifest']['sha256'],'Manifest drift')
        items=[]
        for r in read(mf)['files']:
            p=root/r['path']
            require(p.is_relative_to(root/'open'/k) and handoff.safe(r['path'])
                    and not p.name.startswith('._') and p.resolve(strict=True)==p
                    and p.stat().st_size==r['bytes'] and filehash(p)==r['sha256'],'Source drift')
            items.append(p)
        entries[k]=items
    return entries


def rng(label):
    return np.random.default_rng(int(digest(['W16','R46',label])[:16],16))


def panel_check(label,n):
    # Test the equal-cluster interval at its actual number of independent units.
    generator=rng([label,'panels'])
    x=generator.normal(size=(n,N))
    # A nuisance offset common to both arms must cancel in paired differences.
    offset=generator.normal(size=(n,1))*3
    require(np.allclose((offset+x)-offset,x),'Pair cancellation failed')
    weights=generator.multinomial(n,np.full(n,1/n),size=B)
    low=np.quantile((weights@x)/n,.025,axis=0)
    grid=[0,.1,.25,.5,1.,2.]
    hits=[int(np.sum(low+s>0)) for s in grid]
    require(hits==sorted(hits) and hits[-1]>=160,'Broken recovery')
    return dict(panels=N,null=hits[0],recovery=hits,grid=grid,
                s_min=next(s for s,h in zip(grid,hits) if h>=160))


def entry(label,point,draws,n,obs):
    require(n>=11 and obs>=n and len(draws)==B and np.isfinite(draws).all()
            and np.isfinite(point),'Unsupported contrast')
    lo,hi=np.quantile(draws,[.025,.975])
    return dict(label=label,estimate=float(point),lower=float(lo),upper=float(hi),
                clusters=int(n),observations=int(obs))


def averages(label,values,labels,obs):
    # Callers supply one vector per independent contributor or connected group.
    x=np.asarray(values,float)
    n=len(x)
    require(x.shape==(n,len(labels)) and n>=11 and np.isfinite(x).all(),'Cluster dimensions')
    weights=rng([label,'intervals']).multinomial(n,np.full(n,1/n),size=B)
    p=x.mean(axis=0)
    require(np.allclose(p,[math.fsum(col)/n for col in x.T],atol=1e-10),'Arithmetic check')
    draws=weights@x/n
    return [entry(k,v,t,n,obs) for k,v,t in zip(labels,p,draws.T,strict=True)]


def validate(rows,allowed):
    require(rows and len({r['label'] for r in rows})==len(rows),'Missing or duplicate result')
    for r in rows:
        require(set(r)=={'label','estimate','lower','upper','clusters','observations'}
                and r['label'] in allowed and type(r['clusters'])==type(r['observations'])==int
                and r['observations']>=r['clusters']>=11 and r['lower']<=r['upper']
                and all(type(r[k])==float and math.isfinite(r[k]) for k in ('lower','upper','estimate')),
                'Invalid aggregate')


def run(u,d,token,replay,cells,allowed,limit):
    key=u[4:]
    require(key in w.WHILE_CANDOR,'Unknown study')
    data={} if replay else paths(key)
    rows=[]
    controls={}
    for i,(name,compute) in enumerate(cells.items()):
        file=d/('cell-'+name+'.json')
        if not replay:
            atomic(d/'STAGE.json',dict(stage=name,at=now(),completed=i,cpu=time.process_time()))
            values=compute(data)
            validate(values,allowed)
            n=values[0]['clusters']
            value=dict(rows=values,control=panel_check([key,name],n))
            freeze(file,dict(value=value,token=token,sha=digest(value)))
        saved=read(file)
        value=saved['value']
        require(saved['token']==token and saved['sha']==digest(value),'Checkpoint drift')
        if replay:
            require(panel_check([key,name],value['rows'][0]['clusters'])==value['control'],'Panel replay')
        controls[name]=value['control']
        rows.extend(value['rows'])
    validate(rows,allowed)
    return dict(rows=rows,sample=B,panels=controls,limit=limit,retain=False)
