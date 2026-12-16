"""Source-sized null for the oldest unresolved recorded act.

DESIGN CHECK (2026-12-15)
Lessons read: LESSONS on order-sensitive shuffles and exhaustive bands (L73, L132).
Gates, null/alternative/direction: under the null, dealing the recorded fit
across writer records should leave a centered coefficient. Under the
alternative the original interval should exceed the absolute null margin.
Permuting the fixed column alone would leave the same information in the
random slope and bias the reference. Failure direction: an attenuated null
margin can push retention upward and create a false positive. Apply the
same permutation to both. If random noise increases the margin instead,
it pushes retention down. The absolute 95th percentile guards both tails.
Verdict bands per arm, exhaustive: interval beyond the margin kept, wholly
inside gone, overlap undecided. Insufficient or failed refits never count.
"""
from pathlib import Path
import numpy as np
from runners.stage14.common import filehash,read
from . import week11_topup_audit_fit as audit
from .week11_r44_common import design_for,summary,check,result


def design(u):
    if u=='UNUL-SL-D17':
        from . import week11_topup_audit_pauses as a
        ref=a.design()
        pins={p:filehash(p) for p in ref['inputs']}
        pins.update(ref['expected'])
        return design_for(ref['source'],['TAUD-SL-D17','UNUL-SL-D12-accept'],pins,cap=300,peak=.5)
    if u=='UNUL-SL-D12-accept':
        from . import week11_topup_audit_people as a
        ref=a.design('TAUD-SL-D12-accept')
        pins={p:filehash(p) for p in ref['inputs']}
        pins.update(ref['expected'])
        return design_for(ref['source'],['TAUD-SL-D12-accept','UNUL-SL-D11'],pins,cap=300,peak=.5)
    if u!='UNUL-SL-D11':
        raise ValueError('Separate frozen operator required')
    prev=audit.design('TAUD-SL-D11')
    files={p:filehash(p) for p in prev['inputs']}
    files.update(prev['expected'])
    return design_for('Original keyed D11 decisions and the duration-adjusted audit',
                      ['TAUD-SL-D11'],files,cap=12000,peak=3.8)


def verdict(lo,hi,margin):
    if lo>margin or hi < -margin:
        return 'kept'
    if lo>=-margin and hi<=margin:
        return 'gone'
    return 'could not say'


def deal(x,rng):
    z=x.copy()
    z[:,1]=rng.permutation(x[:,1])
    return z


def fixture():
    x=np.arange(120.).reshape(30,4)
    z=deal(x,np.random.default_rng(0))
    assert np.array_equal(z[:,[0,2,3]],x[:,[0,2,3]]) and not np.array_equal(x,z)
    assert sorted(x[:,1])==sorted(z[:,1])
    assert [verdict(a,b,1) for a,b in [(2,3),(-3,-2),(0,1),(.2,2)]]==['kept','kept','gone','could not say']
    return dict(untouched_controls=3,permutation=True,bands=4)


def run(u,directory,mode):
    if u=='UNUL-SL-D17':
        from collections import defaultdict
        from . import week11_topup_audit_pauses as a
        by=defaultdict(list)
        for row in read(a.SOURCE/'output/D17_WEIGHTS.json'):
            by[row['writer']].append(row['slowest_weight'])
        groups=[by[k] for k in sorted(by) if len(by[k])>=2]
        ref=result('TAUD-SL-D17')['original']
        if not np.isclose(a.original.icc(groups),ref['effect'],rtol=0,atol=1e-12):
            raise ValueError('Different session roster')
        values=np.concatenate(groups)
        cuts=np.cumsum(list(map(len,groups)))[:-1]
        rng=np.random.default_rng(0)
        null=np.array([a.original.icc(np.split(rng.permutation(values),cuts)) for _ in range(200)])
        if not np.isfinite(null).all():
            raise ValueError('Undefined null reference')
        margin=np.quantile(abs(null),.95)
        summary(directory,u,decision=verdict(*ref['ci95'],margin),
                cells=dict(people=len(groups),sessions=len(values),copies=200,interval=ref['ci95'],
                           estimate=ref['effect'],margin=margin,median=np.median(null)),
                limit='The slowest fitted pause component can reflect several writing activities.')
        return
    if u=='UNUL-SL-D12-accept':
        from . import week11_topup_audit_people as a
        original=read(a.FOLDER/'output/SUMMARY.json')
        values=np.array([[h['accept'] for h in p['halves']] for p in original['profiles']])
        ref=result('TAUD-SL-D12-accept')['original']
        if not np.isclose(a.original.correlation(*values.T),ref['effect'],rtol=0,atol=1e-12):
            raise ValueError('Split-half reference changed')
        null=a.deal(values,0)
        if len(null)!=200 or not np.isfinite(null).all():
            raise ValueError('Incomplete split-half null')
        margin=np.quantile(abs(null),.95)
        summary(directory,u,decision=verdict(*ref['ci95'],margin),
                cells=dict(people=len(values),copies=len(null),interval=ref['ci95'],estimate=ref['effect'],
                           margin=margin,median=np.median(null)),
                limit='Reassigning the second half across people measures chance repeatability on this roster only.')
        return
    home=audit.DIRECTORY
    orig=audit.original
    plan=read(home/'PLAN.json')
    old=read(home/'output/SUMMARY.json')
    cfg=plan['config']
    if cfg!=old['config'] or old['input_hashes']!=orig.input_hashes(plan['inputs']):
        raise ValueError('Historical inputs differ')
    sources=orig.source.common.load(plan['inputs'])
    rows=[]
    for name,digest in sorted(old['session_hashes'].items()):
        path=home/'output'/name
        if filehash(path)!=digest:
            raise ValueError('Source session changed')
        for r in read(path)['rows']:
            rows.append({k:r[k] for k in ('key','writer','session','own_fit','prompt_fit','history_count','handling')})
    data=orig.design(sources,rows,cfg,read(home/'output/PROJECTION.json'))
    if [r['key'] for r in data['rows']]!=old['design']['keys']:
        raise ValueError('Original support differs')
    x=np.column_stack((data['x'],audit.plain_columns(data['rows'],sources['sessions'])))
    def fit(z):
        return float(audit.stats.fit(z,data['y'],data['group'],z[:,1],data['weights'],cfg)['beta'][1])
    base=result('TAUD-SL-D11')['adjusted']
    if not np.isclose(fit(x),base['effect'],rtol=0,atol=1e-6):
        raise ValueError('Adjusted reference not reproduced')
    rng=np.random.default_rng(0)
    values=np.array([fit(deal(x,rng)) for _ in range(200)])
    if not np.isfinite(values).all():
        raise ValueError('Nonfinite reference')
    m=float(np.quantile(abs(values),.95))
    summary(directory,u,decision=verdict(*base['ci95'],m),cells=dict(people=len(data['writers']),menus=len(x),
            estimate=base['effect'],interval=base['ci95'],copies=len(values),margin=m,median=np.median(values)),
            limit='The cross-writer deal reassigns own-fit across pooled decision records. It checks chance at the observed size, not the causal design or unmeasured confounding.')
