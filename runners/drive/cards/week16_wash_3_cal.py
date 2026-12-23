"""Variogram-matched map calibration on the registered volume fallback.
DESIGN CHECK (2026-12-22)
Lessons read: LESSONS sections 3 to 5 and CONTROLS section 1.
Gates, null/alternative/direction: under the null and under the alternative
require complete records and intact clusters. Failure in either direction
can create a false positive by leakage or a false negative by mispairing.
Verdict bands per arm, exhaustive: withhold unsupported or ambiguous fields,
quarantine failed checks, otherwise apply the prespecified false-call and sensitivity bands.
"""
import numpy as np
import sys
from . import week16_bank as b
from .week15 import require


def assemble(u,d,token,replay=False):
    return b.run(u,d,token,replay,sys.modules[__name__])


def fixture(u):
    x=np.arange(48.)[:,None]
    a=variogram(cdist(x,x),np.sin(x/8))
    require(np.linalg.eigvalsh(a).min()>0,'Invalid field covariance')
    require(0<panel(-4,np.linalg.cholesky(a))['spatial']['point']<=1,'Invalid randomization tail')
    return b.fixture()


import nibabel as nib
from nibabel.processing import resample_from_to
from scipy.spatial.distance import cdist
from scipy.optimize import nnls
from . import week16_support as s

QUESTION='Does a spatially matched null prevent smooth maps from looking spuriously aligned?'
METHOD='The HCP task inventory has no cortical surface or label file. Use the volumetric branch with Schaefer parcels and the public CANlab reward, fear and social maps. Fit a nonnegative mixture of Gaussian variogram ranges. Compare 1,000 surrogate field correlations with a naive parcel shuffle.'
LIMIT='These simulated fields match the public volume fallback. They neither qualify a grayordinate projection nor measure receptor occupancy.'
NULLS={'spatial':12}
DOSES={}
SENSITIVITY=None
KEY='canlab-public-maps'


def maps():
    return [s.raw(KEY,'Atlases_and_parcellations/2018_Schaefer_Yeo_multires_cortical_parcellation/Schaefer2018_400Parcels_17Networks_order_FSLMNI152_2mm.nii.gz')]+[
        s.raw(KEY,'CANlab_Meta_analysis_maps/2016_Neurosynth_Wager_SocAffective/'+k+'_pFgA_z_FDR_0.01.nii.gz')
        for k in ('reward','fear','social_interaction')]


def inputs(u):
    return s.pinned([KEY],maps()+[s.Path(nib.__file__)])


def variogram(dist,fields):
    # The isotropic variogram is a nonnegative mixture, hence a valid covariance.
    i,j=np.triu_indices(len(dist),1)
    bin_id=np.floor(dist[i,j]/6).astype(int)
    n=np.bincount(bin_id)
    support=n>=25
    def average(x):
        return np.bincount(bin_id,weights=x)[support]/n[support]
    y=.5*np.mean((fields[i]-fields[j])**2,axis=1)
    kernels=[np.eye(len(dist))]+[np.exp(-.5*(dist/r)**2) for r in (8,16,24,40,60)]
    design=np.column_stack([average(1-v[i,j]) for v in kernels])
    a,_=nnls(design,average(y))
    require(a.sum()>0,'Empty variogram')
    return sum(w*v for w,v in zip(a/a.sum(),kernels))+np.eye(len(dist))*1.e-6


def prepare():
    atlas,*images=maps()
    grid=nib.load(str(atlas))
    label=np.asarray(grid.dataobj).astype(int)
    idx=np.where(label>0)
    keys=label[idx]-1
    n=np.bincount(keys)
    require(len(n)==400 and min(n)>0,'Incomplete cortical atlas')
    def region(x):
        return np.bincount(keys,weights=x)/n
    xyz=nib.affines.apply_affine(grid.affine,np.column_stack([region(v) for v in idx]))
    fields=[]
    for f in images:
        img=resample_from_to(nib.load(str(f)),grid,order=1)
        a=region(np.nan_to_num(np.asarray(img.dataobj)[idx]))
        require(a.std()>0,'Missing variation')
        fields.append((a-a.mean())/a.std())
    cov=variogram(cdist(xyz,xyz),np.column_stack(fields))
    return np.linalg.cholesky(cov)


def panel(i,chol):
    rng=b.stream('WASH3','matched fields',i)
    n=len(chol)
    x=chol@rng.normal(size=n)
    x=(x-x.mean())/np.linalg.norm(x-x.mean())
    bank=rng.normal(size=(1001,n))@chol.T
    bank-=bank.mean(axis=1,keepdims=True)
    bank/=np.linalg.norm(bank,axis=1,keepdims=True)
    corr=np.abs(bank@x)
    p=(1+(corr[1:]>=corr[0]).sum())/1001
    naive=rng.permuted(np.broadcast_to(bank[0],(1000,n)),axis=1)
    plain=(1+(np.abs(naive@x)>=corr[0]).sum())/1001
    return {'spatial':dict(**b.observed(p,p<.05),naive=float(plain),naive_call=bool(plain<.05))}
