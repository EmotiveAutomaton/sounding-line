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
    if not u.startswith('UNUL-SL-'):
        from . import week11_r44_history
        return week11_r44_history.design(u, verdict)
    if u in ('UNUL-SL-IN11','UNUL-SL-IN12','UNUL-SL-IN13A') or u.startswith('UNUL-SL-ES1'):
        from . import week11_r44_reassign as reassign
        if not reassign.fixture(verdict):
            raise ValueError('Source-size comparison fixture failed')
        return reassign.design(u)
    if u in ('UNUL-SL-IN5','UNUL-SL-TR1','UNUL-SL-TR1-carry'):
        from . import week11_r44_links as links
        return links.design(u)
    if u in ('UNUL-SL-SP1','UNUL-SL-SP2','UNUL-SL-MD1'):
        from . import week11_r44_controls as controls
        return controls.design(u)
    if u=='UNUL-SL-IN1':
        from . import week11_topup_audit_appraisals as a
        ref=a.design()
        pins={p:filehash(p) for p in ref['inputs']}
        pins.update(ref['expected'])
        return design_for(ref['source'],['TAUD-SL-IN1','UNUL-SL-B2'],pins,cap=600,peak=.8)
    if u=='UNUL-SL-B2':
        from . import week11_r44_b2 as b2
        return b2.design()
    if u=='UNUL-SL-S6':
        from . import week11_topup_audit_conflict as a
        ref=a.design()
        pins={p:filehash(p) for p in ref['inputs']}
        pins.update(ref['expected'])
        if a.original.NAMES[0]!='own_surprise':
            raise ValueError('Original personal surprise column changed')
        return design_for(ref['source'],['TAUD-SL-S6','UNUL-SL-S4b-rel'],pins,cap=2400,peak=1.8)
    if u=='UNUL-SL-S4b-rel':
        from . import week11_topup_audit_menu_repeat as a
        ref=a.design()
        pins={p:filehash(p) for p in ref['inputs']}
        pins.update(ref['expected'])
        return design_for(ref['source'],['TAUD-SL-S4b-rel','UNUL-SL-DR1-context'],pins,cap=180,peak=.3)
    if u=='UNUL-SL-DR1-context':
        from . import week11_topup_audit_context as a
        ref=a.design()
        pins={p:filehash(p) for p in ref['inputs']}
        pins.update(ref['expected'])
        return design_for(ref['source'],['TAUD-SL-DR1-context','UNUL-SL-CA5r'],pins,cap=1200,peak=2.4)
    if u=='UNUL-SL-CA5r':
        from . import week11_topup_audit_tastes as a
        ref=a.design()
        pins={p:filehash(p) for p in ref['inputs']}
        pins.update(ref['expected'])
        return design_for(ref['source'],['TAUD-SL-CA5r','UNUL-SL-V2'],pins,cap=900,peak=1.6)
    if u=='UNUL-SL-V2':
        from . import week11_topup_audit_forecasts as a
        ref=a.design()
        pins={p:filehash(p) for p in ref['inputs']}
        pins.update(ref['expected'])
        # Confirm that the same label order is used for both frozen models.
        truth=np.array([0,1,0,1])
        personal=np.eye(2)[truth]
        common=np.full_like(personal,.5)
        assert np.isclose(forecast_gain(a.statistics,common,personal,truth),.25)
        assert np.isclose(forecast_gain(a.statistics,common,personal,truth[::-1]),-.75)
        return design_for(ref['source'],['TAUD-SL-V2','UNUL-SL-PMAP-rhythm'],pins,cap=480,peak=1.1)
    if u=='UNUL-SL-PMAP-rhythm':
        from . import week11_topup_audit_profiles as a
        ref=a.design()
        pins={p:filehash(p) for p in ref['inputs']}
        pins.update(ref['expected'])
        return design_for(ref['source'],['TAUD-SL-PMAP-rhythm','UNUL-SL-EV1'],pins,cap=480,peak=.6)
    if u=='UNUL-SL-EV1':
        from . import week11_topup_audit_departure as a
        ref=a.design()
        pins={p:filehash(p) for p in ref['inputs']}
        pins.update(ref['expected'])
        return design_for(ref['source'],['TAUD-SL-EV1','UNUL-SL-D38'],pins,cap=7200,peak=2.5)
    if u=='UNUL-SL-D38':
        from . import week11_r44_d38
        return week11_r44_d38.design()
    if u=='UNUL-SL-D33':
        from . import week11_topup_audit_words as a
        ref=a.design()
        pins={p:filehash(p) for p in ref['inputs']}
        pins.update(ref['expected'])
        return design_for(ref['source'],['TAUD-SL-D33','UNUL-SL-D17'],pins,cap=12000,peak=2.8)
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


def within_writer(x,groups,rng):
    z=x.copy()
    for index in groups:
        z[index,0]=rng.permutation(x[index,0])
    return z


def word_null(u,directory):
    """Rebuild the adjusted audit matrix and change just one column in each writer."""
    import gzip
    import json
    from collections import defaultdict
    from . import week11_topup_audit_words as a
    index=Path(read(a.SOURCE/'PLAN.json')['inputs']['p6_index'])
    with gzip.open(a.SOURCE/'output/D33_INTERMEDIATES.json.gz','rt',encoding='utf8') as stream:
        rows=json.load(stream)['rows']
    needed={r['session'] for r in rows}
    clocks={}
    for file in read(index):
        k=file['session']
        if k not in needed:
            continue
        path=(index.parent/file['file']).resolve()
        path.relative_to(index.parent.resolve())
        if k in clocks or filehash(path)!=file['sha256']:
            raise ValueError('Duplicate or changed word session')
        record=a.original.gzread(path)
        seconds=(record['end_at']-record['timestamp'])/1000
        if seconds<0:
            raise ValueError('Negative session duration')
        clocks[k]=(seconds,sum(bool(w['is_word']) for w in record['words']))
    if clocks.keys()!=needed:
        raise ValueError('Missing clocks')
    extra=a.standardize([(r['index'],*clocks[r['session']]) for r in rows])
    x=np.column_stack((np.asarray([[r['personal_surprise'],1.,r['population_surprisal'],r['length'],
                    r['log_frequency'],r['sentence_start'],r['after_punctuation']] for r in rows]),extra))
    y=np.asarray([r['log_pause'] for r in rows])
    writers=np.asarray([r['writer'] for r in rows])
    groups=defaultdict(list)
    for j,k in enumerate(writers):
        groups[k].append(j)
    groups=[np.asarray(groups[k]) for k in sorted(groups)]
    ref=result('TAUD-SL-D33')
    def estimate(z):
        return a.timing_stats.fit(a.timing_stats.sufficient(z,y,writers),True)[0]
    if len(groups)!=ref['people'] or len(rows)!=ref['words'] or not np.isclose(
            estimate(x),ref['adjusted']['effect'],atol=1e-8,rtol=0):
        raise ValueError('Adjusted historical word fit did not reproduce')
    rng=np.random.default_rng(0)
    null=np.array([estimate(within_writer(x,groups,rng)) for _ in range(200)])
    if not np.isfinite(null).all():
        raise ValueError('Unusable null fit')
    m=float(np.quantile(abs(null),.95))
    parent=ref['adjusted']
    summary(directory,u,decision=verdict(*parent['ci95'],m),
            cells=dict(people=len(groups),words=len(rows),copies=len(null),estimate=parent['effect'],
                       interval=parent['ci95'],margin=m,median=np.median(null)),
            limit='Reassigning personal surprise within writers checks chance with observed session controls. It cannot identify the activity during a pause.')


def fixture():
    from . import week11_r44_d38
    assert week11_r44_d38.fixture()
    x=np.arange(120.).reshape(30,4)
    z=deal(x,np.random.default_rng(0))
    assert np.array_equal(z[:,[0,2,3]],x[:,[0,2,3]]) and not np.array_equal(x,z)
    assert sorted(x[:,1])==sorted(z[:,1])
    assert [verdict(a,b,1) for a,b in [(2,3),(-3,-2),(0,1),(.2,2)]]==['kept','kept','gone','could not say']
    groups=[np.arange(0,30,2),np.arange(1,30,2)]
    z=within_writer(x,groups,np.random.default_rng(0))
    assert not np.array_equal(z,x) and np.array_equal(z[:,1:],x[:,1:])
    assert all(np.array_equal(np.sort(z[k,0]),np.sort(x[k,0])) for k in groups)
    return dict(untouched_controls=3,permutation=True,bands=4,within_writer=True,whole_sessions=True)


def forecast_gain(stats,common,personal,y):
    return float(np.mean(stats.half_brier(common,y)-stats.half_brier(personal,y)))


def run(u,directory,mode):
    if not u.startswith('UNUL-SL-'):
        from . import week11_r44_history
        return week11_r44_history.run(u, directory, verdict)
    if u in ('UNUL-SL-IN11','UNUL-SL-IN12','UNUL-SL-IN13A') or u.startswith('UNUL-SL-ES1'):
        from . import week11_r44_reassign as reassign
        return reassign.run(u,directory,verdict)
    if u in ('UNUL-SL-IN5','UNUL-SL-TR1','UNUL-SL-TR1-carry'):
        from . import week11_r44_links as links
        return links.run(u,directory,verdict)
    if u in ('UNUL-SL-SP1','UNUL-SL-SP2','UNUL-SL-MD1'):
        from . import week11_r44_controls as controls
        return controls.run(u,directory,verdict)
    if u=='UNUL-SL-IN1':
        from . import week11_topup_audit_appraisals as a
        path=read(a.DIRECTORY/'PLAN.json')['inputs']['generation']
        columns={'emotion','text_id','prolific_id','intensity','confidence','unpleasantness',*a.original.STYLE}
        for label in a.original.PRIMARY:
            columns.update(a.original.PROFILES[label])
        frame=a.pd.read_parquet(path,columns=sorted(columns))
        if frame.text_id.duplicated().any() or frame.prolific_id.isna().any():
            raise ValueError('Unbound response or writer')
        x,y,w=a.arrays(frame)
        ref=result('TAUD-SL-IN1')
        base=ref['original']
        weights=np.linalg.pinv(x)[a.FOCAL]
        if (len(set(w))!=ref['people'] or len(y)!=ref['reports'] or
                np.linalg.matrix_rank(x)!=x.shape[1] or
                not np.isclose(weights@y,base['effect'],rtol=0,atol=1e-10)):
            raise ValueError('Original intensity slope or roster changed')
        groups=a.roster_matrices(w,np.argmax(x[:,:a.FOCAL],axis=1))
        movable=sum(len(v) for v in groups if len(v)>1)
        if not movable or movable!=ref['movable'] or len(groups)!=ref['strata']:
            raise ValueError('Whole-writer exchangeability changed')
        rng=np.random.default_rng(0)
        # The design is fixed. Its pseudoinverse row refits the adjusted
        # coefficient exactly for each reassigned response vector.
        values=np.array([weights@a.deal(y,groups,rng) for _ in range(200)])
        if not np.isfinite(values).all():
            raise ValueError('Undefined reassignment')
        m=np.quantile(np.abs(values),.95)
        summary(directory,u,decision=verdict(*base['ci95'],m),
                cells=dict(people=ref['people'],reports=len(y),movable=movable,strata=len(groups),
                           copies=len(values),estimate=base['effect'],interval=base['ci95'],
                           margin=m,median=np.median(values)),
                limit='Writers reported both appraisals and intensity on the same form. '
                      'A writer without a matched donor keeps the original scores. '
                      'The comparison concerns the pooled association across writers.')
        return
    if u=='UNUL-SL-B2':
        from . import week11_r44_b2 as b2
        return b2.run(u,directory,verdict)
    if u=='UNUL-SL-S6':
        from . import week11_topup_audit_conflict as a
        with a.gzip.open(a.SOURCE/'output/PRIVATE_DESIGN.json.gz','rt',encoding='utf8') as stream:
            rows=a.json.load(stream)
        x,y,w=a.original.design(rows)
        groups=[np.flatnonzero(w==k) for k in sorted(set(w))]
        ref=result('TAUD-SL-S6')
        base=ref['original']
        def slope(z):
            return a.original.adjusted_fit(a.original.sufficient(z,y,w))['own']
        if (len(groups)!=ref['people'] or len(y)!=ref['words'] or
                not np.isclose(slope(x),base['effect'],rtol=0,atol=1e-9)):
            raise ValueError('Original personal surprise slope did not reproduce')
        rng=np.random.default_rng(0)
        values=np.asarray([slope(within_writer(x,groups,rng)) for _ in range(200)])
        if not np.isfinite(values).all():
            raise ValueError('Undefined within-writer comparison')
        m=np.quantile(np.abs(values),.95)
        summary(directory,u,decision=verdict(*base['ci95'],m),
                cells=dict(people=len(groups),copies=200,estimate=base['effect'],interval=base['ci95'],
                           margin=m,median=np.median(values),words=len(rows)),
                limit='The control breaks timing within each writer. A surviving association cannot isolate the cause of a pause.')
        return
    if u=='UNUL-SL-S4b-rel':
        from . import week11_topup_audit_menu_repeat as a
        with a.gzip.open(a.SOURCE/a.BANK,'rt',encoding='utf8') as stream:
            profiles=a.json.load(stream)['writers']
        pairs=np.array([row['half_shares'] for row in profiles if None not in row['half_shares']],dtype=float)
        ref=result('TAUD-SL-S4b-rel')
        base=ref['original']
        obs=a.original.correlation(*pairs.T)
        if len(pairs)!=ref['people'] or not np.isclose(obs,base['effect'],rtol=0,atol=1e-12):
            raise ValueError('Menu navigation support changed')
        values=a.people.deal(pairs,0)
        if len(values)!=200 or not np.isfinite(values).all():
            raise ValueError('Invalid dealt navigation shares')
        m=np.quantile(np.abs(values),.95)
        summary(directory,u,decision=verdict(*base['ci95'],m),
                cells=dict(people=len(pairs),copies=200,estimate=obs,interval=base['ci95'],
                           margin=m,median=np.median(values)),
                limit='The menu logs capture observable actions. Pointer hovers cannot establish attention.')
        return
    if u=='UNUL-SL-DR1-context':
        from . import week11_topup_audit_context as a
        plan=read(a.DIRECTORY/'PLAN.json')
        rows,writers=a.old.load(plan['inputs'],plan['config'])
        folds,arms=a.galleries(rows,writers,plan['config']['seed'])
        ref=result('TAUD-SL-DR1-context')
        base=ref['original']
        score=a.advantage(arms,{w:w for w in writers})
        if len(writers)!=ref['people'] or not np.isclose(score,base['effect'],rtol=0,atol=1e-12):
            raise ValueError('Original style and prompt galleries did not reproduce')
        rng=np.random.default_rng(0)
        groups=[[w for w in writers if folds[w]==role] for role in range(3)]
        values=[]
        for _ in range(200):
            mapping={w:v for group in groups for w,v in zip(group,rng.permutation(group))}
            values.append(a.advantage(arms,mapping))
        if not np.isfinite(values).all():
            raise ValueError('Invalid comparison')
        m=np.quantile(np.abs(values),.95)
        summary(directory,u,decision=verdict(*base['ci95'],m),
                cells=dict(people=len(writers),copies=200,estimate=score,interval=base['ci95'],
                           margin=m,median=np.median(values)),
                limit='The same recording circumstances can affect both profile halves. Each writer was tested in a reduced gallery.')
        return
    if u=='UNUL-SL-CA5r':
        from . import week11_topup_audit_tastes as a
        _,files,topics=a.sources()
        ratings=np.concatenate([np.load(p,allow_pickle=False) for p in files])
        halves,residuals=a.original.prepare(ratings,np.asarray(read(topics)['weights']))
        left,right=[h.profiles(e) for h,e in zip(halves,residuals)]
        n=len(left)
        ref=result('TAUD-SL-CA5r')
        base=ref['original']
        observed=a.original.correlations(left,right)[0].mean()
        if n!=ref['people'] or len(right)!=n or not np.isclose(observed,base['effect'],atol=1e-10,rtol=0):
            raise ValueError('Original split-half preference correlation did not reproduce')
        rng=np.random.default_rng(0)
        values=np.asarray([a.original.correlations(left,right[rng.permutation(n)])[0].mean() for _ in range(200)])
        if not np.isfinite(values).all():
            raise ValueError('Nonfinite preference correlation')
        m=np.quantile(np.abs(values),.95)
        summary(directory,u,decision=verdict(*base['ci95'],m),
                cells=dict(people=n,copies=200,estimate=base['effect'],interval=base['ci95'],
                           margin=m,median=np.median(values)),
                limit='The lexical topic weights and the collection of rated jokes limit the comparison to this roster.')
        return
    if u=='UNUL-SL-V2':
        from . import week11_topup_audit_forecasts as a
        records=read(a.v2.PHASE/'PREDICTIONS.json')
        truth=np.asarray([a.v2.ACTIONS.index(row['truth']) for row in records])
        common,personal=[np.asarray([row['probabilities'][k] for row in records]) for k in ('B-pop','B-writer')]
        n=len({row['writer'] for row in records})
        ref=result('TAUD-SL-V2')
        base=ref['original']
        if n!=ref['people'] or len(truth)!=ref['decisions'] or not np.isclose(
                forecast_gain(a.statistics,common,personal,truth),base['effect'],rtol=0,atol=1e-12):
            raise ValueError('Frozen forecast comparison did not reproduce')
        rng=np.random.default_rng(0)
        values=np.array([forecast_gain(a.statistics,common,personal,rng.permutation(truth)) for _ in range(200)])
        if not np.isfinite(values).all():
            raise ValueError('Nonfinite decision losses')
        m=np.quantile(np.abs(values),.95)
        summary(directory,u,decision=verdict(*base['ci95'],m),
                cells=dict(people=n,records=len(truth),copies=200,estimate=base['effect'],interval=base['ci95'],
                           margin=m,median=np.median(values)),
                limit='Reassigning recorded actions also breaks session and position effects. This checks the original frozen forecasts only.')
        return
    if u=='UNUL-SL-PMAP-rhythm':
        from . import week11_topup_audit_profiles as a
        root=Path(read(a.BASE/'PLAN.json')['inputs']['pmap_completion']).parent
        roster=read(a.BASE/'output/ROSTER.json')['writers']
        profiles=a.timing_p6.gzread(root/'output/PROFILES.json.gz')['profiles']
        panels=[[np.asarray([profiles[w][h][c] for w in roster],float) for h in (0,1)]
                for c in ('rhythm','lean')]
        def advantage(order):
            first,second=[a.stats.identify(x,y[order])['accuracy'] for x,y in panels]
            return first-second
        n=len(roster)
        ref=result('TAUD-SL-PMAP-rhythm')
        base=ref['original']
        if n!=ref['people'] or not np.isclose(advantage(np.arange(n)),base['effect'],atol=1e-12,rtol=0):
            raise ValueError('Rhythm gallery did not reproduce')
        rng=np.random.default_rng(0)
        values=np.asarray([advantage(rng.permutation(n)) for _ in range(200)])
        if not np.isfinite(values).all():
            raise ValueError('Nonfinite identification rate')
        m=np.quantile(np.abs(values),.95)
        summary(directory,u,decision=verdict(*base['ci95'],m),
                cells=dict(people=n,copies=200,estimate=base['effect'],interval=base['ci95'],
                           margin=m,median=np.median(values)),
                limit='Both profile channels can reflect equipment and setting. The gallery comes from one corpus.')
        return
    if u=='UNUL-SL-EV1':
        from . import week11_topup_audit_departure as a
        rows=a.original.gzread(a.BASE/'output/DETAIL.json.gz')['rows']
        x,y,writers,cells=a.original.arrays(rows)
        x=np.column_stack([x,a.centre_position([r['index'] for r in rows],cells)])
        ref=result('TAUD-SL-EV1')
        def fit(z):
            return a.stats.fit(a.stats.sufficient(z,y,writers))[0]
        if len(rows)!=ref['words'] or len(set(writers))!=ref['people'] or not np.isclose(
                fit(x),ref['adjusted']['effect'],rtol=0,atol=1e-10):
            raise ValueError('Position-adjusted historical fit did not reproduce')
        rng=np.random.default_rng(0)
        null=np.array([fit(within_writer(x,cells,rng)) for _ in range(200)])
        if not np.isfinite(null).all():
            raise ValueError('Nonfinite session shuffle')
        base=ref['adjusted']
        m=float(np.quantile(abs(null),.95))
        summary(directory,u,decision=verdict(*base['ci95'],m),
                cells=dict(people=ref['people'],words=len(rows),copies=len(null),
                           estimate=base['effect'],interval=base['ci95'],margin=m,median=np.median(null)),
                limit='The shuffle keeps words within the writer and session used to centre the original fit. Pauses may include more than one activity.')
        return
    if u=='UNUL-SL-D38':
        from . import week11_r44_d38
        return week11_r44_d38.run(u,directory,verdict)
    if u=='UNUL-SL-D33':
        return word_null(u,directory)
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
