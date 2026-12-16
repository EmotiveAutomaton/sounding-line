"""ICSI meeting-context audit of the four registered held-out laugh comparisons.

DESIGN CHECK (2026-12-14). Lessons read: LESSONS sections 2, 3 and 5.
Gates, null/alternative/direction: under the null, session length, position
and frequency can explain apparent acoustic group differences. Under the
alternative the groups still explain context after these controls. Failure direction: removing
the positional threshold could falsely attribute its deterministic effect
to group. A planted contrast and an exactly explained outcome test both cases.
Verdict bands per arm, exhaustive: report the adjusted fraction against its
within-meeting shuffle band. A fully determined outcome is unidentifiable.
An unmatched made world leaves the registered overall reading undecided.
Neither shuffle exceedance nor a small estimate alone earns a claim.
"""
import csv
from collections import defaultdict
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
from threadpoolctl import threadpool_limits

from runners.stage14.common import atomic, filehash, now, read
from . import week7_lgh3_context as context, week8_lgh6 as history
from . import week11_topup_worlds as worlds

UNIT = 'TAUD-S15-W7-LGH3-ICSI-CONTEXT'
REPAIR = UNIT + '-repair1'
OLD = history.PREVIOUS/'LGH3-ICSI-four-facts-20261123'
PUBLIC = history.PUBLIC/'LGH3_ICSI_CONTEXT_RETURN.json'


def basis(x):
    u,s,_ = np.linalg.svd(x,full_matrices=False)
    return u[:,s > max(1.,s[0])*1e-10]


def residual(y,q):
    return y-q@(q.T@y)


def fraction(y,base,extra):
    e = residual(y,base)
    den = e@e
    if extra.shape[1]==0 or den <= 1e-12*max(1.,y@y):
        return None
    score = extra.T@e
    return float(np.clip(score@score/den,0.,1.))


def design_matrices(plain,groups):
    cats = np.unique(groups)
    n = len(groups)
    x = np.column_stack((np.ones(n),plain))
    arms = (groups[:,None]==cats[1:]).astype(float)
    return x, np.column_stack((x,arms))


def meeting_draws(x,full,y,blocks):
    # Resample whole held-out meetings. Sufficient statistics give the same
    # refits as repeating each selected meeting's observations.
    nbase = x.shape[1]
    a = np.column_stack((full,y))
    cross = np.stack([a[ix].T@a[ix] for ix in blocks])
    rng = np.random.default_rng(20261214)
    weights = rng.multinomial(len(blocks),np.full(len(blocks),1./len(blocks)),size=2000)
    gram = (weights@cross.reshape(len(blocks),-1)).reshape(-1,*cross.shape[1:])
    def ss(width):
        cov = gram[:,:width,:width]
        xy = gram[:,:width,-1]
        eig = np.linalg.eigvalsh(cov)
        ranks = (eig>np.maximum(1.,eig[:,-1:])*1e-12).sum(axis=1)
        coef = np.linalg.pinv(cov,rcond=1e-12,hermitian=True)@xy[:,:,None]
        return gram[:,-1,-1]-(coef[:,:,0]*xy).sum(axis=1), ranks
    plain,r0 = ss(nbase)
    extended,r1 = ss(full.shape[1])
    valid = (r1>r0)&(plain>1e-12*np.maximum(1.,gram[:,-1,-1]))
    n = int(valid.sum())
    if n!=len(weights):
        return n,None
    return n,np.quantile(np.clip((plain-extended)/plain,0.,1.),[.025,.975]).tolist()


def fit(controls,groups,meetings,outcomes):
    x,full = design_matrices(controls,groups)
    q = basis(x)
    extra = basis(residual(full[:,x.shape[1]:],q)) if full.shape[1]>x.shape[1] else np.empty((len(x),0))
    blocks = [np.flatnonzero(meetings==m) for m in np.unique(meetings)]
    panels = []
    for j,y in enumerate(outcomes.T):
        point = fraction(y,q,extra)
        row = dict(fact=j+1,adjusted=point)
        if point is not None:
            err = residual(y,q)
            fitted = y-err
            rng = np.random.default_rng(20261214)
            sampled = []
            for _ in range(200):
                shuffled = err.copy()
                for ix in blocks:
                    shuffled[ix] = rng.permutation(err[ix])
                sampled.append(fraction(fitted+shuffled,q,extra))
            valid = sum(v is not None for v in sampled)
            row.update(shuffles_valid=valid,shuffle95=float(np.quantile(sampled,.95)) if valid==200 else None,
                       exceedances=sum(v>=point for v in sampled) if valid==200 else None)
            row['bootstrap_valid'],row['interval'] = meeting_draws(x,full,y,blocks)
        panels.append(row)
    return panels


def feature_matrix(rows):
    # The historical reader represents unavailable pitch measures with None.
    # Keep every event in place until the original complete-case split.
    values = np.asarray(rows, dtype=float)
    if values.shape != (len(rows), len(history.prev.FEATURES)):
        raise ValueError('Expected six sound measures for each measured event')
    return values


def fixture():
    measured = feature_matrix([[1, 2, 3, 4, None, 6], [6, 5, 4, 3, 2, 1]])
    if (not np.isnan(measured[0, 4]) or np.flatnonzero(np.isfinite(measured).all(axis=1)).tolist() != [1]
            or measured[1].tolist() != [6, 5, 4, 3, 2, 1]):
        raise ValueError('Missing acoustic measures changed row order or eligibility')
    rng = np.random.default_rng(43)
    meetings = np.repeat(np.arange(18),24)
    n = len(meetings)
    t = np.tile(np.linspace(0,1,24),18)
    groups = rng.integers(0,3,n)
    late = t>=2/3
    plain = np.column_stack((np.repeat(rng.normal(size=18),24),t,np.ones(n),late))
    y = (groups==2).astype(float)
    known = fit(plain,groups,meetings,np.column_stack((y,late)))
    if (not np.isclose(known[0]['adjusted'],1) or not np.allclose(known[0]['interval'],[1,1])
            or known[0]['exceedances']!=0 or known[1]['adjusted'] is not None):
        raise ValueError('Known contrast, meeting resampling or exact position check failed')
    # The group column itself can be entirely explained by position.
    q = basis(np.column_stack((np.ones(n),late)))
    if fraction(y,q,basis(residual(late[:,None].astype(float),q))) is not None:
        raise ValueError('A group determined by position must not be identifiable')


def source_root():
    return Path(read(history.ROOT/'.agent-state/data_collection_root.json')['root'])/'open/icsi-close-talk'


def design(unit):
    if unit not in (UNIT, REPAIR):
        raise ValueError(unit)
    fixture()
    original = read(PUBLIC)
    complete = read(OLD/'COMPLETE.json')
    frozen = read(history.HIST/'ICSI_CHANNEL_REPAIR.json')
    if not complete['fresh_replay'] or not frozen['constructed_checks_passed']:
        raise ValueError('Original acoustic pipeline is unverified')
    pins = {Path(k):v for k,v in read(OLD/'RESERVATION.json')['pins'].items()}
    pins[OLD/'COMPLETE.json'] = original['terminal']
    pins[OLD/'verify_SUMMARY.json'] = complete['result']
    pins[history.HIST/'ICSI_CHANNEL_REPAIR.json'] = complete['review']
    pins[source_root()/'SOURCE.json'] = frozen['source_sha256']
    for name,digest in original['output_hashes'].items():
        pins[OLD/'verify'/name] = digest
    cap = 7200
    if unit == REPAIR:
        previous = worlds.gear.ROOT / UNIT
        cost = read(previous / 'COST.json')
        reservation = read(previous / 'RESERVATION.json')
        if cost['reservation_sha256'] != filehash(previous / 'RESERVATION.json') or not (previous / 'FAILED.json').is_file():
            raise ValueError('Missing or mismatched first-attempt cost')
        cap = int(reservation['reserved_cpu_seconds'] - cost['charged_cpu_seconds'])
        if not 0 < cap < 7200:
            raise ValueError('Invalid remaining audit allowance')
        for name in ('FAILED.json', 'COST.json', 'RESERVATION.json'):
            pins[previous/name] = filehash(previous/name)
    return dict(source='ICSI original transcript edition and LGH1 assigned channels, CC BY 4.0, in-memory measures',
                operations=['execute'],peak=3.5,cap=cap,requires=['TAUD-class'],expected=pins,
                inputs=[*pins,PUBLIC,Path(__file__),Path(history.__file__),
                        Path(__file__).with_name('week11_topup_audit_fit.py')])


def reconstruct(directory):
    _,receipt,archive,_,expected_meetings,_ = history.inputs('LGH6-ICSI-prejoin-DN')
    inventory = receipt['inventory']
    features,metadata,plain = [],[],[]
    channels = 0
    folder = source_root()/'raw'
    for index,(meeting,files,marks,speech,ref) in enumerate(history.meetings('ICSI',archive,inventory),1):
        by_person = defaultdict(list)
        for i,event in enumerate(marks):
            by_person[event['speaker']].append(i)
        measured = {}
        lengths = []
        for person,key in files.items():
            wave,rate = history.icsi.decode_sphere(folder/key,inventory[key],history.HIST/'icsi-decoder/sph2pipe.exe')
            lengths.append(len(wave)/rate)
            indices = by_person[person]
            if indices:
                stream = history.icsi.channel_features(wave,rate,ref.get(person,[]),[marks[i] for i in indices])
                for i,values in zip(indices,stream,strict=True):
                    if values is not None:
                        measured[i] = [values[k] for k in history.prev.FEATURES]
            del wave
        channels += len(files)
        if measured:
            duration = min(lengths)
            facts = history.prev.heldout_facts(meeting,speech,marks,0.,duration,{})
            contexts = context.contextual(marks,speech,0.,duration)
            if len(facts)!=len(marks):
                raise ValueError('Annotation roster differs')
            for i in sorted(measured):
                facts[i]['context'] = contexts[i]
                features.append(measured[i])
                metadata.append(facts[i])
                plain.append([np.log1p(duration),marks[i]['start']/duration,np.log1p(len(marks)),contexts[i][3]])
        atomic(directory/'COVERAGE.json',dict(at=now(),meetings=index,total_meetings=expected_meetings,channels=channels))
    expected = read(OLD/'verify_SUMMARY.json')['counts']
    x = feature_matrix(features)
    if (index,channels,len(x),np.isfinite(x).all(axis=1).sum())!=tuple(
            expected[k] for k in ('meetings','verified_channels','measured_intervals','complete_six_measures')):
        raise ValueError('Original meeting, channel or eligible-laugh count differs')
    return x,metadata,np.asarray(plain)


def run(unit,directory):
    features,metadata,plain = reconstruct(directory)
    # Reproduce the previously accepted tables before computing the new fit.
    # Temporary files contain original aggregate tables only.
    with TemporaryDirectory(dir=directory) as tmp, threadpool_limits(limits=2):
        work = Path(tmp)
        tables = work/'group_tables'
        tables.mkdir()
        history.prev.evaluate(features,metadata,tables)
        context.context_tables(features,metadata,work,OLD/'verify')
        for name,digest in read(PUBLIC)['output_hashes'].items():
            if name!='mixed_share_anonymous.csv' and filehash(work/name)!=digest:
                raise ValueError('Reconstructed historical group table differs: '+name)
        good = np.flatnonzero(np.isfinite(features).all(axis=1))
        train,test = np.array_split(np.random.default_rng(2026112205).permutation(good),2)
        z = (features-features[train].mean(axis=0))/features[train].std(axis=0)
        groups = history.prev.mixture(z[train]).predict(z[test])
        meetings = np.asarray([metadata[i]['conversation'] for i in test])
        y = np.asarray([metadata[i]['context'] for i in test],float)
        panels = fit(plain[test],groups,meetings,y)
    with (OLD/'verify/new_tables/context_shuffles.csv').open(newline='') as f:
        old_rows = {int(r['fact']):r for r in csv.DictReader(f)}
    people = len({metadata[i]['speaker'] for i in test})
    for j,panel in enumerate(panels):
        old = old_rows[panel['fact']]
        point = history.prev.between(y[:,j],groups)
        if not np.isclose(point,float(old['fraction_explained']),rtol=0,atol=1e-12) or people!=int(old['n']):
            raise ValueError('Original held-out fraction or speaker count differs')
        panel.update(original=float(old['fraction_explained']),original_shuffle95=float(old['shuffle_95']))
    if panels[3]['adjusted'] is not None:
        raise ValueError('Last third must be fully determined by position')
    worlds.summary(directory,unit,panels=panels,people=people,observations=len(test),meetings=len(set(meetings)),
                   reading='could not say',
                   world='The original mixture simulations concern acoustic grouping. They do not calibrate the four timing facts after session adjustment.',
                   limit='Laughter that overlaps speech is not in the sample, and that may be a kind of its own. '
                         'The same people can recur across meetings. Within-meeting shuffles break local sequences of laughter.')
