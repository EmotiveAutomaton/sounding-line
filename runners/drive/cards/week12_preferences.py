"""Independent check of the Jester split-half profile correlation.

DESIGN CHECK. LESSONS sections 2 through 5. Under identical computation
the pooled correlation agrees to three decimals. A difference in either
direction fails reproduction. Test item and rater effects with sparse
exposure, reversal and constant profiles. Never drop a constant rater.
"""
from pathlib import Path
import numpy as np

from runners.stage14.common import read
from . import week12 as w, week12_inventory as inv
from .week11_r44_common import summary


def source(bound):
    key, leg, _, _, pins, public, _ = bound
    if key!='SL-CA5r' or leg not in ('replay','halves') or read(public)['aggregate']['decision']!='kept':
        raise ValueError('Unregistered topic comparison')
    index, = [p for p in pins if p.name=='RATINGS_INDEX.json']
    topics, = [p for p in pins if p.name=='TOPICS.json']
    paths = [index.parent/item['file'] for item in read(index)['chunks']]
    if not paths or len(set(paths))!=len(paths) or set(paths)!={p for p in pins if p.suffix=='.npy'}:
        raise ValueError('Incomplete rating shards')
    return paths, topics


def design(bound):
    from .week12_hard import LIST
    source(bound)
    _, _, fit, _, pins, public, review = bound
    return w.plan(fit['source'],pins,[LIST],1200,1.5,
                  [Path(__file__),Path(inv.__file__),public,review])


def profile(y, weights):
    # Alternate projections instead of the historical matrix inverse.
    mask = np.isfinite(y)
    count = mask.sum(axis=1,keepdims=True)
    items = mask.sum(axis=0)
    if not count.all() or np.isinf(y).any():
        raise ValueError('Missing rater half')
    residual = np.where(mask, y, 0.).astype(float)
    for _ in range(500):
        residual -= mask*(residual.sum(axis=1,keepdims=True)/count)
        residual -= mask*(residual.sum(axis=0)/np.maximum(1,items))
        if np.max(abs(residual.sum(axis=1))/count[:,0])<1e-13:
            break
    else:
        raise ValueError('Item and rater effects did not converge')
    if np.max(abs(residual.sum(axis=0))/np.maximum(1,items))>1e-10:
        raise ValueError('Item residual')
    residual[abs(residual)<1e-10]=0
    return (residual@weights)/(mask.astype(float)@weights)


def correlations(y,weights):
    if (weights.shape!=(y.shape[1],8) or not np.isfinite(weights).all()
            or (weights<=0).any()):
        raise ValueError('Topic projection differs')
    a,b=[profile(y[:,i::2],weights[i::2]) for i in (0,1)]
    a-=a.mean(axis=1,keepdims=True)
    b-=b.mean(axis=1,keepdims=True)
    scales=np.linalg.norm(a,axis=1)*np.linalg.norm(b,axis=1)
    return np.divide(np.einsum('ij,ij->i',a,b),scales,
                     out=np.zeros(len(a)),where=scales>1e-18)


def fixture():
    topics=np.repeat(.1+np.eye(8),2,axis=0)
    additive=np.add.outer(np.arange(8.),np.arange(16.))
    additive[0,:4]=np.nan
    additive[2,7:12]=np.nan
    assert np.array_equal(correlations(additive,topics),np.zeros(8))
    x=np.repeat(np.eye(8),2,axis=1)
    assert np.allclose(correlations(x,topics),1)
    x[:,1::2]*=-1
    assert np.allclose(correlations(x,topics),-1)
    x[0,1::2]=np.nan
    try:
        correlations(x,topics)
    except ValueError:
        pass
    else:
        raise AssertionError('Missing half was accepted')
    return dict(additive=True,positive=True,reversal=True,missing=True)


def run(bound,u,d,classify):
    _, _, fit, ref, _, _, _ = bound
    paths,topics=source(bound)
    y=np.concatenate([np.load(p,allow_pickle=False) for p in paths])
    if y.shape!=(ref['people'],150):
        raise ValueError('Rater or item count differs')
    if bound[1]=='halves':
        from .week12_hard import half
        weights=np.asarray(read(topics)['weights'],float)
        mask=np.array([half(i) for i in range(len(y))])
        rows=[dict(label='Filed estimate',n=len(y),unit='raters',val=ref['estimate'],iv=ref['interval'])]
        for j in (0,1):
            vals=correlations(y[mask==j],weights)
            if not np.isfinite(vals).all() or len(vals)!=sum(mask==j):
                raise ValueError('Missing rater')
            rows.append(dict(label='Rater half '+str(j),val=vals.mean(),n=len(vals),unit='raters'))
        kept=all(np.sign(z['val'])==np.sign(ref['estimate']) for z in rows[1:])
        summary(d,u,source=fit['source']+'.',sample='All raters with both item halves in the pinned rating matrix.',
                method='Refit rater and joke effects within each group, separately by odd and even item positions. Average within-rater correlations of eight topic profiles, retaining constants as zero.',
                decision='sign kept' if kept else 'sign changed',
                basis='Use the first SHA-256 byte of the original zero-based rating row, the anonymous rater key. Compare signs only.',
                limit='Both groups rated items from the same collection and share the topic definitions.',quantities=rows)
        return
    scores=correlations(y,np.asarray(read(topics)['weights'],float))
    n=len(scores)
    if not np.isfinite(scores).all():
        raise ValueError('Undefined correlation')
    point=scores.mean()
    rng=np.random.default_rng(451823)
    draws=[scores[rng.integers(n,size=n)].mean() for _ in range(2000)]
    summary(d,u,source=fit['source']+'.',sample='All original raters with both item halves.',
            method='Split jokes by odd and even positions. Remove rater and joke effects separately in each half by alternating mean subtraction on observed ratings. Average residuals using the eight fixed topic weights. Take each person’s correlation across topics and average over raters, retaining constant profiles as zero.',
            decision='reproduces' if classify(point,ref['estimate'],False) else 'differs',
            basis='Agreement uses the mean rounded to three decimal places. The independent 95% interval draws whole raters 2,000 times from the fitted profiles.',
            limit='Both fits use the same jokes and lexical weights. They cannot establish whether preferences transfer to new material.',
            quantities=[dict(label='Filed estimate',n=n,unit='raters',val=ref['estimate'],iv=ref['interval']),
                        dict(label='Independent replay',n=n,unit='raters',val=point,iv=np.quantile(draws,[.025,.975]))])
