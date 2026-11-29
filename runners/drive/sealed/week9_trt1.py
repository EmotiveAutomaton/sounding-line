"""Five registered TP72 comparisons on one previously released author roster."""
import csv
import hashlib
import heapq
import importlib
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

import numpy as np
from independent_release import Entry
from runners.drive.cards.week6_sealed_support_v1 import SealedFailure, write_tables
from runners.drive.sealed import r48_forms, week7_tmp1_shell as shell
from runners.drive.sealed import week8_dp_source as dp, week8_tmp2_source as dj, week8_tmp4 as census

CELLS=(('Extraversion','respect_composite'),('Agreeableness','connection_composite'),('Openness','curiosity'),
       ('Conscientiousness','order_savings_serenity'),('Neuroticism','worry'))


def first_rounds(rows,roster,k):
    """Keep only k texts per writer after the source's frozen exclusion and ID rules."""
    heaps={p:[] for p in roster}
    for author,ident,_,text,_ in rows:
        key=int.from_bytes(hashlib.sha256(ident.encode()).digest(),'big')
        heap=heaps[author]
        if len(heap)<k:
            heapq.heappush(heap,(-key,ident,text))
        elif key < -heap[0][0]:
            heapq.heapreplace(heap,(-key,ident,text))
    if any(len(heap)!=k for heap in heaps.values()):
        raise SealedFailure(12,'Registered common roster unavailable')
    return {a:[text for _,_,text in sorted(h,key=lambda v:(-v[0],v[1]))] for a,h in heaps.items()}


def ranks(x,weights):
    """Midranks within each whole-author resample, including repeated and tied values."""
    order=np.argsort(x,kind='stable')
    starts=np.flatnonzero(np.r_[True,np.diff(x[order])!=0])
    mass=np.add.reduceat(weights[:,order],starts,axis=1)
    mid=np.cumsum(mass,axis=1)-mass/2
    inverse=np.empty(len(order),int)
    inverse[order]=np.cumsum(np.r_[True,np.diff(x[order])!=0])-1
    return mid[:,inverse]


def rho(x,y,w):
    rx,ry=ranks(x,w),ranks(y,w)
    rx-=np.sum(w*rx,axis=1,keepdims=True)/w.sum(axis=1,keepdims=True)
    ry-=np.sum(w*ry,axis=1,keepdims=True)/w.sum(axis=1,keepdims=True)
    den=np.sqrt(np.sum(w*rx**2,axis=1)*np.sum(w*ry**2,axis=1))
    return np.divide(np.sum(w*rx*ry,axis=1),den,out=np.full(len(w),np.nan),where=den>0)


def scored(means,odd,even,panels,frozen,directions):
    arrays=[panels.project(x[:,:384],x[:,384:],directions) for x in (means,odd,even)]
    names=list(frozen.names)
    out=[]
    for _,kind in CELLS:
        if kind in names:
            out.append([v[:,names.index(kind)] for v in arrays])
        else:
            idx=[names.index(tag) for tag in panels.GROUPS[kind]]
            loc=arrays[0][:,idx].mean(axis=0)
            scale=arrays[0][:,idx].std(axis=0)
            if np.any(scale==0):
                raise SealedFailure(12,'Registered comparison unavailable')
            out.append([((v[:,idx]-loc)/scale).mean(axis=1) for v in arrays])
    return out


def estimates(means,odd,even,traits,panels,frozen):
    weights=panels.weights(len(traits))
    one=weights[:1]
    trained=scored(means,odd,even,panels,frozen,frozen.directions('trained',0))
    rots=[]
    for k in range(200):
        cells=scored(means,odd,even,panels,frozen,frozen.directions('rot',k))
        rots.append([rho(v[0],traits[:,i],one)[0] for i,v in enumerate(cells)])
    bands=np.quantile(rots,[.025,.975],axis=0)
    rows=[]
    for i,(x,a,b) in enumerate(trained):
        draws=np.concatenate([rho(x,traits[:,i],w) for w in np.array_split(weights,32)])
        if not np.isfinite(draws).all() or not np.isfinite(bands[:,i]).all():
            raise SealedFailure(12,'Registered comparison unavailable')
        half=rho(a,b,one)[0]
        if not np.isfinite(half):
            raise SealedFailure(12,'Registered split unavailable')
        corrected=2*half/(1+half) if half>0 else 0.
        low,high=np.quantile(draws[1:],[.025,.975])
        rows.append(dict(cell=i+1,n=len(traits),estimate=float(draws[0]),lower=float(low),upper=float(high),
                    rotation_lower=float(bands[0,i]),rotation_upper=float(bands[1,i]),
                    split_half=float(half),ceiling=float(np.sqrt(corrected))))
    return rows


def release(rows,roster,universe,known):
    entries=[Entry(row,roster) for row in rows]
    # Fixed in advance. All forms keep the identical roster; no substitution of people.
    summary={k:rows[0][k] for k in ('cell','n','estimate','lower','upper')}
    return r48_forms.choose({'fine':[(1,'comparisons',entries)],'coarse':[(1,'comparisons',entries[:2])],
                             'summary':[(1,'comparisons',[Entry(summary,roster)])]},universe,known)


def run(root,out,config):
    if config['target']:
        shell.check_image()
    layout={'payload'} if config['fixture'] else {'payload','projection'}
    if root.is_symlink() or {f.name for f in root.iterdir()}!=layout:
        raise SealedFailure(13,'Registered source layout differs')
    payload=root/'payload'
    shell.verify_bundle(payload,config['payload'])
    sys.path.insert(0,str(payload))
    try:
        panels=importlib.import_module('panels')
        hist=importlib.import_module('history')
        if any(Path(m.__file__).resolve().parent!=payload.resolve() for m in (panels,hist)):
            raise SealedFailure(13,'Reader pin differs')
        with TemporaryDirectory() as tmp:
            work=Path(tmp)
            if config['fixture']:
                from runners.drive.sealed.week8_tp72_fixture import histories
                rootdata,pins=histories(work,importlib.import_module('made'))
            else:
                rootdata,pins=root/'projection',config['files']
            dj.verify(rootdata,pins)
            clean=work/'clean'
            universe,groups=dp.repair(rootdata,pins,work,clean)
            roster=frozenset(groups['kept'])
            history=census.forms(universe,groups)
            if not config['fixture'] and (history!=config['historical_counts'] or len(roster)!=868):
                raise SealedFailure(12,'Registered common roster unavailable')
            known=[frozenset(groups['profiles']),roster]
            known.extend(frozenset(groups[dp.MEASURES[r['measure']-1]]) for r in history.get('counts',[]))
            excluded=set(json.loads((clean/'excluded_communities.json').read_bytes()))
            with (clean/'traits.csv').open(newline='',encoding='utf8') as stream:
                profiles={r['author']:[float(r[t]) for t,_ in CELLS] for r in csv.DictReader(stream)}
            if set(profiles)!=roster:
                raise SealedFailure(12,'Registered common roster unavailable')
            order=sorted(roster)
            texts=first_rounds(hist.eligible_rows(clean,roster,excluded,set()),roster,5)
            frozen=panels.Frozen()
            cache=hist.VectorCache(frozen)
            sums=np.zeros((len(order),2,768))
            for i,person in enumerate(order):
                block=texts.pop(person)
                encoded=cache.get(block)
                for j,t in enumerate(block):
                    a,b=encoded[t]
                    sums[i,j%2,:384]+=a
                    sums[i,j%2,384:]+=b
            traits=np.array([profiles[p] for p in order])
            rows=estimates(sums.sum(axis=1)/5,sums[:,0]/3,sums[:,1]/2,traits,panels,frozen)
            write_tables(out,release(rows,roster,universe,known))
    finally:
        sys.path.remove(str(payload))
