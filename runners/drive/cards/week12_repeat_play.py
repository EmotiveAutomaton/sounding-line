"""Week 12 independent adjacent-play estimates from the frozen projection.

DESIGN CHECK. LESSONS 2 to 5. Three-decimal agreement for deterministic
estimates. Never repair a gap by bridging an unsupported completed game.
Use centered design directions for the response-noise calculation and
within-player cross-products for carryover. No imported study operator.
"""
from pathlib import Path
import numpy as np

from runners.stage14.common import read
from . import week12 as w, week12_inventory as inv
from .week11_r44_common import summary

KEYS=('SL-TR1-carry','SL-TR1')


def one(pins, name):
    path,=[p for p in pins if p.name==name]
    return path


def inputs(pins):
    path=one(pins,'PROJECTION.json')
    manifest=read(path)
    if read(one(pins,'CALIBRATION_GATE.json'))['selected_method']!='sampling':
        raise ValueError('Different registered correction')
    blocks=[path.parent/name for name in manifest['blocks']]
    if len(set(blocks))!=len(blocks) or set(blocks)!={p for p in pins if p.suffix=='.npz'}:
        raise ValueError('Projection membership changed')
    for p in blocks:
        if read(p.with_suffix('.sha256.json'))!={'binding':manifest['binding'],'sha256':pins[p]}:
            raise ValueError('Projection binding changed')
    return blocks


def design(bound):
    from .week12_hard import LIST
    _,leg,fit,_,pins,public,review=bound
    if leg not in ('replay','early','halves') or read(public)['aggregate']['decision']!='kept':
        raise ValueError('Registered replay required')
    extra=[p.with_suffix('.sha256.json') for p in inputs(pins)]
    if leg!='replay':
        pins={**pins,TASK:TASK_SHA}
    return w.plan(fit['source'],pins,[LIST],1800,2.5,[public,review,Path(__file__),Path(inv.__file__),*extra])


def support(x,y,person,attempt):
    if x.shape!=y.shape or x.shape[1]!=12:
        raise ValueError('Expected twelve ratings')
    def eligible(v):
        return np.isfinite(v).all(1)&(np.sum((v-v.mean(1,keepdims=True))**2,axis=1)>1e-12)
    full=eligible(x)&np.isfinite(y).all(1)
    good=full&eligible(x[:,:6])&eligible(x[:,6:])
    order=np.lexsort((attempt,person))
    linked=person[order][1:]==person[order][:-1]
    if (np.diff(attempt[order].astype(float))[linked]<=0).any():
        raise ValueError('Duplicate attempt')
    use=linked&good[order[:-1]]&good[order[1:]]
    return full,order[:-1][use],order[1:][use]


def carry(luck,start,person,left,right):
    idx=person[left]
    assert np.array_equal(idx,person[right])
    n=int(person.max())+1
    def total(v):return np.bincount(idx,weights=v,minlength=n)
    count=np.bincount(idx,minlength=n)
    def deviations(values):return values-(total(values)/np.maximum(1,count))[idx]
    a=deviations(luck[left]); b=deviations(start[right])
    sums=total(a*a); cross=total(a*b)
    valid=(count>=2)&(sums>1e-12)
    return np.column_stack((cross*valid,sums*valid)),int(valid.sum())


def play_stats(x,y):
    dx=x-x.mean(axis=1,keepdims=True)
    norm=np.linalg.norm(dx,axis=1)
    direction=dx/norm[:,None]
    signed=np.einsum('ij,ij->i',direction,y)
    residual=y-y.mean(axis=1,keepdims=True)-signed[:,None]*direction
    m=x.shape[1]
    q=np.empty((len(x),m))
    q[:,0]=1.
    for t in range(1,m):
        q[:,t]=2*np.einsum('ij,ij->i',direction[:,t:],direction[:,:-t])
    past=residual[:,:-1]
    moments=np.column_stack(((past*residual[:,1:]).sum(1),(past**2).sum(1)))
    return signed/norm, (residual**2).sum(1)/norm**2, q, moments


def errors(phi, scaled, q):
    # The fitted intercept and centered slope are orthogonal. Their two
    # covariance projections give the trace removed from the residual space.
    m=q.shape[1]
    powers=np.power(phi,np.arange(m))
    intercept=1.+2.*(powers[1:]@np.arange(m-1,0,-1))/m
    slope=q@powers
    dof=m-intercept-slope
    if (dof<=0).any():raise ValueError('Ill-conditioned residual model')
    return scaled*slope/dof


def corrected(a,b,ea,eb,counts):
    n=counts.sum()
    a=a-(a@counts)/n
    b=b-(b@counts)/n
    def spread(z,noise):
        v=(z*z)@counts-(n-1)*(noise@counts)/n
        if v<=0:raise ValueError('Nonpositive corrected variance')
        return v
    return ((a*b)@counts)/np.sqrt(spread(a,ea)*spread(b,eb))


TASK=w.SHEET.parents[4]/'results/phase_2_4_stage_15/raw/drive-week5-20261107/MD-source.h1/output/task.npz'
TASK_SHA='6b64993bf3335eaa819bf9ecd896b0a405267ae4691b38795a0e0077653cd221'


def original_keys(person,attempt,day):
    # Reconstruct the ordinal before the repeat-play roster was compacted.
    with np.load(TASK,allow_pickle=False) as data:
        key=data['person']
        idx=np.lexsort((data['counter'],key))
        ok=data['repeat_eligible']
        size=np.bincount(key)
        take=idx[(size[key[idx]]>=2)&(np.bincount(key,weights=~ok)[key[idx]]==0)]
        codes,dense=np.unique(key[take],return_inverse=True)
        if not (np.array_equal(person,dense) and np.array_equal(attempt,data['counter'][take])
                and np.array_equal(day,data['day'][take],equal_nan=True)):
            raise ValueError('Game crosswalk mismatch')
    return codes


def calendar(person,day):
    if not np.isfinite(day).all():
        raise ValueError('Unbound play day')
    # Use complete integer days on the registered study clock. Do not
    # treat two times on a single study day as distinct days.
    groups=np.full(len(day),-1)
    order=np.argsort(person,kind='stable')
    for idx in np.split(order,np.flatnonzero(np.diff(person[order]))+1):
        days,ordinal=np.unique(np.floor(day[idx]),return_inverse=True)
        if len(days)>=2:
            groups[idx]=(ordinal>=(len(days)+1)//2).astype(int)
    return groups


def by_part(bound,u,d,x,y,person,attempt,luck,day,full,l,r):
    from .week12_hard import half
    key,leg,fit,ref,_,_,_=bound
    keys=original_keys(person,attempt,day)
    timing=leg=='early'
    group=calendar(person,day) if timing else np.array([half(int(k)) for k in keys])[person]
    # Select links only after forming the original adjacency. A gap, an
    # unsupported play or a split boundary can never create a new pair.
    eligible=[(group[l]==j)&(group[r]==j) for j in (0,1)]
    if timing:
        shared=np.intersect1d(person[l[eligible[0]]],person[l[eligible[1]]])
        group[~np.isin(person,shared)]=-1
    q=[dict(label='Filed estimate',val=ref['estimate'],iv=ref['interval'],
            n=ref['people'],obs=ref['observations'],unit='players')]
    labels=('Earlier days','Later days') if timing else ('Player half zero','Player half one')
    for j,label in enumerate(labels):
        use=eligible[j]&(group[l]==j)
        left,right=l[use],r[use]
        if not len(left):
            raise ValueError('No pairs in split')
        if key==KEYS[0]:
            grouped,informative=carry(luck,y[:,0],person,left,right)
            xy,xx=grouped.sum(0)
            if xx<=0:
                raise ValueError('No within-player variation')
            value=xy/xx
        else:
            keep=full&(group==j)
            gain,scale,corr,moments=play_stats(x[keep],y[keep])
            cross,var=moments.sum(0)
            err=errors(np.clip(cross/var,-.95,.95),scale,corr)
            index=np.cumsum(keep)-1
            a,b=index[left],index[right]
            value=corrected(gain[a],gain[b],err[a],err[b],np.ones(len(left)))
        if not np.isfinite(value):
            raise ValueError('Undefined slope')
        q.append(dict(label=label,n=len(np.unique(person[left])),unit='players',obs=len(left),val=value))
    if not timing and any(sum(item[k] for item in q[1:])!=q[0][k] for k in ('n','obs')):
        raise ValueError('Incomplete player split')
    same=all(np.sign(item['val'])==np.sign(ref['estimate']) for item in q[1:])
    basis=('Split distinct integer days on the saved game clock within each player, giving a middle day to the earlier part. Keep players with adjacent pairs on both sides. Discard links crossing the boundary.' if timing else
           'Group by the first SHA-256 byte of the player ordinal before repeat-player filtering.')
    method=('Predict the next play’s initial rating from preceding total luck within player. Only players with repeated pairs and varying preceding luck identify the slope.' if key==KEYS[0] else
            'Estimate recent-luck slopes per play. Refit the pooled residual autocorrelation in each subset and remove estimated sampling noise from adjacent-play slope variances.')
    summary(d,u,source=fit['source'],sample='Returning players in the verified phone-game projection. Retain original adjacent completed plays with support in both halves of each play.',
            method=method,basis=basis+' Compare signs only.',decision='sign kept' if same else 'sign changed',
            limit='These are observed plays. Missing attempts and changes in play conditions can affect both estimates.',quantities=q)


def fixture():
    given=calendar(np.array([0,0,0,0,1,1]),np.array([2.2,2.8,3.1,9.2,5.2,5.8]))
    assert given.tolist()==[0,0,0,1,-1,-1]
    x=np.tile(np.arange(12.),(5,1))
    x[1,:6]=0
    y=x*2+1
    full,l,r=support(x,y,np.array([0,0,0,0,1]),np.array([1,2,3,5,1]))
    assert l.tolist()==[2] and r.tolist()==[3] and full.all()
    gain,scale,q,_=play_stats(x,y)
    assert np.allclose(gain,2) and np.allclose(errors(.4,scale,q),0)
    noise=np.random.default_rng(51).normal(size=y.shape)
    _,scale,q,_=play_stats(x,y+noise)
    for phi in (-.3,0.,.7):
        corr=phi**np.abs(np.subtract.outer(np.arange(12),np.arange(12)))
        check=[]
        for v,z in zip(x,y+noise):
            a=np.column_stack([np.ones(12),v])
            inv=np.linalg.pinv(a)
            proj=np.eye(12)-a@inv
            check.append(np.sum((proj@z)**2)/np.trace(proj@corr)*(inv@corr@inv.T)[1,1])
        assert np.allclose(errors(phi,scale,q),check)
    stat,n=carry(np.array([2.,4.,1.,7.]),np.array([1.,7.,3.,9.]),np.zeros(4,int),
                 np.arange(3),np.arange(1,4))
    assert n==1 and np.isclose(stat[0,0]/stat[0,1],-2)
    a=np.arange(4.)
    assert np.isclose(corrected(a,-a,a*0,a*0,np.ones(4)),-1)
    return dict(no_bridge=True,nonconsecutive=True,noise_matrix=True,negative_slope=True)


def run(bound,u,d,classify):
    key,_,fit,ref,pins,_,_=bound
    pieces={k:[] for k in ('x','y','person','counter','total_luck')}
    days=[]
    for path in inputs(pins):
        with np.load(path,allow_pickle=False) as z:
            if bound[1]!='replay':
                days.append(z['day'])
            for k,values in pieces.items():
                values.append(z[k])
    x,y,person,attempt,luck=[np.concatenate(v) for v in pieces.values()]
    x,y,luck=x.astype(float),y.astype(float),luck.astype(float)
    full,l,r=support(x,y,person,attempt)
    n=len(np.unique(person[r]))
    if (len(r),n)!=(ref['observations'],ref['people']):
        raise ValueError('Original repeat support differs')
    population=int(person.max())+1
    if not np.array_equal(np.unique(person),np.arange(population)):
        raise ValueError('Unexpected player indices')
    if bound[1]!='replay':
        return by_part(bound,u,d,x,y,person,attempt,luck,np.concatenate(days),full,l,r)
    rng=np.random.default_rng(451826)
    if key==KEYS[0]:
        stats,informative=carry(luck,y[:,0],person,l,r)
        def estimate(weights):
            xy,xx=weights@stats
            if xx<=0:raise ValueError('No within-player support')
            return xy/xx
        method=('Predict the next play’s first rating from total luck in the preceding play after removing each player’s mean. '
                f'{informative:,} players have repeated pairs and varying preceding luck.')
        limit='Missing attempts may separate the completed plays. Co-occurring changes are uncontrolled.'
    else:
        gain,scale,q,moments=play_stats(x[full],y[full])
        ix=np.cumsum(full)-1
        first,second=ix[l],ix[r]
        ids=person[full]
        previous=person[l]
        def estimate(weights):
            cross,variance=weights[ids]@moments
            if variance<=0:raise ValueError('No lagged variation')
            phi=np.clip(cross/variance,-.95,.95)
            err=errors(phi,scale,q)
            return corrected(gain[first],gain[second],err[first],err[second],weights[previous])
        cross,variance=moments.sum(axis=0)
        if not np.isclose(np.clip(cross/variance,-.95,.95),read(one(pins,'NOISE.json'))['phi'],rtol=0,atol=1e-9):
            raise ValueError('Lagged residual estimate changed')
        method=('Fit the response to recent luck within each play. Correlate the slopes of adjacent completed plays, '
                'subtracting estimated sampling noise from both variances. Refit the lag-one error correlation on each draw.')
        limit='The correction assumes a common residual correlation. The replay shares the original task and projection.'
    point=estimate(np.ones(population))
    draws=[estimate(np.bincount(rng.integers(population,size=population),minlength=population).astype(float))
           for _ in range(2000)]
    if not np.isfinite([point,*draws]).all():
        raise ValueError('Incomplete participant draws')
    sizes=dict(n=n,unit='players',obs=len(r))
    summary(d,u,source='Rutledge et al., phone game. Dryad doi:10.5061/dryad.prr4xgxkk, CC0.',
            sample='Adjacent observed plays with an estimable slope in each full play and both halves. Unsupported plays break the link.',
            method=method,decision='reproduces' if classify(point,ref['estimate'],False) else 'differs',
            basis='Compare point estimates to three decimal places. The independent 95% interval resamples whole players 2,000 times.',
            limit=limit,quantities=[dict(label='Filed estimate',val=ref['estimate'],iv=ref['interval'],**sizes),
                                   dict(label='Independent replay',val=point,iv=np.quantile(draws,[.025,.975]),**sizes)])
