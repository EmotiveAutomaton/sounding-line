"""HARD first plays, calculated from the original numeric task projection.

DESIGN CHECK. LESSONS sections 2 to 5. Under exact reproduction a fixed
player split gives the same rounded rate gap or prediction gain. A disparity
of either sign at three places fails agreement. Fixed-seed player selection
is repeated exactly. Independent bootstrap intervals never decide the check.
Synthetic controls cover the rating clock, tied rates, reversed signs,
the endpoint threshold, a constant scale and a positive prediction gain.
"""
from pathlib import Path
import numpy as np
from runners.stage14.common import read
from . import week12 as w, week12_inventory as inv
from .week11_r44_common import summary

MD = 'SL-MD1'
FULL = 'S15-W8-ADP1-R48-c1'
TRIM = 'S15-W8-ADP1-R48-c2'
KEYS = {FULL, TRIM, MD}
RATES = np.arange(1, 19) / 20


def source(bound):
    key, leg, _, ref, pins, public, _ = bound
    if leg not in ('replay','halves') or key not in KEYS or read(public)['aggregate']['decision'] != 'kept':
        raise ValueError('Invalid replay')
    if key != MD and ref['name'] != ('all_players' if key==FULL else 'endpoint_sensitivity'):
        raise ValueError('Panel mismatch')
    task, = [p for p in pins if p.name == 'task.npz']
    verified = task.with_name('VERIFIED.json')
    meta = read(verified)
    if (verified not in pins or not meta['verified'] or meta['task_sha256'] != pins[task]
            or meta['first_plays_checked'] != 42380):
        raise ValueError('First-play verification mismatch')
    return task


def design(bound):
    from .week12_hard import LIST
    source(bound)
    key, _, fit, _, pins, public, review = bound
    return w.plan(fit['source'], pins, [LIST], 7200, 3.5 if key==MD else 2.,
                  [Path(__file__), Path(inv.__file__), public, review])


def clock(p):
    mask = np.isfinite(p[:,:,9])
    if not mask[:,0].all() or not (mask.sum(axis=1)==12).all():
        raise ValueError('Unbound rating clock')
    slots = np.where(mask)[1].reshape(len(p),12)
    y = p[:,:,9][mask].reshape(len(p),12)
    if y.min()<0 or y.max()>100:
        raise ValueError('Rating scale')
    return y, np.column_stack((np.zeros(len(p),int),slots[:,1:]+1))


def keep(y):
    return ((y==0)|(y==100)).sum(axis=1) <= 3


def signals(p):
    risk = p[:,:,6]
    expected = .5*(p[:,:,3]+p[:,:,4])
    error = risk*(p[:,:,7]-expected)
    return p[:,:,2]*(1-risk), expected*risk, np.maximum(error,0), np.minimum(error,0)


def history(signal, after, rates):
    # Project trial impulses directly onto the rating times by lag.
    lag = after[:,:,None] - np.arange(1,31)
    table = np.vstack((rates**np.arange(30)[:,None], np.zeros(len(rates))))
    kernel = table[np.where(lag>=0, lag, 30)]
    return np.einsum('nt,nrti->nri',signal,kernel)


def moments(p, baseline=None, rates=RATES, gain=False):
    y, t = clock(p)
    certain, ev, pos, neg = signals(p)
    base = rates if baseline is None else np.array([baseline])
    c, e = [history(x,t,base) for x in (certain,ev)]
    if baseline is not None:
        x = np.concatenate([c,e,y[:,:,None],history(pos,t,rates),history(neg,t,rates)],axis=2)
        x -= x.mean(axis=1,keepdims=True)
        return x.swapaxes(1,2) @ x
    z = history(pos+neg,t,rates)
    if not gain:
        x = np.stack([c,e,z,np.broadcast_to(y[:,:,None],z.shape)],axis=3).swapaxes(1,2)
        x -= x.mean(axis=2,keepdims=True)
        return x.swapaxes(2,3) @ x
    scale = y[:,:10].std(axis=1,ddof=1)
    valid = scale>1e-12
    level = np.c_[np.zeros(len(p)),np.cumsum(p[:,:,7],axis=1)]
    balance = np.take_along_axis(level,t,axis=1)
    y = y[valid]/scale[valid,None]
    x = np.stack([c[valid],e[valid],z[valid]] + [np.broadcast_to(a[:,:,None],z[valid].shape)
                 for a in [t[valid],balance[valid],y]],axis=3).swapaxes(1,2)
    x -= x[:,:,:10].mean(axis=2,keepdims=True)
    return np.stack([a.swapaxes(2,3) @ a for a in (x[:,:,:10],x[:,:,10:])],axis=2)


def best_base(stats):
    terms = stats[...,:-1,-1]
    beta = np.linalg.solve(stats[...,:-1,:-1],terms[...,None])[...,0]
    return np.argmax(np.sum(beta*terms,axis=-1),axis=-1)


def asymmetry(g, rates=RATES):
    # Remove both nuisance histories once, then optimize the single
    # signed-surprise coefficient separately for each candidate pair.
    proj = np.linalg.solve(g[:,:2,:2],g[:,:2,2:])
    resid = g[:,2:,2:] - g[:,2:,:2] @ proj
    m = len(rates)
    xx = resid[:,1:,1:]
    d = np.diagonal(xx,axis1=1,axis2=2)
    variance = d[:,:m,None] + d[:,None,m:] + 2*xx[:,:m,m:]
    cross = resid[:,1:1+m,0,None] + resid[:,None,1+m:,0]
    if not (variance>0).all():
        raise ValueError('Undefined surprise combination')
    index = (cross**2/variance).reshape(len(g),-1).argmax(axis=1)
    return rates[index%m]-rates[index//m]


def prediction(g):
    train = g[:,:,0]
    # Select the common rate on the first ten ratings without balance.
    core = train[:,:,:4,:4]
    rhs = train[:,:,:4,5]
    fit = np.linalg.solve(core,rhs[...,None])[...,0]
    select = np.argmax((rhs*fit).sum(axis=2),axis=1)
    chosen = g[np.arange(len(g)),select]
    losses = []
    for width in (4,5):
        beta = np.linalg.solve(chosen[:,0,:width,:width],chosen[:,0,:width,5,None])[...,0]
        residual = np.zeros((len(beta),6))
        residual[:,:width] = -beta
        residual[:,5] = 1.
        losses.append(np.einsum('ni,nij,nj->n',residual,chosen[:,1],residual))
    if (losses[0]<=0).any():
        raise ValueError('No comparison error')
    return 1-losses[1]/losses[0]


def resample(parts, fn, seed):
    # Store each symmetric cross-product once per player and candidate.
    m = parts.shape[-1]
    upper = np.triu_indices(m)
    packed = parts[...,upper[0],upper[1]].copy()
    n = len(parts)
    matrix = packed.reshape(n,-1)
    rng = np.random.default_rng(seed)
    draws = [fn(parts.sum(axis=0,keepdims=True))]
    for _ in range(40):
        weights = np.array([np.bincount(rng.integers(n,size=n),minlength=n) for _ in range(50)],float)
        flat = (weights @ matrix).reshape((50,)+packed.shape[1:])
        totals = np.empty((50,)+parts.shape[1:])
        totals[...,upper[0],upper[1]] = flat
        totals[...,upper[1],upper[0]] = flat
        draws.append(fn(totals))
    return np.concatenate(draws)


def pieces(p):
    for first in range(0,len(p),384):
        yield p[first:first+384]


def calculate(plays, key, membership=None):
    # Keep the original seed assignment on the full roster, then intersect
    # each development and scoring set with the requested key-defined half.
    def selected(index):
        return index if membership is None else index[membership[index]]
    if key == MD:
        main = plays[np.sort(selected(np.random.default_rng(20261107).permutation(len(plays))[5000:]))]
        bank = np.concatenate([moments(piece,gain=True) for piece in pieces(main)])
        if membership is not None:
            return len(bank),prediction(bank.sum(axis=0,keepdims=True))[0]
        return len(bank), resample(bank,prediction,451811)
    train, test = np.split(np.random.default_rng(2026112708).permutation(len(plays)),[int(.7*len(plays))])
    train,test=selected(train),selected(test)
    if key == TRIM:
        eligible = keep(clock(plays)[0])
        train, test = train[eligible[train]], test[eligible[test]]
    gram = sum(moments(x).sum(axis=0) for x in pieces(plays[np.sort(train)]))
    rate = RATES[best_base(gram)]
    bank = np.concatenate([moments(x,rate) for x in pieces(plays[np.sort(test)])])
    if membership is not None:
        return len(bank),asymmetry(bank.sum(axis=0,keepdims=True))[0]
    return len(bank), resample(bank,asymmetry,451812)


def fixture():
    rng = np.random.default_rng(956)
    p = np.zeros((64,30,10))
    p[:,:,9] = np.nan
    slots = np.array([0,3,5,8,10,13,15,18,20,23,26,29])
    p[:,slots,9] = 50.
    p[:,:,2:5] = rng.normal(size=(len(p),30,3))
    p[:,:,6] = rng.integers(2,size=(len(p),30))
    p[:,:,7] = rng.normal(size=(len(p),30))
    y,t = clock(p)
    assert not len(moments(p,gain=True))
    y[0,:3] = 100
    y[1,:4] = 0
    assert keep(y)[:2].tolist()==[True,False]
    rates = np.array([.2,.5,.8])
    signs = signals(p)
    def scalar(x,r):
        state = np.zeros((len(p),31))
        for j in range(30):
            state[:,j+1] = state[:,j]*r+x[:,j]
        return np.take_along_axis(state,t,axis=1)
    assert np.allclose(history(signs[0],t,rates)[:,:,1],scalar(signs[0],.5))
    common = scalar(signs[0],.5)+scalar(signs[1],.5)
    for a,b in ((.2,.8),(.8,.2),(.5,.5)):
        p[:,slots,9] = 50+common+scalar(signs[2],a)+scalar(signs[3],b)
        g = moments(p,.5,rates).sum(axis=0,keepdims=True)
        assert np.isclose(asymmetry(g,rates)[0],b-a)
    assert best_base(moments(p,rates=rates).sum(axis=0))==1
    balance = np.c_[np.zeros(len(p)),np.cumsum(p[:,:,7],axis=1)]
    # Equal training spread makes the planted coefficient common after
    # the original per-player standardization of ratings.
    observed = np.take_along_axis(balance,t,axis=1)
    p[:,:,7] /= observed[:,:10].std(axis=1,ddof=1)[:,None]
    balance = np.c_[np.zeros(len(p)),np.cumsum(p[:,:,7],axis=1)]
    p[:,slots,9] = 50+np.take_along_axis(balance,t,axis=1)
    g = moments(p,rates=rates,gain=True).sum(axis=0,keepdims=True)
    assert np.isclose(prediction(g)[0],1.)
    p[:,slots,9]=50+common+scalar(signs[2],.2)+scalar(signs[3],.8)
    parts=[calculate(p,FULL,np.arange(len(p))%2==j) for j in (0,1)]
    assert sum(n for n,_ in parts)==20 and all(n and value>0 for n,value in parts)
    return dict(pre_task=True,signs=True,scale=True,constant=True,gain=True,disjoint_holdout=True)


def run(bound,u,d,classify):
    key, leg, _, ref, _, _, _ = bound
    with np.load(source(bound),allow_pickle=False) as bundle:
        plays = bundle['first']
        if leg=='halves':
            players=bundle['first_person']
    if plays.shape[:2] != (42380,30):
        raise ValueError('First-play roster')
    if leg=='halves':
        from .week12_hard import half
        if players.shape!=(len(plays),) or len(np.unique(players))!=len(plays):
            raise ValueError('First play does not identify one row per player')
        group=np.array([half(int(x)) for x in players])
        total=ref['people']
        rows=[dict(label='Filed estimate',val=ref['estimate'],iv=ref['interval'],n=total,unit='players',obs=total*12)]
        for j in (0,1):
            n,point=calculate(plays,key,group==j)
            if not n or not np.isfinite(point):
                raise ValueError('Unsupported player half')
            rows.append(dict(label='Player half '+str(j),val=point,n=n,obs=n*12,unit='players'))
        if sum(r['n'] for r in rows[1:])!=total:
            raise ValueError('Original scored players were not partitioned exactly')
        kept=all(np.sign(r['val'])==np.sign(ref['estimate']) for r in rows[1:])
        sample=('Exclude the original 5,000 exploratory players and constant training ratings.' if key==MD else
                'Keep the original development and test memberships.'+
                (' Exclude players with more than three endpoint ratings.' if key==TRIM else ''))
        method=('Select the rate on the first ten ratings in each half and estimate error reduction from reward balance on the last two.' if key==MD else
                'Refit the development rate within each half and estimate negative minus positive surprise rate on the corresponding test players.')
        summary(d,u,source='Rutledge et al., Great Brain Experiment. CC0. Dryad doi:10.5061/dryad.prr4xgxkk.',
                sample=sample,method=method,decision='sign kept' if kept else 'sign changed',
                basis='Hash the original player key by the first SHA-256 byte. Compare signs only.',
                limit='Both halves use the same short game and rating scale. Only the first play enters.',
                quantities=rows)
        return
    n, values = calculate(plays,key)
    if n!=ref['people'] or len(values)!=2001 or not np.isfinite(values).all():
        raise ValueError('Incomplete first-play replay')
    if key == MD:
        sample = 'Exclude the 5,000 exploratory players by the original seed and omit constant training ratings.'
        method = ('Select a fading rate on each player’s first ten ratings pooled across players. '
                  'Compare squared error on the last two ratings with and without accumulated reward. '
                  'Report the reduction divided by baseline error. Refit the rate on every draw.')
    else:
        sample = 'Use the original 70 percent development split and score the remaining players.'
        if key==TRIM:
            sample += ' Exclude more than three ratings at either endpoint combined in both sets.'
        method = ('Fix the reward and expected value rate from development. On the held-out players, '
                  'remove both histories and select the two surprise rates with one shared slope. '
                  'Report the negative rate less the positive rate. Refit both rates on every draw.')
    size = dict(n=n, unit='players', obs=n*12)
    summary(d,u,source='Rutledge et al., Great Brain Experiment. CC0. Dryad doi:10.5061/dryad.prr4xgxkk.',
            sample=sample,method=method,
            decision='reproduces' if classify(values[0],ref['estimate'],False) else 'differs',
            basis='The original split was fixed by seed. Agreement uses three decimal places. The new 95% interval draws whole players 2,000 times.',
            limit='The same short game and bounded rating scale are used again. Agreement checks the calculation only.',
            quantities=[dict(label='Filed estimate',val=ref['estimate'],iv=ref['interval'],**size),
                        dict(label='Independent replay',val=values[0],iv=np.quantile(values[1:],[.025,.975]),**size)])
