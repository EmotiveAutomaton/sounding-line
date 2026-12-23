"""Wave 3 canonical-view comparison on already qualified paired measurements.
DESIGN CHECK (2026-12-22)
Lessons read: LESSONS sections 2 through 5 and CONTROLS section 1.
Gates, null/alternative/direction: under the null and under the alternative
mixing a group between folds biases the gain in the positive direction.
Under the null of independent views, extra directions should not pay.
Smooth correlated views can still have real predictive rank. Calling
them discrete states would be a false positive.
Under the alternative a stronger view should beat both rivals, while
unsupported ranks bias held prediction in the negative direction.
Verdict bands per arm, exhaustive: withhold failed or missing controls,
describe unsupported gains and retain only a gain clearing both tests.
"""
import numpy as np
from . import week16_rank as rank, week16_bank as bank, week16_speech_2_cal as calibration
from .week15 import require


def eligible(rows):
    by={row['arm']:row for row in rows}
    require(len(rows)==len(by) and set(by)==set(calibration.NULLS)|set(calibration.DOSES),
            'Missing or repeated rank arm')
    for label,row in by.items():
        require(row['panels']==200 and type(row['calls']) is int and 0<=row['calls']<=200 and
                row['limit']==calibration.NULLS.get(label),'Rank arm threshold changed')
    methods={}
    for name in rank.METHODS:
        labels=[k for k in calibration.NULLS if k.startswith(name+' K')
                or (name=='energy minima' and k.startswith('energy K'))]
        require(len(labels)==(24 if name=='energy minima' else 12),'Incomplete method gate')
        methods[name]=all(by[k]['calls']<=calibration.NULLS[k] for k in labels)
    return methods


def basis(x,y):
    """Fit the calibrated canonical projection without touching the prediction fold."""
    mu=x.mean(axis=0)
    a=x-mu
    centered=y-y.mean(axis=0)
    wx=rank.whitening(a)
    cross=wx@a.T@centered@rank.whitening(centered)
    axes,s,_=np.linalg.svd(cross,full_matrices=False)
    supported=int(np.sum(s>s[0]*max(cross.shape)*np.finfo(float).eps))
    require(supported>=2,'Fewer than two shared directions')
    return mu,wx@axes[:,:min(supported,max(rank.GRID))]


def predict(train,target,test):
    # The projected predictors have training mean zero. A change of the
    # response origin must shift predictions by the same amount in every arm.
    origin=target.mean(axis=0)
    w=np.linalg.solve(train.T@train+np.eye(train.shape[1]),train.T@(target-origin))
    return origin+test@w


def candidates(x,y,train,test):
    mean,projection=basis(x[train],y[train])
    a=(x[train]-mean)@projection
    b=(x[test]-mean)@projection
    for k in rank.GRID:
        if k<=projection.shape[1]:
            yield k,predict(a[:,:k],y[train],b[:,:k])


def within(values,group):
    _,codes=np.unique(group,return_inverse=True)
    return np.bincount(codes,weights=values)/np.bincount(codes)


def choose(x,y,group,fold,*,inner_count=4):
    """Use only the occupied folds of the registered outer training split."""
    losses={k:[] for k in rank.GRID}
    splits=np.unique(fold)
    require(inner_count in (3,4) and len(splits)==inner_count,'Incomplete inner folds')
    for f in splits:
        test=fold==f
        for k,pred in candidates(x,y,~test,test):
            loss=np.mean((y[test]-pred)**2,axis=1)
            losses[k].append(within(loss,group[test]))
    curves={k:np.concatenate(v) for k,v in losses.items() if len(v)==len(splits)}
    best=min(curves,key=lambda k:curves[k].mean())
    error=curves[best]
    threshold=error.mean()+error.std(ddof=1)/np.sqrt(len(error))
    return min(k for k,v in curves.items() if v.mean()<=threshold),tuple(curves)


def outer(x,y,group,fold,f,plain=None,*,inner_count=4):
    test=fold==f
    train=~test
    require(test.any(),'No held observations')
    k,grid=choose(x[train],y[train],group[train],fold[train],inner_count=inner_count)
    predictions=dict(candidates(x,y,train,test))
    require(set(grid)<=predictions.keys(),'Inconsistent outer rank support')
    variance=y[train].var(axis=0)
    require(np.all(variance>0),'Constant training target')
    def loss(pred):
        return .5*np.mean((y[test]-pred)**2/variance,axis=1)
    selected=loss(predictions[k])
    diff={'rank2':loss(predictions[2])-selected}
    if plain is not None:
        center=plain[train].mean(axis=0)
        features=plain-center
        require(np.linalg.matrix_rank(features[train])==2,'Invalid plain baseline')
        diff['valence_arousal']=loss(predict(features[train],y[train],features[test]))-selected
    return k,grid,diff


def compare(rows,x,y,group,fold,person,plain=None,*,cluster_plan=None):
    """Unique disjoint groups. Reject crossed designs and ambiguous contributor keys."""
    require(eligible(rows)['canonical views'],'Canonical method did not qualify')
    n=len(x)
    require(all(a.ndim==2 and len(a)==n and np.isfinite(a).all() for a in [x,y])
            and min(x.shape[1],y.shape[1])>=2,'Invalid measurements')
    require(plain is None or (plain.shape==(n,2) and np.isfinite(plain).all()),'Plain shape')
    require(n>0 and all(a.shape==(n,) and a.dtype.kind in 'ui' for a in [group,fold,person])
            and set(fold)<=set(range(5)) and min(group.min(),person.min())>=0,'Invalid grouping')
    owners,routed={},{}
    for p,g,f in zip(person,group,fold):
        require(owners.setdefault(p,g)==g and routed.setdefault(g,f)==f,'Split cluster')
    require(len(owners)>=11,'Too few people')
    # Preserve the complete source assignment. An intrinsically empty bin
    # may be skipped only with an independent pre-filter cluster manifest.
    occupied=sorted(set(routed.values()))
    if cluster_plan is None:
        require(len(occupied)==5,'Invalid grouping')
    else:
        require(cluster_plan==routed and len(occupied)>=4,'Changed cluster manifest')
    gains={'rank2':np.zeros(n)}
    if plain is not None:
        gains['valence_arousal']=np.zeros(n)
    selected=[]
    supported=[]
    for f in occupied:
        k,grid,parts=outer(x,y,group,fold,f,plain,inner_count=len(occupied)-1)
        selected.append(k)
        supported.append(grid)
        for key,part in parts.items():
            gains[key][fold==f]=part
    results={}
    for key,v in gains.items():
        by_group=within(v,group)
        results[key]=bank.paired(by_group,np.arange(len(by_group)),bank.stream('SPEECH-2','clusters',0))
    retain=(plain is not None and any(k>2 for k in selected)
            and all(v['point']>=.005 and v['lo']>0 for v in results.values()))
    return dict(selected=selected,supported=supported,comparisons=results,retain=retain,
                people=len(owners),groups=len(routed))
