"""U12-c only. Forecast a later answer without admitting either gated learning claim."""
import numpy as np
from .week11_r44_common import op,summary,interval


def predict(x,y,initial,common,intercept):
    adaptive=initial.copy()
    fade=initial.copy()
    forecasts=[]
    for row,observed in zip(x,y):
        # Make the forecast before seeing this answer. The row supplied
        # here is the prior report, including at the early/late boundary.
        z=np.array([intercept+row@b for b in (adaptive,initial,fade)])
        forecasts.append(z)
        adaptive+=.05*(observed-z[0])*row/(1+row@row)
        fade+=.05*(common-fade)
    return np.array(forecasts)


def fixture():
    x=np.array([[1.],[1.],[1.]])
    a=predict(x,[2.,2.,2.],np.ones(1),np.zeros(1),0.)
    b=predict(x,[2.,20.,2.],np.ones(1),np.zeros(1),0.)
    assert np.array_equal(a[:2],b[:2]) and b[2,0]>a[2,0]
    assert (a[:,1]==1).all() and (np.diff(a[:,2])<0).all()


def run(u,d):
    if u!='U12-c':
        raise ValueError('Learning comparisons remain closed')
    from . import week11_r44_u12 as source
    f=source.frame(real=True)
    sizes=f.groupby(['pid','half']).size().unstack(fill_value=0)
    ok=sizes.index[sizes.min(axis=1)>=3]
    early=f.loc[f.pid.isin(ok) & f.half.eq(0)]
    # Both halves of the operator see the identical early training data.
    # No late report contributes to the scale, common fit, or shrinkage.
    x=early[source.FEATURES].to_numpy(float)
    y=early.int_pleasure.to_numpy(float)
    fit=op('weights').run(np.tile(y,2),np.vstack([x,x]),np.tile(early.pid.to_numpy(),2),
          np.repeat([0,1],len(y)),min_half=3,keep_people=True,B=20,n_shuffle=2,seed=0)['people']
    w=np.asarray(fit['w'][0])
    indices={int(k):j for j,k in enumerate(fit['id'])}
    losses=[]
    pairs=0
    for k,g in f.loc[f.pid.isin(ok)].groupby('pid',sort=False):
        train=g.loc[g.half.eq(0)]
        test=g.loc[g.half.eq(1)]
        x0=train[source.FEATURES].to_numpy(float)
        past=np.vstack([x0[-1:],test[source.FEATURES].to_numpy(float)[:-1]])
        z=(past-x0.mean(axis=0))/fit['scale']
        target=test.int_pleasure.to_numpy(float)
        forecast=predict(z,target,w+fit['delta'][0,0,indices[int(k)]],w,train.int_pleasure.mean())
        losses.append(np.abs(forecast-target[:,None]).mean(axis=0))
        pairs+=len(test)
    a=np.asarray(losses)
    assert len(a)==len(ok) and np.isfinite(a).all()
    rng=np.random.default_rng(0)
    boot=np.array([a[rng.integers(0,len(a),len(a))].mean(axis=0) for _ in range(2000)])
    cells={label:interval(a[:,i].mean(),boot[:,i]) for i,label in enumerate(('update','fixed','fade'))}
    summary(d,u,decision='descriptive',cells=cells,people=len(a),pairs=pairs,
            limit='The forecast uses the prior interaction. The fixed 0.05 update and decay rates are descriptive choices. Accuracy does not identify learning.')
