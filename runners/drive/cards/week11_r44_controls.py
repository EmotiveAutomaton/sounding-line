"""Round 44. Source-size eligibility for comfort and zero-dose phone worlds.

DESIGN CHECK (2026-12-15)
Lessons read: LESSONS sections 2, 3 and 5, L73 and L132.
Gates, null/alternative/direction: under the null the first-play level term
adds no held-out signal. Under the alternative the original gain can exceed
the reference. Failure direction: a smaller or differently composed donor
roster can bias retention above its true rate. Never compare a restricted
reference to a full-sample interval. Preserve each respondent's whole record.
Verdict bands per arm, exhaustive: no source-sized comparison is void.
Otherwise outside either boundary is kept, inside is gone, overlap undecided.
"""
from pathlib import Path
import numpy as np
from runners.stage14.common import filehash, read
from .week11_r44_common import design_for, result, summary


PREVIOUS = {'SP1':'IN1', 'SP2':'SP1', 'MD1':'SP2'}


def design(u):
    key = u.rsplit('-',1)[1]
    if key=='MD1':
        from . import week11_topup_audit_phone_game as a
        ref = a.design('TAUD-SL-MD1')
        phone_fixture(a)
    else:
        from . import week11_topup_audit_comfort as a
        ref = a.design(key)
        thermal_fixture(a)
    pins = {p:filehash(p) for p in [*ref['inputs'],Path(__file__)]}
    pins.update(ref['expected'])
    return design_for(ref['source'], ['TAUD-SL-'+key,'UNUL-SL-'+PREVIOUS[key]],
                      pins, cap=ref['cap'], peak=ref['peak'])


def profiles(y, groups, rng):
    moved = y.copy()
    for group in groups:
        moved[group] = y[group[rng.permutation(len(group))]]
    return moved


def thermal_fixture(a):
    donors = [np.arange(24).reshape(8,3), np.arange(24,36).reshape(6,2)]
    y = np.arange(36)
    z = profiles(y,donors,np.random.default_rng(0))
    assert not np.array_equal(y,z)
    for group in donors:
        assert sorted(map(tuple,z[group]))==sorted(map(tuple,y[group]))
    assert not complete(100,99,3,1.) and not complete(100,100,3,None)
    assert complete(100,100,3,0.)


def complete(target, eligible, movable, estimate):
    return target==eligible and movable>=2 and estimate is not None and np.isfinite(estimate)


def thermal(u,directory,key,verdict):
    from . import week11_topup_audit_comfort as a
    ref = result('TAUD-SL-'+key)
    inputs = read(a.SOURCE/'PLAN.json')['inputs']
    cols = ['record_id','building_id','subject_id','top','thermal_sensation','t_mot_isd']
    raw = a.pd.read_csv(inputs['measurements'],usecols=cols,
                        dtype={'subject_id':'string','record_id':'string'})
    if raw.record_id.isna().any() or raw.record_id.duplicated().any() or len(raw)!=109033:
        raise ValueError('Unbound measurement records')
    buildings = a.pd.read_csv(inputs['metadata'],usecols=['building_id','cooling_type'])
    frame = raw.merge(buildings,on='building_id',validate='many_to_one')
    frame = frame.dropna(subset=['top','thermal_sensation']).reset_index(drop=True)
    groups = a.building_arrays(frame,key)
    observed = a.statistic(groups,frame.thermal_sensation.to_numpy(float),key)
    if (len(groups)!=ref['all_buildings'] or sum(len(g[0]) for g in groups)!=ref['original_rows']
            or not np.isclose(observed,ref['original'],atol=1e-9,rtol=0)):
        raise ValueError('Historical building statistic changed')
    frame.subject_id = frame.subject_id.str.strip().replace('',a.pd.NA)
    buildings_per_id = frame.groupby('subject_id').building_id.nunique()
    target = np.concatenate([g[0] for g in groups if g[3] in (a.original.AC,a.original.NV)
                             and (key=='SP2' or np.isfinite(g[4]))])
    pool = frame.loc[target]
    missing = pool.subject_id.isna()
    shared = pool.subject_id.isin(buildings_per_id[buildings_per_id>1].index)
    keyed = pool.loc[~(missing|shared)].reset_index(drop=True)
    supported = a.building_arrays(keyed,key)
    indices = np.concatenate([g[0] for g in supported]) if supported else []
    subset = keyed.loc[indices].reset_index(drop=True)
    local = a.building_arrays(subset,key)
    bundles = a.donors(subset)
    movable = sum(len(g) for g in bundles if len(g)>1)
    y = subset.thermal_sensation.to_numpy(float)
    point = a.statistic(local,y,key) if local else None
    counts = dict(target_rows=len(pool),missing_id=int(missing.sum()),ambiguous_id=int(shared.sum()),
                  restricted_rows=len(subset),restricted_buildings=len(local),
                  people=int(subset.subject_id.nunique()),movable=movable)
    if any(v!=ref[k] for k,v in counts.items()) or point!=ref['restricted_effect']:
        raise ValueError('Donor coverage changed')
    full = complete(len(pool),len(subset),movable,point)
    cells = dict(**counts,estimate=ref['original'],interval=ref['original_ci'],
                 buildings=len(groups),rows=ref['original_rows'],copies=0,full_support=bool(full))
    if point is not None and movable>=2:
        rng = np.random.default_rng(0)
        draws = np.asarray([a.statistic(local,profiles(y,bundles,rng),key) for _ in range(200)])
        if not np.isfinite(draws).all():
            raise ValueError('Unstable thermal comparison')
        cells.update(copies=200,subset_estimate=point,subset_margin=np.quantile(abs(draws),.95))
    # The restricted margin never adjudicates the original interval.
    decision = verdict(*cells['interval'],cells['subset_margin']) if full else 'void'
    summary(directory,u,cells=cells,decision=decision,
            limit='The original respondent roster cannot be reconstructed from missing and ambiguous '
                  'codes. Restricted comparisons do not supply a chance margin for the original buildings.')


def zero_parts(a,x,y):
    cols = [0,1,2,3,4]
    beta = a.md.fit_stats(a.md.stats(x,y),cols)[0]
    fitted = x[:,:,cols]@beta
    return fitted-beta[4]*x[:,:,4], y-fitted


def phone_fixture(a):
    rng = np.random.default_rng(9)
    x = rng.normal(size=(64,12,7))
    y = 2*x[:,:,4]+.2*x[:,:,0]+rng.normal(size=(64,12))
    center,noise = zero_parts(a,x,y)
    signs = np.random.default_rng(np.random.SeedSequence([a.md.SEED,912])).choice([-1.,1.],len(y))
    reference = dict(a.instrument.planted_worlds([x],y,0,'MD1.ic')[0])[0]
    np.testing.assert_allclose(center+noise*signs[:,None],reference)
    np.testing.assert_allclose(zero_parts(a,x,y-2*x[:,:,4]),(center,noise),atol=1e-10)


def phone(u,directory,verdict):
    from . import week11_topup_audit_phone_game as a
    prior = result('TAUD-SL-MD1')
    with np.load(a.TASK,allow_pickle=False) as src:
        xs,y,idx,support = a.instrument.fixed_design(src['first'])
    center,noise = zero_parts(a,xs[idx],y)
    zero = dict(a.instrument.planted_worlds(xs,y,idx,'MD1.ic')[0])[0]
    replay,chosen = a.operator(xs,[y,zero])
    if (support['main_participants']!=prior['people'] or chosen[0]!=idx or
            not np.allclose(replay,[prior['estimate'],prior['null_gain']],atol=1e-9,rtol=0)):
        raise ValueError('Original gain, fixed design or zero dose changed')
    rng = np.random.default_rng(0)
    values = []
    for _ in range(4):
        batch = [center+noise*rng.choice([-1.,1.],len(y))[:,None] for _ in range(5)]
        values.extend(a.operator(xs,batch)[0])
    if len(values)!=20 or not np.isfinite(values).all():
        raise ValueError('Incomplete zero-dose batch')
    margin = float(np.quantile(np.abs(values),.95))
    summary(directory,u,decision=verdict(*prior['interval'],margin),
            cells=dict(people=len(y),estimate=prior['estimate'],interval=prior['interval'],
                       margin=margin,copies=len(values),median=np.median(values)),
            limit='The residual signs preserve the observed histories and assume symmetric errors. '
                  'Clearing chance does not establish a one-percent gain or change the original threshold.')


def run(u,directory,verdict):
    key = u.rsplit('-',1)[1]
    if key=='MD1':
        return phone(u,directory,verdict)
    return thermal(u,directory,key,verdict)
