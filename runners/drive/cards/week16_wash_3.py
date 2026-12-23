"""Public volumetric branch of W16-WASH-3. No private task or case data.
DESIGN CHECK (2026-12-23)
Lessons read: LESSONS sections 2 through 5 and CONTROLS section 1.
Gates, null/alternative/direction: under the null parcel exchangeability
can produce false positive spatial overlap. Under the alternative an affine
reversal can bias a true association in the negative direction.
Verdict bands per arm, exhaustive: reject faults, suppress failed fields,
otherwise report only spatial descriptions with matched reference bands.
"""
import time
from pathlib import Path

import nibabel as nib
import numpy as np
import pandas as pd
from scipy.ndimage import map_coordinates
from scipy.sparse import load_npz, csr_matrix
from scipy.spatial import cKDTree

from runners.stage14.common import now, atomic, freeze, read, filehash
from . import (week16 as w, week16_audit as audit, week16_bank as bank,
               week16_wash_3_cal as cal, week16_support as support)
from .week15 import require, digest

PLAN=w.DESIGN/'WASH_3.md'
PET='hansen-receptor-atlas'
V7='neurosynth-v7'
TRACERS={
    'D1':['SCH23390_hc13_kaller'],
    'D2':['fallypride_hc49_jaworska','flb457_hc37_smith','flb457_hc55_sandiego'],
    'FDOPA':['fluorodopa_hc12_gomez'],
    'MU':['carfentanil_hc204_kantonen','carfentanil_hc39_turtonen'],
    '5HT1a':['way_hc36_savli'],
    'CB1':['FMPEPd2_hc22_laurikainen','omar_hc77_normandin'],
    '5HT2a':['alt_hc19_savli','cimbi_hc29_beliveau'],
    'VAChT':['feobv_hc18_aghourian_sum'],
    'M1':['lsn_hc24_naganawa'],
    'NAT':['MRB_hc77_ding']}
TERMS=('reward','fear','social interaction','default mode','sensory','salience')
PAIRS=(('reward','social interaction',('D1','FDOPA'),'MU'),
       ('fear','default mode',('5HT1a','CB1'),'5HT2a'),
       ('sensory','salience',('VAChT','M1'),'NAT'))


def checked(key):
    base=support.locate(key)
    files=read(support.manifest(key)[0])['files']
    paths={}
    for member in files:
        path=member['path']
        if key==cal.KEY and not any(path.endswith('/'+f) for f in (
            'Schaefer2018_400Parcels_17Networks_order_FSLMNI152_2mm.nii.gz',
            'reward_pFgA_z_FDR_0.01.nii.gz','fear_pFgA_z_FDR_0.01.nii.gz',
            'social_interaction_pFgA_z_FDR_0.01.nii.gz')):
            continue
        if key==PET and not path.endswith(('.nii','.nii.gz')):
            continue
        require(support.safe(path),'Unsafe public member')
        f=base/Path(path).relative_to(Path('open')/key)
        name=f.name.removesuffix('.gz').removesuffix('.nii')
        require(name not in paths and not f.is_symlink() and f.resolve(strict=True).is_relative_to(base),
                'Unsafe or duplicated input')
        paths[name]=(f,member)
    if key==PET:
        require(len(paths)==39,'Changed atlas inventory')
        paths={k+'_'+t:paths[k+'_'+t] for k,v in TRACERS.items() for t in v}
    if key==cal.KEY:
        require({p for p,_ in paths.values()}==set(cal.maps()),'Changed volume bank')
    if key==V7:
        require(len(paths)==4,'Changed term collection')
    for f,m in paths.values():
        require(f.stat().st_size==m['bytes'] and filehash(f)==m['sha256'],'Public source changed')
    return {name:f for name,(f,_) in paths.items()}


def inputs(u):
    keys=[cal.KEY,PET,V7]
    old=w.completed('WASH-3-cal')
    files=support.pinned(keys,[])
    public=[p for k in keys for p in checked(k).values()]
    return [PLAN,Path(cal.__file__),Path(bank.__file__),Path(nib.__file__),
            *audit.registered('WASH-bind',[p for p in files if p!=Path(support.__file__)]),
            *files,*public,*[old/n for n in ('CHECKS.json','RESULT.json','COMPLETE.json')]]


def norm(x):
    a=np.asarray(x,dtype=float)
    a=a-a.mean(axis=-1,keepdims=True)
    scale=np.linalg.norm(a,axis=-1,keepdims=True)
    require(np.isfinite(scale).all() and (scale>1.e-12).all(),'Empty spatial variation')
    return a/scale


def grid_coordinates():
    grid=nib.load(str(cal.maps()[0]))
    lab=np.asarray(grid.dataobj)
    require(lab.ndim==3 and np.array_equal(np.unique(lab),np.arange(401)),'Wrong label set')
    idx=np.where(lab>0)
    codes=lab[idx].astype(int)-1
    world=nib.affines.apply_affine(grid.affine,np.column_stack(idx))
    centers=np.column_stack([np.bincount(codes,weights=v)/np.bincount(codes) for v in world.T])
    require((centers[:200,0]<0).all() and (centers[200:,0]>0).all(),'Hemisphere reversal')
    return world,codes,centers


def regional(img,world,codes):
    z=nib.squeeze_image(img)
    require(z.ndim==3 and np.isfinite(z.affine).all(),'Invalid image')
    ijk=nib.affines.apply_affine(np.linalg.inv(z.affine),world)
    inside=((ijk>=0)&(ijk<=np.asarray(z.shape)-1)).all(axis=1)
    q=map_coordinates(z.get_fdata(dtype=np.float64),ijk.T,order=1,mode='constant',cval=0.)
    ok=inside&np.isfinite(q)
    count=np.bincount(codes)
    require(count.min()>0 and (np.bincount(codes,weights=ok)>0).all(),'No coverage for a parcel')
    values=np.bincount(codes,weights=np.where(ok,q,0.))/count
    return norm(values),int(ok.sum()),len(q)


def binary_peaks(centers,xyz,ids,n):
    # A peak may mark several parcels. Multiple peaks never add weight to a study.
    hits=cKDTree(xyz).query_ball_point(centers,10.,workers=1)
    lengths=[len(x) for x in hits]
    a=csr_matrix((np.ones(sum(lengths),dtype=np.int32),
                  (ids[np.concatenate(hits).astype(int)],np.repeat(np.arange(len(hits)),lengths))),
                 shape=(n,len(hits)))
    a.data[:]=1
    return a


def terms(centers):
    paths=checked(V7)
    def one(suffix):
        p,=[p for p in paths.values() if p.name.endswith(suffix)]
        return p
    ids=pd.read_table(one('metadata.tsv.gz'),usecols=['id','space'])
    coord=pd.read_table(one('coordinates.tsv.gz'),usecols=['id','x','y','z'])
    vocab=one('vocabulary.txt').read_text('utf8').splitlines()
    features=load_npz(one('features.npz')).tocsr()
    require(ids.id.is_unique and len(ids)==14371 and len(set(vocab))==len(vocab)
            and features.shape==(len(ids),len(vocab)) and not coord.isna().any().any()
            and np.array_equal(ids.id,coord.id.unique()),'Coordinate or feature misalignment')
    mni=ids.space.eq('MNI').to_numpy()
    index=pd.Index(ids.id[mni]).get_indexer(coord.id)
    active=index>=0
    n=int(mni.sum())
    require(n==10204,'Population mismatch')
    peaks=binary_peaks(centers,coord.loc[active,['x','y','z']].to_numpy(float),index[active],n)
    for word in TERMS:
        present=features[mni,vocab.index(word)].toarray().ravel()>0
        positive=int(present.sum())
        require(min(positive,n-positive)>=11,'Sparse term')
        y=peaks[present].mean(axis=0)-peaks[~present].mean(axis=0)
        yield word,norm(np.asarray(y).ravel()),positive,n-positive


def grid():
    for source,words,pairs in [('CANlab',TERMS[:3],PAIRS[:1]),('v7',TERMS,PAIRS)]:
        for word in words:
            yield source,word,None
        for a,b,left,right in pairs:
            yield source,a+' minus '+b,(a,b,left,right)


def targets(pair):
    if pair is None:
        return list(TRACERS)
    _,_,left,right=pair
    return ['mean '+' and '.join(left)+' minus '+right]


def fields(world,codes,centers):
    values={}
    coverage={}
    for word,path in zip(TERMS[:3],cal.maps()[1:],strict=True):
        z,n,t=regional(nib.load(str(path)),world,codes)
        values['CANlab',word]=z
        coverage['CANlab '+word]=[n,t]
    for word,y,pos,neg in terms(centers):
        values['v7',word]=y
        coverage['v7 '+word]=[pos,neg]
    for source,label,pair in grid():
        if pair:
            values[source,label]=norm(values[source,pair[0]]-values[source,pair[1]])
    return values,coverage


def profiles(world,codes):
    paths=checked(PET)
    values={}
    support_counts={}
    for receptor,tracers in TRACERS.items():
        block=[]
        for tracer in tracers:
            stem=receptor+'_'+tracer
            z,ok,n=regional(nib.load(str(paths[stem])),world,codes)
            support_counts[stem]=[ok,n]
            block.append(z)
        values[receptor]=norm(np.mean(block,axis=0))
    return values,support_counts

def tail(observed,reference):
    require(reference.shape==(1000,) and np.isfinite(reference).all(),'Incomplete field bank')
    return (1+int((np.abs(reference)>=abs(observed)).sum()))/1001


def null_panel(key,chol,i):
    rng=bank.stream('WASH-3 field',key,i)
    smooth=norm(rng.standard_normal((1002,len(chol)))@chol.T)
    dots=smooth[1:]@smooth[0]
    return tail(dots[0],dots[1:])


def compare(x,y,draws):
    pt=float(x@y)
    sample=draws@x
    lo,hi=np.quantile(sample,[.025,.975])
    return [pt,float(lo),float(hi),tail(pt,sample)]


def fixture(u):
    xyz=np.array([[0,0,0],[1,0,0],[2,0,0],[3,0,0]],float)
    # Intentionally reverse x and include the single trailing frame.
    affine=np.diag([-1.,1.,1.,1.])
    affine[0,3]=3.
    image=nib.Nifti1Image(np.arange(4,dtype=float).reshape(4,1,1,1),affine)
    x,ok,n=regional(image,xyz,np.array([0,0,1,1]))
    require(ok==n==4 and np.allclose(x,norm([2.5,.5])),'Affine or aggregation error')
    require(tail(1.,np.ones(1000))==1 and tail(1.,np.zeros(1000))==1/1001,'Tail tie')
    require(np.isclose(compare(x,-x,np.tile(x,(1000,1)))[0],-1),'Sign error')
    peaks=binary_peaks(xyz[[0,3]],np.array([[-10,0,0],[-9,0,0],[13,0,0]]),np.array([0,0,1]),2)
    require(np.array_equal(peaks.toarray(),np.eye(2)),'Repeated peak or boundary')
    require(len(list(grid()))==13 and sum(len(v) for v in TRACERS.values())==15,
            'Unexpected field roster')
    return dict(oracle=True,fields=13,panels=200,surrogates=1000,private=False)


def assemble(u,d,token,replay=False):
    old=read(w.completed('WASH-3-cal')/'RESULT.json')
    screen,=[row for row in old['rows'] if row['arm']=='spatial']
    require(old['qualified'] and screen['panels']==200 and
            screen['calls']<=screen['limit']==12,'Original calibration gate')
    def save(name,func):
        p=d/('cell-'+name+'.json')
        if not replay:
            value=func()
            freeze(p,dict(token=token,name=name,value=value,sha=digest(value)))
        record=read(p)
        data=record['value']
        require(record==dict(token=token,name=name,value=data,sha=digest(data)),'Checkpoint drift')
        return data
    def status(label,done):
        atomic(d/'STAGE.json',dict(at=now(),stage=label,completed=done,total=13,
                                 cpu_seconds=time.process_time()))
    if not replay:
        status('public fields',0)
        world,codes,centers=grid_coordinates()
        values,cover=fields(world,codes,centers)
        dist=cal.cdist(centers,centers)
    info=save('support',lambda:cover)
    gates={}
    roots={}
    for index,(source,label,pair) in enumerate(grid()):
        key=source+' '+label
        if not replay:
            status('shape control '+key,index)
            y=values[source,label]
            chol=np.linalg.cholesky(cal.variogram(dist,(y/y.std())[:,None]))
            roots[key]=chol
            for i in range(-3,0):
                null_panel(key,chol,i)
        def simulate():
            return [null_panel(key,chol,i) for i in range(200)]
        panels=save('null-'+str(index),simulate)
        require(len(panels)==200 and all(0<p<=1 for p in panels),'Incomplete controls')
        gates[key]=sum(p<.05 for p in panels)
    if not replay:
        status('atlas profiles',13)
        targets_by_name,coverage=profiles(world,codes)
    pet=save('atlas',lambda:coverage)
    rows=[]
    for i,(source,label,pair) in enumerate(grid()):
        key=source+' '+label
        def test():
            if gates[key]>12:
                return []
            y=values[source,label]
            draws=norm(bank.stream('WASH-3 observed',key,0).standard_normal((1000,len(y)))@roots[key].T)
            if pair:
                _,_,left,right=pair
                differences=norm(np.mean([targets_by_name[t] for t in left],axis=0)-targets_by_name[right])
                return [compare(differences,y,draws)]
            return [compare(targets_by_name[t],y,draws) for t in targets(pair)]
        estimates=save('comparison-'+str(i),test)
        require(len(estimates)==(0 if gates[key]>12 else len(targets(pair))),'Control bypass')
        rows.append(dict(key=key,calls=gates[key],estimates=estimates))
    return dict(sample=400,rows=rows,atlas=pet,support=info,retain=False,
        limit='Group templates from separate cohorts measure spatial overlap only. No private task data.')
