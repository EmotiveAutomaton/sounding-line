"""Matched SVD axes on identical context panels with curved geometry controls."""
from pathlib import Path
import numpy as np
from scipy.optimize import linear_sum_assignment
from scipy.stats import norm
from runners.stage14.common import atomic,freeze,read
from .week14 import DESIGN,rng,require,report
from . import week14_diary as base
RANKS=(1,2,3,4,5,6,8,10,12)

def inputs(u):
    return {**base.inputs(u),Path(base.__file__):None,DESIGN/'DEPTH.md':None}

def profiles(cell,y,half):
    groups=cell+64*half
    n=np.bincount(groups,minlength=128).reshape(2,64)
    s=np.stack([np.bincount(groups,weights=v,minlength=128) for v in y.T],1).reshape(2,64,-1)
    pop=s.sum(1)/n.sum(1)[:,None]
    # Empty cells contribute exactly zero centered information.
    return (s-n[:,:,None]*pop[:,None,:])/(10+n[:,:,None])

def compare(z):
    _,s,v=np.linalg.svd(z,full_matrices=False)
    dot=v[0]@v[1].T
    out=[]
    for k in RANKS:
        m=dot[:k,:k]
        i,j=linear_sum_assignment(-abs(m))
        scores=np.abs(m[i,j])
        scores[(s[0,i]<1e-8)|(s[1,j]<1e-8)]=0
        angle=np.degrees(np.arccos(np.clip(np.linalg.svd(m,compute_uv=False)[-1],0,1)))
        out.append([np.median(scores),angle,np.sum(scores==0)])
    return out

def fixture(u):
    z=rng('test').normal(size=(64,14))
    require(min(r[0] for r in compare(np.stack([z,z])))>.99999,'Self match')
    require(compare(np.zeros((2,64,14)))[-1][2]==12,'Collapsed')
    return dict(same=True,collapsed=True)

def run(u,d):
    features,targets=base.t.columns('0057')
    f=base.di.interactions('0057',[*features,*targets]).dropna(subset=[*features,*targets])
    f=f[f.groupby('id').id.transform('size')>=6]
    x=f[features].to_numpy(float)
    y=f[targets].to_numpy(float)
    p=np.unique(f.id,return_inverse=True)[1]
    n=int(p.max()+1)
    require((len(y),n,y.shape[1])==(37997,1429,14),'Changed shape')
    cell=((x>3.5)@(2**np.arange(6))).astype(int)
    halves=np.array([rng(u,'split',j).permutation(n)[p]%2 for j in range(100)],dtype=np.int8)
    def sweep(y):
        return np.median([compare(profiles(cell,y,h)) for h in halves],axis=0)
    obs=sweep(y)
    cuts=np.array([norm.ppf([(v<=i).mean() for i in range(1,6)]) for v in y.T])
    a=(x-x.mean(0))/x.std(0)
    results=[]
    for dim in (1,2):
        controls=[]
        for j in range(200):
            g=rng(u,'world',dim,j)
            eta=np.tanh(a@g.normal(size=(6,dim))/np.sqrt(6))
            raw=np.column_stack([eta,eta**2])@g.normal(size=(dim*2,14))
            raw+=g.normal(size=(n,1))[p]+g.normal(size=(len(x),1))*.4+g.normal(size=y.shape)
            raw=(raw-raw.mean(0))/raw.std(0)
            synthetic=np.column_stack([np.searchsorted(cuts[i],raw[:,i])+1 for i in range(14)])
            controls.append(sweep(synthetic)[:,0])
            if (j+1)%10==0:
                freeze(d/f'worlds-{dim}-{j+1}.json',dict(values=np.array(controls[-10:]).tolist()))
                atomic(d/'progress-splits.json',dict(done=(dim-1)*200+j+1,total=400))
        results.append(np.asarray(controls))
    rows=[['People',n,'respondents'],['Reports',len(y),'interactions'],['Observed binary contexts',len(np.unique(cell)),'cells']]
    for i,k in enumerate(RANKS):
        for label,val in zip(('matched cosine','largest angle in degrees','collapsed axes'),obs[i]):
            rows.append([f'Rank {k} '+label,float(val),'median across 100 splits'])
        for dim,r in enumerate(results,1):
            rows.append([f'Rank {k} null {dim} at or above .85',int((r[:,i]>=.85).sum()),'of 200 worlds'])
    return report('How reproducible are anonymous linear response directions?', '0057 complete interaction panel with six or more observations. Two person halves per assignment.',
        'Match sign-invariant centered output axes by optimal assignment on 64 contexts. Repeat nine sizes on 100 person splits in each of 200 curved worlds per dimension. Preserve marginal ordinal cutpoints with common and person noise.',rows,
        'A repeatable axis need not be a distinct corner. These worlds do not reproduce every missingness or role process. No archetype or channel count is inferred.')
