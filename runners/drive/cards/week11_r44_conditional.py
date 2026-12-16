"""Independent ordered-response replay for the Round 44 diary comparisons.

DESIGN CHECK (2026-12-15)
Lessons read: LESSONS L73 and L132 on score direction and refusal to
overstate a diagnostic. Gates, null/alternative/direction: under the null
no feature orders the answers. Under the alternative its coefficient
increases with higher answers. Failure direction: treating the five cut
points as independent people could narrow uncertainty and increase apparent
disagreement. Cluster their score vectors by person. Verdict bands per arm,
exhaustive: record interval membership in both directions for finite fits.
A failed fit gives no comparison. An agreement is not a new verdict.
"""
from pathlib import Path
import warnings

import numpy as np
from statsmodels.discrete import conditional_models as cm
from statsmodels.tools.sm_exceptions import ConvergenceWarning
from runners.stage14.common import filehash


def expand(y,x,stratum,person):
    # Keep only informative thresholds. Use first occurrence order to
    # match ConditionalLogit's score_grp order without exporting IDs.
    y=np.asarray(y)
    x=np.asarray(x,dtype=float)
    if not (np.all(np.isin(y,range(1,7))) and np.isfinite(x).all()):
        raise ValueError('Unexpected ordinal projection')
    sid=np.asarray(stratum,dtype=int)
    group=(5*sid[:,None]+np.arange(5)).ravel()
    binary=(y[:,None]>np.arange(1,6)).astype(int).ravel()
    ids=np.repeat(person,5)
    n=np.bincount(group)
    hits=np.bincount(group,weights=binary)
    good=((hits>0)&(hits<n))[group]
    group=group[good]
    ids=ids[good]
    unique,first,rev=np.unique(group,return_index=True,return_inverse=True)
    if not len(unique) or not np.array_equal(ids,ids[first][rev]):
        raise ValueError('Threshold stratum crossed people or had no information')
    return binary[good],np.repeat(x,5,axis=0)[good],group,ids[np.sort(first)]


def fit(y,x,stratum,person):
    b,z,g,owners=expand(y,x,stratum,person)
    model=cm.ConditionalLogit(b,z,groups=g)
    if len(owners)!=model._n_groups:
        raise ValueError('Inconsistent group order')
    with warnings.catch_warnings():
        warnings.simplefilter('error',ConvergenceWarning)
        res=model.fit(method='bfgs',maxiter=160,disp=False,gtol=1e-7)
    theta=np.asarray(res.params)
    bread=np.asarray(res.cov_params())
    _,pos=np.unique(owners,return_inverse=True)
    scores=np.zeros((pos.max()+1,z.shape[1]))
    for i,j in enumerate(pos):
        scores[j]+=model.score_grp(i,theta)
    if not np.allclose(model.score(theta),scores.sum(0),atol=1e-6):
        raise ValueError('Conditional scores failed to sum')
    se=np.sqrt(np.diag(bread@scores.T@scores@bread.T))
    if not (np.isfinite(theta).all() and np.isfinite(se).all() and np.all(se>0)):
        raise ValueError('Invalid conditional estimate')
    return theta,se,len(owners),len(scores)


def pins():
    # Nine of twelve matched pairs put the higher score at feature one.
    y=np.tile([1,6],12)
    x=np.r_[np.tile([0,1],9),np.tile([1,0],3)][:,None]
    ids=np.repeat(np.arange(12),2)
    t,s,groups,people=fit(y,x,ids,ids)
    assert groups==60 and people==12 and np.isclose(t[0],np.log(3),atol=1e-4)
    assert np.isclose(s[0],np.sqrt(1/9+1/3),atol=1e-4)
    return {p:filehash(p) for p in [Path(__file__),Path(cm.__file__)]}


def compare(y,x,stratum,ids,names,prior):
    if prior['void'] or len(y)!=prior['counts']['rows'] or set(names)!=set(prior['coef']):
        raise ValueError('Different columns or row count in replay')
    th,se,m,n=fit(y,x,stratum,ids)
    if n!=prior['counts']['clusters_in_pairs']:
        raise ValueError('Different informative people')
    cells={}
    for j,k in enumerate(names):
        prev=prior['coef'][k]
        lo,hi=th[j]-1.96*se[j],th[j]+1.96*se[j]
        cells[k]=dict(pairs=prev,conditional=dict(est=th[j],lo=lo,hi=hi),
            conditional_inside_pairs=bool(prev['lo']<=th[j]<=prev['hi']),
            pairs_inside_conditional=bool(lo<=prev['est']<=hi))
    return dict(people=n,informative_threshold_groups=m,cells=cells,decision='descriptive',
                limit='The likelihoods weight repeated answers differently. Agreement does not validate either model.')
