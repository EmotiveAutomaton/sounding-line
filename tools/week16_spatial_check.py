"""Check WASH-3 via full-grid interpolation and an independent peak join.
DESIGN CHECK (2026-12-23)
Lessons read: LESSONS sections 2 through 5 and CONTROLS section 1.
Gates, null/alternative/direction: a positive result can follow from repeated
peaks under the null or a negative result from reversed axes under the alternative.
Verdict bands per arm, exhaustive: require exact support and direction plus
numeric agreement or stop publication. No new scientific comparison.
"""
from pathlib import Path
from time import process_time, time_ns

import nibabel as nib
from nibabel.processing import resample_from_to
import numpy as np
import pandas as pd
from scipy.sparse import load_npz, coo_matrix
from scipy.ndimage import mean
from scipy.stats import zscore
from scipy.spatial import cKDTree

from runners.drive.cards import week16_wash_3 as card, week16 as w
from runners.drive.cards.week15 import require
from runners.stage14.common import now, read, filehash, freeze


def verify():
    start=process_time()
    root=w.completed('WASH-3')
    result=read(root/'RESULT.json')
    review=read(root/'RESERVATION.json')['review']
    pinned=read(w.STATE/'reviews'/review['review'])['pins']
    require(all(filehash(f)==pinned[str(f.resolve())] for f in card.inputs(None)),'Source change')
    atlas,*maps=card.cal.maps()
    image=nib.load(str(atlas))
    voxels=image.get_fdata()
    region=np.arange(1,401)
    def volume(f):
        im=nib.load(str(f))
        src=nib.Nifti1Image(im.get_fdata().squeeze(),im.affine)
        v=resample_from_to(src,image,order=1).get_fdata()
        return zscore(mean(np.nan_to_num(v),voxels,region))
    def unit(v):
        return zscore(v)/20.
    tracers=card.checked(card.PET)
    atlas_by_name={k:unit(sum(volume(tracers[k+'_'+t]) for t in group))
                   for k,group in card.TRACERS.items()}
    terms={('CANlab',t):unit(volume(f)) for t,f in zip(card.TERMS,maps)}
    indices=np.stack([mean(a,voxels,region) for a in np.indices(voxels.shape)],axis=1)
    centers=nib.affines.apply_affine(image.affine,indices)
    v7=card.checked(card.V7)
    def path(suffix):
        p,=[p for p in v7.values() if p.name.endswith(suffix)]
        return p
    meta=pd.read_table(path('metadata.tsv.gz'),usecols=['id','space'])
    focus=pd.read_table(path('coordinates.tsv.gz'),usecols=['id','x','y','z'])
    meta['column']=np.arange(len(meta))
    meta=meta[meta.space=='MNI'].reset_index(drop=True)
    meta['r']=np.arange(len(meta))
    peaks=focus.merge(meta,on='id',validate='many_to_one')
    hit=cKDTree(centers).sparse_distance_matrix(cKDTree(peaks[['x','y','z']]),10.,output_type='coo_matrix')
    observed=coo_matrix((np.ones(hit.nnz),(hit.row,peaks.r.to_numpy()[hit.col])),
                        shape=(400,len(meta))).tocsr().astype(bool)
    words=path('vocabulary.txt').read_text(encoding='utf8').splitlines()
    tf=load_npz(path('features.npz')).tocsc()
    for word in card.TERMS:
        flag=tf[:,[words.index(word)]].toarray().ravel()[meta.column]>0
        require([flag.sum(),(~flag).sum()]==result['support']['v7 '+word],'Term denominator')
        terms['v7',word]=unit(np.asarray(observed[:,flag].mean(1)-observed[:,~flag].mean(1)).ravel())
    count=0
    for i,((src,name,pair),row) in enumerate(zip(card.grid(),result['rows'],strict=True)):
        null=read(root/f'cell-null-{i}.json')['value']
        calls=sum(p<.05 for p in null)
        require(calls==row['calls'] and len(null)==200 and row['key']==src+' '+name,'Panel gate')
        if calls>12:
            require(not row['estimates'],'Failed profile disclosed')
            continue
        if pair:
            a,b,(j,k),l=pair
            profiles=[unit(atlas_by_name[j]+atlas_by_name[k]-2*atlas_by_name[l])]
            y=unit(terms[src,a]-terms[src,b])
        else:
            profiles=list(atlas_by_name.values())
            y=terms[src,name]
        chol=np.linalg.cholesky(card.cal.variogram(card.cal.cdist(centers,centers),zscore(y)[:,None]))
        draws=card.bank.stream('WASH-3 observed',row['key'],0).normal(size=(1000,400))
        fields=zscore(chol@draws.T,axis=0)
        for x,reported in zip(profiles,row['estimates'],strict=True):
            r=np.corrcoef(x,y)[0,1]
            ref=zscore(x)@fields/400
            lo,hi=np.percentile(ref,[2.5,97.5])
            p=(1+sum(np.abs(ref)>=abs(r)))/1001
            require(np.allclose([r,lo,hi,p],reported,rtol=0,atol=1.e-7),'Spatial reconstruction mismatch')
            count+=1
    cpu=process_time()-start
    record=dict(at=now(),unit='W16-WASH-3',verified=True,profiles=13,estimates=count,
                cpu_seconds=cpu,source=filehash(Path(__file__)),terminal=filehash(root/'COMPLETE.json'))
    freeze(w.STATE/'inspections'/('spatial-'+str(time_ns())+'.json'),record)
    print('Verified spatial profiles',record['profiles'],'estimates',count,'CPU',cpu)


if __name__=='__main__':
    verify()
